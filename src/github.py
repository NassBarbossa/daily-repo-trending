import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass, field
from datetime import datetime
import base64
import re


@dataclass
class TrendingRepo:
    name: str
    url: str
    description: str
    language: str
    stars: str
    stars_today: str
    # Enriched fields (from GitHub API)
    topics: list[str] = field(default_factory=list)
    created_at: str = ""
    age_days: int = 0
    readme_summary: str = ""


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


def fetch_repo_details(owner: str, repo: str) -> dict:
    """
    Fetch repository details from GitHub API.

    Args:
        owner: Repository owner (e.g., "anthropics")
        repo: Repository name (e.g., "claude-code")

    Returns:
        Dict with topics, created_at, and readme_summary
    """
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "DailyRepoTrending/1.0"
    }

    result = {
        "topics": [],
        "created_at": "",
        "age_days": 0,
        "readme_summary": "",
        "description": ""
    }

    # Fetch repo info (topics, created_at, description)
    try:
        repo_url = f"https://api.github.com/repos/{owner}/{repo}"
        response = requests.get(repo_url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            result["topics"] = data.get("topics", [])
            result["description"] = data.get("description", "") or ""
            created_at = data.get("created_at", "")
            result["created_at"] = created_at

            # Calculate age in days
            if created_at:
                created_date = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                age = datetime.now(created_date.tzinfo) - created_date
                result["age_days"] = age.days
    except Exception as e:
        print(f"Error fetching repo info for {owner}/{repo}: {e}")

    # Fetch README
    try:
        readme_url = f"https://api.github.com/repos/{owner}/{repo}/readme"
        response = requests.get(readme_url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            content = data.get("content", "")
            if content:
                # Decode base64 README
                readme_text = base64.b64decode(content).decode("utf-8", errors="ignore")
                # Extract first meaningful sentence
                result["readme_summary"] = extract_first_sentence(readme_text)
    except Exception as e:
        print(f"Error fetching README for {owner}/{repo}: {e}")

    return result


def extract_first_sentence(readme_text: str) -> str:
    """Extract the first meaningful sentence from README text."""
    # Remove markdown elements
    text = re.sub(r'^#+\s+.*$', '', readme_text, flags=re.MULTILINE)  # Headers
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)  # Images
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Links -> text
    text = re.sub(r'<[^>]+>', '', text)  # HTML tags
    text = re.sub(r'```[\s\S]*?```', '', text)  # Code blocks
    text = re.sub(r'`[^`]+`', '', text)  # Inline code
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*([^*]+)\*', r'\1', text)  # Italic
    text = re.sub(r'_{1,2}([^_]+)_{1,2}', r'\1', text)  # Underscores
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)  # List markers
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)  # Numbered lists
    text = re.sub(r'\n{2,}', '\n', text)  # Multiple newlines

    # Find first meaningful line
    lines = text.strip().split('\n')
    for line in lines:
        line = line.strip()
        # Skip short lines, tables, quotes, badges
        if len(line) < 15:
            continue
        if line.startswith(('|', '>', ':', '=')):
            continue
        if 'shield' in line.lower() or 'badge' in line.lower():
            continue
        if line.startswith(('http://', 'https://')):
            continue

        # Clean up and extract sentence
        sentence = re.split(r'[.!?]', line)[0].strip()
        if len(sentence) < 15:
            continue
        if len(sentence) > 120:
            sentence = sentence[:117] + "..."
        return sentence

    return ""


def enrich_repo(repo: TrendingRepo) -> TrendingRepo:
    """Enrich a TrendingRepo with data from GitHub API."""
    # Extract owner/repo from URL
    parts = repo.url.replace("https://github.com/", "").split("/")
    if len(parts) >= 2:
        owner, repo_name = parts[0], parts[1]
        details = fetch_repo_details(owner, repo_name)
        repo.topics = details["topics"]
        repo.created_at = details["created_at"]
        repo.age_days = details["age_days"]
        repo.readme_summary = details["readme_summary"]

        # Fallback to API description if no README summary
        if not repo.readme_summary:
            api_desc = details.get("description", "")
            if api_desc:
                repo.readme_summary = api_desc[:120]
            elif repo.description and repo.description != "No description":
                repo.readme_summary = repo.description[:120]
    return repo


def format_age(days: int) -> str:
    """Format age in days to human-readable string."""
    if days < 7:
        return f"{days} days old"
    elif days < 30:
        weeks = days // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} old"
    elif days < 365:
        months = days // 30
        return f"{months} month{'s' if months > 1 else ''} old"
    else:
        years = days // 365
        return f"{years} year{'s' if years > 1 else ''} old"


if __name__ == "__main__":
    # Test the function
    repos = fetch_trending_repos()
    for repo in repos[:3]:
        print(f"\n{repo.name}")
        enrich_repo(repo)
        print(f"  Topics: {repo.topics}")
        print(f"  Age: {format_age(repo.age_days)}")
        print(f"  Summary: {repo.readme_summary}")
