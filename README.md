# Two Lives studio

Makes the **Two Lives** Shorts: two stick-figure lives, same start, different choices, a twist, and a reveal.

- `studio/writer.py` – Gemini (free tier) writes a scene plan + 7 narration lines for a topic from `topics.json`.
- `studio/engine.py`, `studio/acts.py` – draw the animation (templates: `split` and `stairs`) and render two versions: with narration + captions (YouTube) and silent with banners (Facebook).
- `studio/run.py` – the loop: make → owner approves in Telegram → post at the next slot (`config.json`).
- Runs on GitHub Actions (`.github/workflows/twolives.yml`), state is kept in `state/state.json`.

Secrets: `GEMINI_API_KEY`, `TG_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`.
