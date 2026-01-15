"""Fetch weekly X posts and persist to data/."""

from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


API_BASE = "https://api.x.com/2"
STATE_PATH = Path("state.json")
DATA_DIR = Path("data")
MAX_RESULTS = 100


def _load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {}
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise ValueError("state.json is invalid JSON")


def _save_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def _request_json(url: str, token: str) -> dict[str, Any]:
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


def _get_user_id(username: str, token: str) -> str:
    url = f"{API_BASE}/users/by/username/{urllib.parse.quote(username)}"
    payload = _request_json(url, token)
    return payload["data"]["id"]


def _fetch_tweets(user_id: str, token: str, since_id: str | None) -> dict[str, Any]:
    params = {
        "exclude": "retweets,replies",
        "max_results": str(MAX_RESULTS),
        "tweet.fields": "id,text,created_at",
    }
    if since_id:
        params["since_id"] = since_id
    query = urllib.parse.urlencode(params)
    url = f"{API_BASE}/users/{user_id}/tweets?{query}"
    return _request_json(url, token)


def _append_tweets(tweets: list[dict[str, Any]], fetched_at: str) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if tweets:
        created_at = tweets[0]["created_at"]
        month = datetime.fromisoformat(created_at.replace("Z", "+00:00")).strftime("%Y-%m")
    else:
        month = datetime.now(timezone.utc).strftime("%Y-%m")
    out_path = DATA_DIR / f"tweets_{month}.jsonl"
    with out_path.open("a", encoding="utf-8") as handle:
        for tweet in tweets:
            record = {
                "id": tweet["id"],
                "created_at": tweet["created_at"],
                "text": tweet["text"],
                "fetched_at": fetched_at,
            }
            handle.write(json.dumps(record, ensure_ascii=True) + "\n")
    return out_path


def main() -> int:
    token = os.getenv("X_BEARER_TOKEN")
    username = os.getenv("X_USERNAME")
    if not token or not username:
        print("Missing X_BEARER_TOKEN or X_USERNAME in environment.", file=sys.stderr)
        return 2

    try:
        state = _load_state()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    user_id = state.get("user_id")
    if not user_id:
        try:
            user_id = _get_user_id(username, token)
        except Exception as exc:
            print(f"Failed to resolve user id: {exc}", file=sys.stderr)
            return 1

    since_id = state.get("latest_tweet_id")
    try:
        payload = _fetch_tweets(user_id, token, since_id)
    except Exception as exc:
        print(f"Failed to fetch tweets: {exc}", file=sys.stderr)
        return 1

    tweets = payload.get("data", [])
    newest_id = payload.get("meta", {}).get("newest_id")
    if not tweets:
        print("No new tweets.")
        if newest_id:
            state.update({"user_id": user_id, "latest_tweet_id": newest_id})
            _save_state(state)
        return 0

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out_path = _append_tweets(tweets, fetched_at)
    print(f"Saved {len(tweets)} tweets to {out_path}.")

    state.update(
        {
            "user_id": user_id,
            "latest_tweet_id": newest_id or tweets[0]["id"],
        }
    )
    _save_state(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
