# Architectural Patterns

## Module Separation

The codebase follows a clear separation of concerns:

| Module | Responsibility |
|--------|---------------|
| `github.py` | Data fetching (scraping + API) |
| `telegram.py` | Message delivery + formatting |
| `main.py` | Orchestration + configuration |

Each module is independently testable via `if __name__ == "__main__"` blocks.

## Data Model Pattern

Use Python `dataclass` for structured data transfer between modules:

```
src/github.py:6-13 - TrendingRepo dataclass
```

Benefits:
- Type hints for IDE support
- Immutable by default intention
- Clean attribute access (`repo.name` vs `repo["name"]`)

## Configuration Pattern

All configurable values are defined as module-level constants at the top of `main.py`:

```
src/main.py:10-18 - VIBE_CODING_TOPICS, REPOS_PER_CATEGORY
```

Environment-specific secrets use `python-dotenv`:
```
src/main.py:22-26 - load_dotenv() + os.getenv()
```

## Error Handling Pattern

Fail fast with clear messages:

```
src/main.py:28-30 - Missing env vars → sys.exit(1)
src/main.py:37-40 - No repos found → send error message, return
src/main.py:50-52 - Send failed → sys.exit(1)
```

## HTTP Request Pattern

All HTTP requests use the `requests` library with:
- Custom User-Agent header (avoid blocks): `src/github.py:28-29`
- Status code checking: `src/github.py:33`
- JSON payloads for APIs: `src/telegram.py:19-24`

## Scraping Pattern

BeautifulSoup with CSS selectors for GitHub trending page:

```
src/github.py:35-71 - Parse article.Box-row elements
```

Pattern: Select container → iterate → extract fields with fallbacks

## Message Formatting Pattern

HTML formatting for Telegram with progressive building:

```
src/telegram.py:46-53 - Build lines list → join at end
```

Use `<b>`, `<i>`, `<a href=''>` tags. Disable web preview to keep messages compact.

## Testability Pattern

Each module has a `if __name__ == "__main__"` block for standalone testing:

- `src/github.py:76-83` - Test scraper, print first 5 repos
- `src/telegram.py:58-64` - Test formatter, print message

## Secrets Management

| Environment | Method |
|-------------|--------|
| Local | `.env` file (gitignored) |
| Production | GitHub Actions secrets |

Never commit secrets. Use `.env.example` as template.
