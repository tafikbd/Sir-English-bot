# PromiseKeeper — Telegram MVP (foundation)

A privacy-first, bilingual promise tracker. This repository is the first working foundation, not a claim that every planned feature is complete.

## Current implementation
- `/start` onboarding and English/Bengali language selection
- `/promise <description>` creates a stored promise
- `/my_promises` lists the user's promises
- Inline Confirm, Done and Snooze 1 day actions
- Database-backed reminder polling
- FastAPI health endpoint and Telegram webhook endpoint
- SQLite local development; PostgreSQL-compatible production URL

## Run locally
1. Install Python 3.11+.
2. Create a virtual environment.
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set `BOT_TOKEN`.
5. Run `python run_polling.py`.

Do not commit `.env`. Never share your bot token in screenshots or chat.

## Render
Set `BOT_TOKEN`, `DATABASE_URL`, `WEBHOOK_BASE_URL` (your Render service URL) and `WEBHOOK_SECRET` in Render Environment settings. Deploy using `render.yaml`. The service exposes `/health`.

## Important limitations in this first code drop
The first slice intentionally establishes the app structure and core persistence. Full recipient onboarding/confirmation, deadline parsing (including Bengali dates), recurring schedules, quiet hours, daily digest, weekly review, group board pin/edit, invite deep links, categories/tags, completion notes/photos, data export/deletion, admin/report/rate limiting, full workspace authorization, migrations, and automated tests are the next implementation milestones. Do not launch publicly until these are implemented and tested.
