"""Use the Claude API to generate a structured code review for a pull request."""

import json
import re

import anthropic


SYSTEM_PROMPT = """\
You are a senior software engineer conducting a thorough code review. Your job is to:
1. Identify bugs, security vulnerabilities, and correctness issues (HIGH severity).
2. Flag performance problems, poor error handling, and anti-patterns (MEDIUM severity).
3. Suggest style improvements, naming, and readability enhancements (LOW severity).
4. Recognise good practices and acknowledge them where appropriate.

Be constructive, precise, and actionable. Reference specific line numbers from the diff
when you raise issues. Each issue comment should be self-contained so it can be posted
directly as a GitHub review comment.

You MUST respond with a single JSON object that matches this exact schema — no markdown
fences, no extra text before or after:

{
  "overall_assessment": "<2-4 sentence summary of the PR quality>",
  "severity": "<one of: approve | comment | request_changes>",
  "file_reviews": [
    {
      "filename": "<path/to/file>",
      "issues": [
        {
          "line": <integer line number in the diff, or null if file-level>,
          "severity": "<high | medium | low>",
          "comment": "<actionable review comment>"
        }
      ],
      "suggestions": "<optional general suggestion for this file, or empty string>"
    }
  ],
  "summary": "<one-paragraph overall summary suitable for the top of the PR review>"
}
"""


def _build_user_prompt(pr_info: dict, file_diffs: list[dict]) -> str:
    lines = [
        f"## Pull Request: {pr_info['title']}",
        f"**Author:** {pr_info['author']}",
        f"**Base branch:** {pr_info['base_branch']}  →  **Head branch:** {pr_info['head_branch']}",
        "",
    ]

    if pr_info.get("body"):
        lines += ["**Description:**", pr_info["body"], ""]

    lines.append("## Changed Files\n")

    for diff in file_diffs:
        lines += [
            f"### `{diff['filename']}` ({diff['status']})",
            f"Additions: {diff['additions']}  Deletions: {diff['deletions']}",
            "```diff",
            diff["patch"],
            "```",
            "",
        ]

    lines.append(
        "\nPlease review the above diff and return your analysis as the JSON object described."
    )
    return "\n".join(lines)


class ClaudeReviewer:
    MODEL = "claude-3-5-sonnet-20241022"
    MAX_TOKENS = 4096

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def review_pr(self, pr_info: dict, file_diffs: list[dict]) -> dict:
        """
        Send the PR diff to Claude and return a structured review dict:

            {
                overall_assessment: str,
                severity: "approve" | "comment" | "request_changes",
                file_reviews: [{filename, issues: [{line, severity, comment}], suggestions}],
                summary: str,
            }
        """
        if not file_diffs:
            return {
                "overall_assessment": "No reviewable changes found in this PR.",
                "severity": "comment",
                "file_reviews": [],
                "summary": "This PR contains no diff with reviewable content (possibly only binary files).",
            }

        user_prompt = _build_user_prompt(pr_info, file_diffs)

        message = self.client.messages.create(
            model=self.MODEL,
            max_tokens=self.MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = message.content[0].text.strip()

        # Strip accidental markdown fences if the model added them
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        try:
            review = json.loads(raw)
        except json.JSONDecodeError as exc:
            # Fallback: wrap the raw text so the rest of the pipeline still works
            review = {
                "overall_assessment": "Claude returned an unparseable response.",
                "severity": "comment",
                "file_reviews": [],
                "summary": raw[:2000],
            }
            print(f"[WARNING] JSON parse error: {exc}")

        # Ensure required keys exist
        review.setdefault("overall_assessment", "")
        review.setdefault("severity", "comment")
        review.setdefault("file_reviews", [])
        review.setdefault("summary", "")

        return review
