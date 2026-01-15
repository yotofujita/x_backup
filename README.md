# X Weekly Backup

This repository contains a spec-driven tool to back up a single X (formerly Twitter) account once per week using GitHub Actions. It fetches new original posts via the X API v2 and stores them as JSON in `data/`.

## Quick Start (planned)
- Configure `X_BEARER_TOKEN` and `X_USERNAME` as GitHub Actions secrets.
- Run locally:
  - `python scripts/fetch_x_posts.py`

## Setup
- GitHub Actions: add `X_BEARER_TOKEN` and `X_USERNAME` in repository Secrets.
- Local: export the same variables before running the script.
- Example:
  - `X_BEARER_TOKEN=... X_USERNAME=... python scripts/fetch_x_posts.py`

## Backfill (one-time)
Use the backfill script to download the full post history before enabling the weekly workflow:
- `X_BEARER_TOKEN=... X_USERNAME=... python scripts/backfill_x_posts.py`
- The script appends JSONL records into `data/` and updates `state.json`.

## Structure
- `SPEC.md`: Behavior and requirements.
- `scripts/`: Fetch logic (`fetch_x_posts.py`, `backfill_x_posts.py`).
- `data/`: Output JSON files (kept in Git).
- `.github/workflows/`: Scheduled workflow.

## Status
Core fetch logic is implemented; see `SPEC.md` for authoritative requirements.
