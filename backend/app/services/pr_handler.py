import logging
import httpx
from typing import Any
from datetime import datetime
from sqlalchemy import select
from app.agents.orchestrator import run_all_agents
from app.services.github_client import post_review_comments
from app.db.session import AsyncSessionLocal
from app.models.review import Repository, Review

logger = logging.getLogger(__name__)


class PREvent:
    def __init__(self, payload: dict[str, Any]):
        pr = payload["pull_request"]
        repo = payload["repository"]

        self.action: str = payload.get("action", "")
        self.pr_number: int = pr["number"]
        self.pr_title: str = pr["title"]
        self.pr_body: str = pr.get("body") or ""
        self.base_branch: str = pr["base"]["ref"]
        self.head_branch: str = pr["head"]["ref"]
        self.head_sha: str = pr["head"]["sha"]
        self.pr_url: str = pr["html_url"]
        self.diff_url: str = pr["diff_url"]
        self.repo_full_name: str = repo["full_name"]
        self.installation_id: int | None = (
            payload.get("installation", {}).get("id")
        )


async def fetch_diff(diff_url: str) -> str:
    """Fetches the raw diff from GitHub."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            diff_url,
            headers={"Accept": "application/vnd.github.v3.diff"},
            follow_redirects=True,
        )
        response.raise_for_status()
        return response.text


async def get_or_create_repo(session, event: PREvent) -> Repository:
    """Gets existing repo record or creates a new one."""
    result = await session.execute(
        select(Repository).where(
            Repository.full_name == event.repo_full_name
        )
    )
    repo = result.scalar_one_or_none()

    if not repo:
        repo = Repository(
            full_name=event.repo_full_name,
            installation_id=event.installation_id,
        )
        session.add(repo)
        await session.flush()
        logger.info(f"New repo registered: {event.repo_full_name}")

    return repo


async def handle_pull_request_event(payload: dict[str, Any]) -> None:
    event = PREvent(payload)
    logger.info(f"Processing PR #{event.pr_number} on {event.repo_full_name}")

    async with AsyncSessionLocal() as session:
        # Get or create repo record
        repo = await get_or_create_repo(session, event)

        # Create review record with pending status
        review = Review(
            repo_id=repo.id,
            pr_number=event.pr_number,
            pr_title=event.pr_title,
            pr_url=event.pr_url,
            head_sha=event.head_sha,
            status="pending",
        )
        session.add(review)
        await session.flush()

        try:
            # Fetch the diff
            try:
                diff = await fetch_diff(event.diff_url)
                logger.info(f"Diff fetched — {len(diff)} characters")
            except Exception:
                    logger.warning("Could not fetch diff — using mock diff for testing")
                    diff = "mock diff content for testing"

            

            # Run all 3 agents in parallel
            results = await run_all_agents(diff)
            logger.info(f"Agents complete — {results['total_issues']} total issues found")

            ## Post findings as inline GitHub comments
            try:
                await post_review_comments(
                    repo_full_name=event.repo_full_name,
                    pr_number=event.pr_number,
                    head_sha=event.head_sha,
                    findings=results,
                )
            except Exception as e:
                logger.warning(f"Could not post GitHub comments: {e}")

            # Update review record with findings
            review.status = "completed"
            review.bug_findings = results["bugs"]
            review.security_findings = results["security"]
            review.style_findings = results["style"]
            review.total_issues = results["total_issues"]
            review.completed_at = datetime.utcnow()

        except Exception as e:
            review.status = "failed"
            logger.error(f"Review failed for PR #{event.pr_number}: {e}")

        await session.commit()
        logger.info(f"Review #{review.id} saved to database")

        