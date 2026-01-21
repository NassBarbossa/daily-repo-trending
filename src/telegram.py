import requests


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


def format_repos_message(repos: list, title: str = "🔥 Trending on GitHub Today") -> str:
    """
    Format a list of repos into a Telegram message.

    Args:
        repos: List of TrendingRepo objects
        title: Message title

    Returns:
        Formatted HTML message string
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
    from github import fetch_trending_repos

    repos = fetch_trending_repos()[:5]
    message = format_repos_message(repos)
    print(message)
