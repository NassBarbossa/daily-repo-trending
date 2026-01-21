import os
import sys
from dotenv import load_dotenv

from github import fetch_trending_repos
from telegram import send_message, format_repos_message


# Languages relevant to vibe coding
VIBE_CODING_LANGUAGES = [
    "",           # All languages (general trending)
    "python",
    "typescript",
    "javascript",
]

# Number of repos to show per category
REPOS_PER_CATEGORY = 5


def main():
    # Load environment variables from .env file (for local development)
    load_dotenv()

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set")
        sys.exit(1)

    print("Fetching trending repositories...")

    # Fetch general trending repos
    all_repos = fetch_trending_repos(language="", since="daily")

    if not all_repos:
        print("No trending repos found")
        send_message(bot_token, chat_id, "⚠️ Could not fetch trending repos today.")
        return

    # Send top 10 trending repos
    top_repos = all_repos[:10]
    message = format_repos_message(top_repos, "🔥 Top 10 Trending on GitHub Today")

    print(f"Sending {len(top_repos)} repos to Telegram...")

    if send_message(bot_token, chat_id, message):
        print("Message sent successfully!")
    else:
        print("Failed to send message")
        sys.exit(1)


if __name__ == "__main__":
    main()
