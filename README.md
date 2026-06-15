<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:6e40c9,100:1f6feb&height=200&section=header&text=GitHub%20PR%20Review%20Bot&fontSize=48&fontColor=ffffff&desc=AI-Powered%20Code%20Review%20%7C%20Claude%20API%20%7C%20GitHub%20Actions&descSize=18&descAlignY=75&animation=fadeIn" width="100%" />
</p>

<p align="center">
  <a href="https://readme-typing-svg.demolab.com">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&pause=1000&color=6E40C9&center=true&vCenter=true&multiline=false&width=600&lines=GitHub+PR+Review+Bot;Claude+API+%7C+Automated+Code+Review;Line-Level+Comments+%7C+Severity+Scoring;Zero+Config+%E2%80%94+Just+Add+Secrets" alt="Typing SVG" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=for-the-badge&logo=github-actions&logoColor=white" />
  <img src="https://img.shields.io/badge/Anthropic-Claude%20API-D97706?style=for-the-badge&logo=anthropic&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" />
</p>

---

## What It Does

Every time a pull request is opened or updated, this bot:

1. **Fetches the PR diff** from GitHub via the PyGithub API
2. **Sends the diff to Claude** (`claude-3-5-sonnet-20241022`) with a senior-engineer code review prompt
3. **Posts structured comments** back to the PR — including line-level inline comments where possible

---

## Features

- 🔴 **High / 🟡 Medium / 🟢 Low** severity classification per issue
- 📍 **Line-level inline comments** anchored to the exact diff position
- 📝 **Overall assessment** with approve / comment / request\_changes decision
- 🚀 **Zero-config setup** — works with any repository, any language
- 🔒 **Secrets-based** — your API key never touches the repo

---

## Quick Setup

### 1. Copy this workflow into your repo

Place `.github/workflows/pr-review.yml` and the `reviewer/` package + `action.py` in your repository root (or fork this repo and use it directly).

### 2. Add repository secrets

Go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret name | Value |
|---|---|
| `ANTHROPIC_API_KEY` | Your key from [console.anthropic.com](https://console.anthropic.com) |

> `GITHUB_TOKEN` is provided automatically by GitHub Actions — no action needed.

### 3. Open a pull request

That's it. The bot wakes up on every `pull_request` event with type `opened` or `synchronize`.

---

## How It Works

```
PR opened / updated
       │
       ▼
┌──────────────────┐
│  GitHub Actions  │  Triggers pr-review.yml
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   pr_fetcher.py  │  Fetches PR metadata + diff via PyGithub
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│  claude_reviewer.py  │  Sends diff to claude-3-5-sonnet-20241022
└────────┬─────────────┘
         │  Returns structured JSON
         ▼
┌──────────────────────┐
│  comment_poster.py   │  Posts PR review with inline + summary comments
└──────────────────────┘
```

---

## Example Review Output

When Claude reviews a PR, you'll see something like this in your pull request:

```
🤖 AI Code Review

This PR adds a new user authentication endpoint. The implementation is mostly
correct but has a critical SQL injection vulnerability and a missing rate-limit
check that should be addressed before merging.

---

Overall assessment: The logic is sound, but two high-severity security issues
must be fixed. Medium-severity concerns include missing input validation and
no unit tests for the happy path.

### File-level findings

#### `src/auth/login.py`
- 🔴 HIGH (line 42): Raw string interpolation used in SQL query. Use
  parameterised queries or an ORM to prevent SQL injection.
- 🟡 MEDIUM (line 67): No rate limiting on failed login attempts — this
  endpoint is brute-forceable. Consider adding `django-ratelimit` or similar.
- 🟢 LOW (line 12): Import order does not follow PEP 8 (stdlib → third-party
  → local). Minor but worth fixing for consistency.

> 💡 Consider splitting the token generation logic into a dedicated service
> class to keep this view thin and testable.
```

---

## Local Development

```bash
git clone https://github.com/isamkhan1809/github-pr-review-bot.git
cd github-pr-review-bot

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and fill in ANTHROPIC_API_KEY and GITHUB_TOKEN

REPO_NAME=owner/repo PR_NUMBER=42 python action.py
```

---

## Project Structure

```
github-pr-review-bot/
├── .github/
│   └── workflows/
│       └── pr-review.yml        # GitHub Actions workflow
├── reviewer/
│   ├── __init__.py
│   ├── pr_fetcher.py            # Fetch PR diff via GitHub API
│   ├── claude_reviewer.py       # Claude API review logic
│   └── comment_poster.py        # Post review comments to PR
├── action.py                    # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1f6feb,100:6e40c9&height=120&section=footer" width="100%" />
</p>
