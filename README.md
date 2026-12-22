# Daily Repo Trending

Every morning at 7:00 (Singapore time), a GitHub Action reads [GitHub Trending](https://github.com/trending), keeps the repositories that matter for AI-assisted coding, and sends the best seven to a Telegram chat.

## What it keeps

- Topics close to building with AI: `llm`, `ai-agent`, `code-generation`, `mcp`, `rag`, `developer-tools`, `cli`, `anthropic`, `openai` and a few more (`VIBE_CODING_TOPICS` in `src/main.py`).
- At least 50 new stars today.
- Repositories younger than five years.

Each message gives the repository with its link, up to three of its topics, its age, its stars, the stars gained today and a one-line summary of its README.

## Run it

```
pip install -r requirements.txt
cp .env.example .env        # TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
python src/main.py
```

In GitHub Actions, the two values are repository secrets; `.github/workflows/daily.yml` runs the bot on a schedule and on demand.

## Layout

| File | Job |
| --- | --- |
| `src/github.py` | reads the Trending page and enriches each repository with the GitHub API |
| `src/telegram.py` | formats and sends one message per repository |
| `src/main.py` | filters, ranks and sends |
