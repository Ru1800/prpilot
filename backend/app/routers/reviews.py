import logging
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.review import Review

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.get("")
async def get_reviews(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review).order_by(Review.created_at.desc()).limit(50)
    )
    reviews = result.scalars().all()
    return [
        {
            "id": r.id,
            "pr_number": r.pr_number,
            "pr_title": r.pr_title,
            "pr_url": r.pr_url,
            "status": r.status,
            "total_issues": r.total_issues,
            "bug_findings": r.bug_findings or [],
            "security_findings": r.security_findings or [],
            "style_findings": r.style_findings or [],
            "created_at": r.created_at,
        }
        for r in reviews
    ]