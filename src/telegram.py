import requests
import time

# Number emoji mapping
NUMBER_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


def send_message(bot_token: str, chat_id: str, message: str, parse_mode: str = "HTML") -> bool:
    """
    Send a message via Telegram Bot API.

    Args:
        bot_token: Your Telegram bot token
        chat_id: The chat ID to send the message to
        message: The message text (supports HTML formatting)
        parse_mode: "HTML" or "Markdown"

    Returns:
        True if message sent successfully, False otherwise
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        return True
    else:
        print(f"Failed to send message: {response.text}")
        return False


def format_header_line() -> str:
    """Format the header line to prepend to first repo."""
    return "🔥 Top trending repos:\n\n"


def format_repo_message(repo, rank: int, format_age_func, is_first: bool = False) -> str:
    """
    Format a single repo into a Telegram message.

    Args:
        repo: TrendingRepo object
        rank: Position in the list (1-5)
        format_age_func: Function to format age days
        is_first: If True, prepend header line

    Returns:
        Formatted HTML message string
    """
    prefix = format_header_line() if is_first else ""
    emoji = NUMBER_EMOJIS[rank - 1] if rank <= 10 else f"{rank}."

    # Format topics (show up to 3)
    topics_str = ""
    if repo.topics:
        display_topics = repo.topics[:3]
        topics_str = f"\n🏷 {', '.join(display_topics)}"

    # Format age
    age_str = format_age_func(repo.age_days) if repo.age_days > 0 else "New"

    # Format stars today (extract number)
    stars_today = repo.stars_today.replace(" stars today", "").replace(" stars", "").strip()

    # Format README summary
    summary_str = ""
    if repo.readme_summary:
        summary_str = f"\n\n💡 {repo.readme_summary}"

    return (
        f"{prefix}"
        f"{emoji} <a href='{repo.url}'>{repo.name}</a>"
        f"{topics_str}\n"
        f"📅 {age_str}  ⭐ {repo.stars}  🚀 +{stars_today} today"
        f"{summary_str}"
    )


def format_footer_message() -> str:
    """Format the footer message with weekly digest CTA."""
    return (
        "━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "📩 Want the weekly Top 10 best repos?\n"
        "→ DM @RepoTrendingBot with /weekly"
    )


# Legacy function for backwards compatibility
def format_repos_message(repos: list, title: str = "🔥 Trending on GitHub Today") -> str:
    """
    Format a list of repos into a single Telegram message.
    (Legacy - kept for backwards compatibility)
    """
    lines = [f"<b>{title}</b>\n"]

    for i, repo in enumerate(repos, 1):
        lines.append(
            f"{i}. <a href='{repo.url}'>{repo.name}</a>\n"
            f"   {repo.description}\n"
            f"   <i>{repo.language}</i> ⭐ {repo.stars} | {repo.stars_today}\n"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    # Test formatting
    from github import fetch_trending_repos, enrich_repo, format_age

    print("=== Header ===")
    print(format_header_message())

    print("\n=== Repo Messages ===")
    repos = fetch_trending_repos()[:2]
    for i, repo in enumerate(repos, 1):
        enrich_repo(repo)
        print(f"\n--- Repo {i} ---")
        print(format_repo_message(repo, i, format_age))

    print("\n=== Footer ===")
    print(format_footer_message())
