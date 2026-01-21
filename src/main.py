import os
import sys
import re
import time
from dotenv import load_dotenv

from github import fetch_trending_repos, enrich_repo, format_age
from telegram import send_message, format_repo_message


# Topics relevant to vibe coding
VIBE_CODING_TOPICS = [
    "llm", "ai-agent", "code-generation", "developer-tools",
    "cli", "openai", "anthropic", "langchain", "mcp",
    "rag", "ai-coding-assistant", "generative-ai",
    "chatgpt", "gpt", "copilot", "ai", "machine-learning",
    "automation", "devtools", "terminal",
]

# Number of repos to show
TOP_REPOS_COUNT = 7

# Max age in days (5 years)
MAX_AGE_DAYS = 1825

# Minimum stars gained today
MIN_STARS_TODAY = 50

# Delay between messages (seconds) to avoid rate limiting
MESSAGE_DELAY = 1


def parse_stars_today(stars_str: str) -> int:
    """Parse '523 stars today' -> 523"""
    match = re.search(r'(\d+(?:,\d+)?)', stars_str)
    if match:
        return int(match.group(1).replace(',', ''))
    return 0


def matches_vibe_coding(repo) -> bool:
    """Check if repo has any vibe coding topics."""
    if not repo.topics:
        return False
    repo_topics_lower = [t.lower() for t in repo.topics]
    return any(topic in repo_topics_lower for topic in VIBE_CODING_TOPICS)


def main():
    # Load environment variables from .env file (for local development)
    load_dotenv()

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set")
        sys.exit(1)

    print("Fetching trending repositories...")

    # 1. Fetch trending repos (scrape)
    all_repos = fetch_trending_repos(language="", since="daily")

    if not all_repos:
        print("No trending repos found")
        send_message(bot_token, chat_id, "⚠️ Could not fetch trending repos today.")
        return

    print(f"Found {len(all_repos)} trending repos")

    # 2. Enrich with API details (topics, age, readme)
    print("Enriching repos with GitHub API data...")
    for repo in all_repos:
        enrich_repo(repo)
        time.sleep(0.5)  # Rate limiting

    # 3. Filter out repos older than 5 years
    recent_repos = [r for r in all_repos if r.age_days <= MAX_AGE_DAYS or r.age_days == 0]
    print(f"Found {len(recent_repos)} repos under 5 years old")

    # 4. Filter repos with 50+ stars today
    hot_repos = [r for r in recent_repos if parse_stars_today(r.stars_today) >= MIN_STARS_TODAY]
    print(f"Found {len(hot_repos)} repos with {MIN_STARS_TODAY}+ stars today")

    # 5. Filter by vibe coding topics
    vibe_repos = [r for r in hot_repos if matches_vibe_coding(r)]
    print(f"Found {len(vibe_repos)} repos matching vibe coding topics")

    # If not enough vibe coding repos, fall back to hot repos
    if len(vibe_repos) < TOP_REPOS_COUNT:
        print(f"Not enough vibe coding repos, using hot repos instead")
        vibe_repos = hot_repos

    # 4. Sort by star velocity (stars gained today)
    vibe_repos.sort(key=lambda r: parse_stars_today(r.stars_today), reverse=True)

    # 5. Take top 5
    top_repos = vibe_repos[:TOP_REPOS_COUNT]

    print(f"\nSending {len(top_repos)} repos to Telegram...")

    # 6. Send each repo as separate message (first one includes header)
    for i, repo in enumerate(top_repos, 1):
        is_first = (i == 1)
        message = format_repo_message(repo, i, format_age, is_first=is_first)
        if not send_message(bot_token, chat_id, message):
            print(f"Failed to send message for repo {i}")
        else:
            print(f"  Sent: {repo.name}")
        time.sleep(MESSAGE_DELAY)

    print("\nDone! All messages sent successfully.")


if __name__ == "__main__":
    main()
