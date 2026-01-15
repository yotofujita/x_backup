# Repository Guidelines

## Project Overview
This repository is a specification-driven backup tool for a single X (formerly Twitter) account. A weekly GitHub Actions workflow fetches new original posts via X API v2 and stores them in versioned JSON data files.

## Project Structure & Module Organization
- `SPEC.md`: Primary requirements and behavior expectations.
- `.github/workflows/`: CI automation (scheduled fetch workflow).
- `scripts/`: Fetch and persistence logic (`scripts/fetch_x_posts.py`).
- `data/`: JSON output files (`data/tweets_YYYY-MM.jsonl`).
- `state.json`: Last seen tweet ID cache.

## Build, Test, and Development Commands
No build system is defined. Prefer direct invocation:
- `python scripts/fetch_x_posts.py`: Fetch latest posts and update `data/` and `state.json`.
- `python scripts/backfill_x_posts.py`: One-time full history fetch before enabling automation.
Add a brief README or Makefile if new commands are introduced.

## Coding Style & Naming Conventions
- Keep dependencies minimal and code in a single script when possible.
- Use clear, descriptive names: `latest_tweet_id`, `fetched_at`, `tweets_YYYY-MM.json`.
- Follow standard formatting for the chosen language (e.g., Black for Python, Prettier for JS) if introduced.
- Indentation: 2 spaces for YAML, 4 spaces for Python, 2 spaces for JS.

## Testing Guidelines
No test framework is defined yet. If tests are added:
- Place them under `tests/` and mirror script names (e.g., `tests/test_fetch_x_posts.py`).
- Prefer fast unit tests with mocked API calls.
- Document how to run tests in this file or a README.

## Commit & Pull Request Guidelines
No commit convention is established in this repo yet. When contributing:
- Use concise, imperative commit messages (e.g., "Add X API fetch script").
- PRs should include a brief description, rationale, and any new configuration requirements.
- If behavior changes, mention how it was verified (manual run or tests).

## Security & Configuration Tips
- Store `X_BEARER_TOKEN` in GitHub Secrets only.
- Store `X_USERNAME` in GitHub Secrets for the workflow.
- Do not commit credentials, raw tokens, or downloaded data outside `data/`.
- Respect API limits and avoid retries on rate limit errors (per `SPEC.md`).
