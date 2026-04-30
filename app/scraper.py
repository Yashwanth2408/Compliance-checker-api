import re
import httpx
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def clean_text(raw_html: str) -> str:
    """
    Parse raw HTML and extract clean, readable text.
    Removes scripts, styles, nav, footer, ads, and collapses whitespace.
    """
    soup = BeautifulSoup(raw_html, "lxml")

    # Remove noisy tags that are never useful
    for tag in soup(["script", "style", "noscript", "nav", "footer",
                     "header", "aside", "form", "iframe", "svg",
                     "button", "meta", "link"]):
        tag.decompose()

    # Get visible text with newline separators
    text = soup.get_text(separator="\n", strip=True)

    # Collapse 3+ consecutive blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(line for line in lines if line)

    return text


def fetch_url_text(url: str, char_limit: int = 10000) -> dict:
    """
    Fetch a URL and return clean extracted text.

    Returns a dict:
    {
        "success": bool,
        "url": str,
        "text": str,          # clean extracted text (up to char_limit)
        "char_count": int,
        "error": str | None
    }
    """
    try:
        with httpx.Client(
            headers=HEADERS,
            follow_redirects=True,
            timeout=20.0
        ) as client:
            response = client.get(url)
            response.raise_for_status()

        raw_html = response.text
        clean = clean_text(raw_html)

        # Truncate to char_limit to avoid overwhelming the LLM
        truncated = clean[:char_limit]

        return {
            "success": True,
            "url": url,
            "text": truncated,
            "char_count": len(truncated),
            "error": None,
        }

    except httpx.HTTPStatusError as e:
        return {
            "success": False,
            "url": url,
            "text": "",
            "char_count": 0,
            "error": f"HTTP {e.response.status_code}: {e.response.reason_phrase}",
        }
    except httpx.RequestError as e:
        return {
            "success": False,
            "url": url,
            "text": "",
            "char_count": 0,
            "error": f"Request failed: {str(e)}",
        }
    except Exception as e:
        return {
            "success": False,
            "url": url,
            "text": "",
            "char_count": 0,
            "error": f"Unexpected error: {str(e)}",
        }