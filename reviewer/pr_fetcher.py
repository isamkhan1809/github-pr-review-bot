"""Fetch PR diff and metadata via GitHub API using PyGithub."""

from github import Github
from github.GithubException import GithubException


class PRFetcher:
    def __init__(self, token: str):
        self.gh = Github(token)

    def get_pr_diff(self, repo_name: str, pr_number: int) -> list[dict]:
        """
        Fetch the list of file diffs for a pull request.

        Returns a list of dicts:
            [{filename, patch, additions, deletions, status}, ...]

        Files without a patch (e.g. binary files) are skipped.
        """
        try:
            repo = self.gh.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            files = pr.get_files()

            diffs = []
            for f in files:
                if f.patch is None:
                    # Binary or very large file — nothing useful to review
                    continue
                diffs.append(
                    {
                        "filename": f.filename,
                        "patch": f.patch,
                        "additions": f.additions,
                        "deletions": f.deletions,
                        "status": f.status,  # added | modified | removed | renamed
                    }
                )
            return diffs

        except GithubException as exc:
            raise RuntimeError(
                f"Failed to fetch PR diff for {repo_name}#{pr_number}: {exc}"
            ) from exc

    def get_pr_info(self, repo_name: str, pr_number: int) -> dict:
        """
        Fetch high-level information about a pull request.

        Returns:
            {title, body, author, base_branch, head_branch}
        """
        try:
            repo = self.gh.get_repo(repo_name)
            pr = repo.get_pull(pr_number)

            return {
                "title": pr.title,
                "body": pr.body or "",
                "author": pr.user.login,
                "base_branch": pr.base.ref,
                "head_branch": pr.head.ref,
            }

        except GithubException as exc:
            raise RuntimeError(
                f"Failed to fetch PR info for {repo_name}#{pr_number}: {exc}"
            ) from exc
