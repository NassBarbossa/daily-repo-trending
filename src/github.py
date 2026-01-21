import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass


@dataclass
class TrendingRepo:
    name: str
    url: str
    description: str
    language: str
    stars: str
    stars_today: str


def fetch_trending_repos(language: str = "", since: str = "daily") -> list[TrendingRepo]:
    """
    Fetch trending repositories from GitHub.

    Args:
        language: Filter by programming language (e.g., "python", "javascript")
        since: Time range - "daily", "weekly", or "monthly"

    Returns:
        List of TrendingRepo objects
    """
    url = f"https://github.com/trending/{language}?since={since}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    repos = []

    for article in soup.select("article.Box-row"):
        # Repository name and URL
        name_element = article.select_one("h2 a")
        if not name_element:
            continue

        repo_path = name_element.get("href", "").strip()
        name = repo_path.strip("/").replace("/", " / ")
        url = f"https://github.com{repo_path}"

        # Description
        desc_element = article.select_one("p")
        description = desc_element.get_text(strip=True) if desc_element else "No description"

        # Programming language
        lang_element = article.select_one("[itemprop='programmingLanguage']")
        language = lang_element.get_text(strip=True) if lang_element else "Unknown"

        # Total stars
        stars_element = article.select_one("a[href$='/stargazers']")
        stars = stars_element.get_text(strip=True) if stars_element else "0"

        # Stars today
        stars_today_element = article.select_one("span.d-inline-block.float-sm-right")
        stars_today = stars_today_element.get_text(strip=True) if stars_today_element else "0 stars today"

        repos.append(TrendingRepo(
            name=name,
            url=url,
            description=description[:200] + "..." if len(description) > 200 else description,
            language=language,
            stars=stars,
            stars_today=stars_today
        ))

    return repos


if __name__ == "__main__":
    # Test the function
    repos = fetch_trending_repos()
    for repo in repos[:5]:
        print(f"\n{repo.name}")
        print(f"  {repo.url}")
        print(f"  {repo.description}")
        print(f"  {repo.language} | {repo.stars} | {repo.stars_today}")
