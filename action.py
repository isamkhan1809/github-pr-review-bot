#!/usr/bin/env python3
"""
Entry point for the GitHub PR Review Bot GitHub Action.

Environment variables (injected by the workflow):
    ANTHROPIC_API_KEY   — Anthropic API key
    GITHUB_TOKEN        — GitHub token with pull-requests: write permission
    REPO_NAME           — e.g. "owner/repo"
    PR_NUMBER           — Pull request number (integer)
"""

import os
import sys

from dotenv import load_dotenv

# Load .env file when running locally; has no effect in CI (vars already set)
load_dotenv()


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        print(f"[ERROR] Required environment variable '{name}' is not set.", file=sys.stderr)
        sys.exit(1)
    return value


def main() -> None:
    # ------------------------------------------------------------------ #
    # 1. Read configuration from environment                              #
    # ------------------------------------------------------------------ #
    anthropic_api_key = _require_env("ANTHROPIC_API_KEY")
    github_token = _require_env("GITHUB_TOKEN")
    repo_name = _require_env("REPO_NAME")
    pr_number_str = _require_env("PR_NUMBER")

    try:
        pr_number = int(pr_number_str)
    except ValueError:
        print(f"[ERROR] PR_NUMBER must be an integer, got: {pr_number_str!r}", file=sys.stderr)
        sys.exit(1)

    print(f"[action] Starting review for {repo_name}#{pr_number}")

    # ------------------------------------------------------------------ #
    # 2. Import reviewer modules (after deps are confirmed available)     #
    # ------------------------------------------------------------------ #
    from reviewer import PRFetcher, ClaudeReviewer, CommentPoster

    # ------------------------------------------------------------------ #
    # 3. Fetch PR metadata and diff                                       #
    # ------------------------------------------------------------------ #
    print("[action] Fetching PR info and diff …")
    fetcher = PRFetcher(token=github_token)

    pr_info = fetcher.get_pr_info(repo_name, pr_number)
    file_diffs = fetcher.get_pr_diff(repo_name, pr_number)

    print(f"[action] PR title : {pr_info['title']}")
    print(f"[action] Author   : {pr_info['author']}")
    print(f"[action] Files    : {len(file_diffs)}")

    if not file_diffs:
        print("[action] No reviewable diff found. Skipping review.")
        sys.exit(0)

    # ------------------------------------------------------------------ #
    # 4. Send diff to Claude for review                                   #
    # ------------------------------------------------------------------ #
    print("[action] Sending diff to Claude for review …")
    reviewer = ClaudeReviewer(api_key=anthropic_api_key)
    review_data = reviewer.review_pr(pr_info, file_diffs)

    print(f"[action] Severity : {review_data.get('severity', 'N/A')}")
    print(f"[action] Files reviewed : {len(review_data.get('file_reviews', []))}")
    total_issues = sum(
        len(fr.get("issues", [])) for fr in review_data.get("file_reviews", [])
    )
    print(f"[action] Total issues   : {total_issues}")

    # ------------------------------------------------------------------ #
    # 5. Post review comments back to the PR                              #
    # ------------------------------------------------------------------ #
    print("[action] Posting review to GitHub …")
    poster = CommentPoster(token=github_token)
    poster.post_review(repo_name, pr_number, review_data)

    # ------------------------------------------------------------------ #
    # 6. Print summary to stdout (visible in Actions log)                 #
    # ------------------------------------------------------------------ #
    print("\n" + "=" * 60)
    print("REVIEW SUMMARY")
    print("=" * 60)
    print(review_data.get("summary", "No summary available."))
    print("=" * 60)
    print(f"\nOverall assessment : {review_data.get('overall_assessment', '')}")
    print(f"Severity decision  : {review_data.get('severity', '')}")
    print("\n[action] Review posted successfully.")


if __name__ == "__main__":
    main()
