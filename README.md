# 🌅 GitHub Profile README — Daily Quote Updater

A lightweight Python app that updates your GitHub profile README with a fresh quote every day, powered by **GitHub Actions** and the **GitHub REST API**.

## Architecture

```
┌──────────────────────┐     cron (daily)      ┌─────────────────────┐
│  GitHub Actions       │ ───────────────────▶  │  update_readme.py   │
│  .github/workflows/  │                       │                     │
│  daily-quote.yml      │                       │  1. Pick quote      │
└──────────────────────┘                       │  2. Render template │
                                                │  3. PUT via REST    │
                                                └─────────┬───────────┘
                                                          │
                                    GitHub Contents API   │
                                    PUT /repos/:owner/:repo/contents/README.md
                                                          ▼
                                                ┌─────────────────────┐
                                                │  Profile README.md  │
                                                └─────────────────────┘
```

## Tech Stack

| Component       | Technology                | Rationale                                     |
| --------------- | ------------------------- | --------------------------------------------- |
| Language        | Python 3.12               | Lightweight, readable, minimal boilerplate     |
| HTTP Client     | `requests`                | Simple REST calls, single dependency           |
| Quotes Source   | Local `quotes.json`       | No external API dependency, fully customizable |
| Automation      | GitHub Actions (cron)     | Free, serverless, integrated with GitHub       |
| Template Engine | Simple string replacement | Zero-dependency, fast, easy to customize       |

## Project Structure

```
├── .github/
│   └── workflows/
│       └── daily-quote.yml      # GitHub Actions cron workflow
├── quotes.json                  # 65 curated quotes
├── README.template.md           # Profile README template with placeholders
├── update_readme.py             # Main script (picks quote, renders, pushes)
├── requirements.txt             # Python dependencies (just `requests`)
└── README.md                    # This file
```

## Setup

### 1. Create your profile repo

Your GitHub profile README lives in a repo named **`<your-username>/<your-username>`**. Create it if you haven't already.

### 2. Clone & configure this project

```bash
git clone https://github.com/<your-username>/<your-username>.git
cd <your-username>

# Copy all files from this project into the repo
```

### 3. Create a GitHub Personal Access Token (PAT)

1. Go to **Settings → Developer settings → Personal access tokens → Fine-grained tokens**
2. Create a token with:
   - **Repository access**: Only select your `<username>/<username>` repo
   - **Permissions**: Contents → Read and write
3. Copy the token

### 4. Add the secret to your repo

1. Go to your profile repo → **Settings → Secrets and variables → Actions**
2. Click **New repository secret**
3. Name: `GH_TOKEN`
4. Value: paste your PAT

### 5. Customize

- **Edit `README.template.md`** to match your profile style
- **Edit `quotes.json`** to add/remove/change quotes
- Placeholders available in the template:
  - `{{QUOTE_TEXT}}` — the quote body
  - `{{QUOTE_AUTHOR}}` — who said it
  - `{{DATE}}` — today's date (e.g., "March 01, 2026")
  - `{{USERNAME}}` — your GitHub username

### 6. Test locally

```bash
pip install -r requirements.txt
GH_TOKEN=ghp_your_token GH_USERNAME=your_username python update_readme.py
```

### 7. Push & let it run

```bash
git add .
git commit -m "Add daily quote updater"
git push
```

The workflow runs daily at **00:15 UTC**. You can also trigger it manually from the **Actions** tab.

## How It Works

1. **Quote selection**: Uses a SHA-256 hash of today's date to deterministically pick a quote from `quotes.json`. Same quote all day, different quote each day, no repeats until the cycle wraps.

2. **Template rendering**: Reads `README.template.md` and replaces `{{PLACEHOLDER}}` tokens with the quote and metadata.

3. **GitHub API update**: Fetches the current README via `GET /repos/:owner/:repo/contents/README.md`, compares content, and only pushes via `PUT` if the content actually changed.

## Manual Trigger

Go to your repo → **Actions** → **🌅 Daily Quote Update** → **Run workflow**.

## License

MIT
