import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com"


async def post_review_comments(
    repo_full_name: str,
    pr_number: int,
    head_sha: str,
    findings: dict,
) -> None:
    """
    Posts all agent findings as inline review comments on the PR.
    """
    headers = {
        "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
    }

    comments = []

    # Build comments from all 3 agents
    for finding in findings.get("bugs", []):
        comments.append({
            "path": finding.get("path", ""),
            "line": finding.get("line", 1),
            "body": f"🐛 **Bug Hunter** `{finding['severity'].upper()}`\n\n{finding['description']}\n\n💡 **Fix:** {finding['suggestion']}",
        })

    for finding in findings.get("security", []):
        comments.append({
            "path": finding.get("path", ""),
            "line": finding.get("line", 1),
            "body": f"🔒 **Security Scanner** `{finding['severity'].upper()}`\n\n{finding['description']}\n\n💡 **Fix:** {finding['suggestion']}",
        })

    for finding in findings.get("style", []):
        comments.append({
            "path": finding.get("path", ""),
            "line": finding.get("line", 1),
            "body": f"🎨 **Style Reviewer** `{finding['severity'].upper()}`\n\n{finding['description']}\n\n💡 **Fix:** {finding['suggestion']}",
        })

    if not comments:
        logger.info("No findings to post")
        return

    # Post as a single PR review with all comments
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GITHUB_API}/repos/{repo_full_name}/pulls/{pr_number}/reviews",
            headers=headers,
            json={
                "commit_id": head_sha,
                "event": "COMMENT",
                "comments": comments,
            },
        )
        response.raise_for_status()
        logger.info(
            f"Posted {len(comments)} comments on PR #{pr_number}"
        )