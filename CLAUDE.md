# Daily Repo Trending

A Python bot that sends daily GitHub trending repositories to a Telegram channel, filtered for vibe coding topics.

## Project Purpose

Discover trending GitHub repos relevant to AI-assisted coding (LLMs, agents, developer tools, CLI tools) delivered daily to Telegram.

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.12 |
| HTTP | requests |
| Scraping | BeautifulSoup4 |
| Scheduler | GitHub Actions (cron) |
| Notifications | Telegram Bot API |
| Config | python-dotenv |

## Project Structure

```
daily-repo-trending/
├── src/
│   ├── main.py        # Entry point, orchestration, config
│   ├── github.py      # GitHub trending scraper + API enrichment
│   └── telegram.py    # Telegram Bot API, message formatting
├── .github/workflows/
│   └── daily.yml      # Scheduled workflow (7 AM Singapore)
├── .claude/docs/      # Additional documentation
├── requirements.txt
└── .env.example
```

## Key Files

| File | Purpose |
|------|---------|
| `src/main.py:10-18` | Configuration: VIBE_CODING_TOPICS filter list |
| `src/main.py:21` | `main()` entry point |
| `src/github.py:6-13` | `TrendingRepo` dataclass definition |
| `src/github.py:16` | `fetch_trending_repos()` scrapes GitHub trending |
| `src/github.py:75` | `fetch_repo_details()` enriches via GitHub API |
| `src/telegram.py:4` | `send_message()` sends to Telegram |
| `src/telegram.py:35` | Message formatting functions |

## Essential Commands

```bash
python3 src/main.py      # Run bot manually
python3 src/github.py    # Test GitHub scraper
python3 src/telegram.py  # Test message formatting
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | Channel username (e.g., `@DailyTrendingRepo`) |

For local dev: copy `.env.example` to `.env` and fill in values.
For production: set as GitHub Actions secrets.

## Configuration

### Vibe Coding Topics Filter
Edit `src/main.py:10-18`:
```python
VIBE_CODING_TOPICS = [
    "llm", "ai-agent", "code-generation", "developer-tools",
    "cli", "openai", "anthropic", "langchain", "mcp",
    "rag", "ai-coding-assistant", "generative-ai",
]
```

### Schedule Time
Edit `.github/workflows/daily.yml:6`:
```yaml
cron: '0 23 * * *'  # 7 AM Singapore (UTC+8)
```

## Data Flow

1. Scrape GitHub trending page
2. Enrich each repo via GitHub API (topics, age, README)
3. Filter repos matching vibe coding topics
4. Sort by star velocity (stars gained today)
5. Send top 5 as separate Telegram messages

## Adding Features or fixing bugs

**IMPORTANT**: When you work on a new feature or bug, create a git branch first. Then work on changes in that branch fo

1. New data field: Add to `TrendingRepo` dataclass (`src/github.py:6-13`)
2. New scraping: Modify `fetch_trending_repos()` (`src/github.py:16`)
3. New API data: Modify `fetch_repo_details()` (`src/github.py:75`)
4. New message format: Modify formatting functions (`src/telegram.py:35`)
5. New config: Add constants to `src/main.py` top section

## Additional Documentation

| Topic | File |
|-------|------|
| Architectural patterns & conventions | `.claude/docs/architectural_patterns.md` |
