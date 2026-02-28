"""
GitHub Profile README Updater
Picks a daily quote and updates the profile README via GitHub REST API.
"""

import json
import os
import sys
import base64
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
GITHUB_API = "https://api.github.com"
TOKEN = os.environ.get("GH_TOKEN", "")
USERNAME = os.environ.get("GH_USERNAME", "")
REPO = f"{USERNAME}/{USERNAME}"  # GitHub profile repo is <user>/<user>
README_PATH = "README.md"
QUOTES_FILE = Path(__file__).parent / "quotes.json"
TEMPLATE_FILE = Path(__file__).parent / "README.template.md"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def get_quote_of_the_day() -> dict:
    """Return a quote deterministically based on the current UTC date."""
    with open(QUOTES_FILE, encoding="utf-8") as f:
        quotes: list[dict] = json.load(f)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # Use a hash so the sequence feels random but is repeatable for the same day
    index = int(hashlib.sha256(today.encode()).hexdigest(), 16) % len(quotes)
    return quotes[index]


def render_readme(quote: dict) -> str:
    """Render the README from the template, injecting the daily quote."""
    template = TEMPLATE_FILE.read_text(encoding="utf-8")
    today = datetime.now(timezone.utc).strftime("%B %d, %Y")
    return (
        template
        .replace("{{QUOTE_TEXT}}", quote["text"])
        .replace("{{QUOTE_AUTHOR}}", quote["author"])
        .replace("{{DATE}}", today)
        .replace("{{USERNAME}}", USERNAME)
    )


def get_existing_readme() -> tuple[str | None, str | None]:
    """Fetch the current README content and its SHA from GitHub."""
    url = f"{GITHUB_API}/repos/{REPO}/contents/{README_PATH}"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    if resp.status_code == 404:
        return None, None
    resp.raise_for_status()
    data = resp.json()
    content = base64.b64decode(data["content"]).decode("utf-8")
    return content, data["sha"]


def update_readme(new_content: str, sha: str | None) -> None:
    """Create or update the README on GitHub via the Contents API."""
    url = f"{GITHUB_API}/repos/{REPO}/contents/{README_PATH}"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    body: dict = {
        "message": f"🌅 Daily quote update – {today}",
        "content": base64.b64encode(new_content.encode("utf-8")).decode("ascii"),
    }
    if sha:
        body["sha"] = sha

    resp = requests.put(url, headers=HEADERS, json=body, timeout=30)
    resp.raise_for_status()
    print(f"✅ README updated successfully ({resp.status_code})")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    if not TOKEN:
        sys.exit("❌ GH_TOKEN environment variable is required.")
    if not USERNAME:
        sys.exit("❌ GH_USERNAME environment variable is required.")

    quote = get_quote_of_the_day()
    print(f"📜 Quote of the day: \"{quote['text']}\" — {quote['author']}")

    new_readme = render_readme(quote)
    existing_content, sha = get_existing_readme()

    if existing_content == new_readme:
        print("ℹ️  README is already up-to-date. No changes needed.")
        return

    update_readme(new_readme, sha)


if __name__ == "__main__":
    main()
