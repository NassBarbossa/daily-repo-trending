# Daily Repo Trending

A simple Python bot that sends daily GitHub trending repositories to Telegram.

## Project Purpose

Get notified about trending GitHub repositories to discover new tools, libraries, and projects for vibe coding.

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.12 |
| HTTP | requests |
| Scraping | BeautifulSoup4 |
| Scheduler | GitHub Actions (cron) |
| Notifications | Telegram Bot API |

## Project Structure

```
daily-repo-trending/
├── src/
│   ├── main.py        # Entry point - orchestrates fetching and sending
│   ├── github.py      # Scrapes GitHub trending page
│   └── telegram.py    # Sends messages via Telegram Bot API
├── .github/
│   └── workflows/
│       └── daily.yml  # GitHub Actions workflow (runs daily at 8 AM UTC)
├── requirements.txt   # Python dependencies
├── .env.example       # Example environment variables
└── .gitignore
```

## Setup

### 1. Create Telegram Bot
1. Message @BotFather on Telegram
2. Send `/newbot` and follow prompts
3. Save the bot token

### 2. Get Chat ID
1. Start a chat with your bot
2. Send any message
3. Visit `https://api.telegram.org/bot<TOKEN>/getUpdates`
4. Find your chat ID in the response

### 3. Local Development
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your bot token and chat ID

# Run
python src/main.py
```

### 4. Deploy to GitHub Actions
1. Push this repo to GitHub
2. Go to Settings > Secrets and variables > Actions
3. Add secrets:
   - `TELEGRAM_BOT_TOKEN`: Your bot token
   - `TELEGRAM_CHAT_ID`: Your chat ID (759449989)
4. The workflow runs daily at 8 AM UTC
5. You can also trigger manually from the Actions tab

## Customization

### Change schedule time
Edit `.github/workflows/daily.yml`:
```yaml
schedule:
  - cron: '0 8 * * *'  # 8 AM UTC
```

### Filter by language
Edit `src/main.py` to change which languages to track:
```python
VIBE_CODING_LANGUAGES = ["python", "typescript", "javascript"]
```

## Essential Commands

```bash
python src/main.py          # Run the bot manually
python src/github.py        # Test GitHub scraper
python src/telegram.py      # Test message formatting
```
