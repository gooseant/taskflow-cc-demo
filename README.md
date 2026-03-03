# TaskFlow

A lightweight task management API built with FastAPI. This project is a companion repo for the **Claude Code — Getting Started** guide.

## Quick start

```bash
# Install dependencies (requires Python 3.10+)
pip install -e ".[dev]"

# Run the API
uvicorn app.main:app --reload

# Run tests with coverage
pytest
```

## Project structure

```
app/
  main.py     — FastAPI routes
  models.py   — Pydantic models and enums
  store.py    — In-memory task store
  utils.py    — Sorting, filtering, stats, and tag validation
tests/
  test_api.py — Basic API tests (coverage gaps exist!)
```

## What to do with Claude Code

1. Run `/init` to generate a `CLAUDE.md`
2. Ask Claude which modules have the lowest test coverage
3. Use Plan mode to design a test suite for the gaps
4. Execute and ship the PR

The `utils.py` and `store.py` modules are intentionally under-tested — perfect targets for the demo.
