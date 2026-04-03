import hashlib
import hmac
import json
import logging

from fastapi import APIRouter, Header, HTTPException, Request, BackgroundTasks
from app.services.pr_handler import handle_pull_request_event
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks", tags=["webhooks"])


def verify_github_signature(payload: bytes, signature: str) -> bool:
    if not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(
        settings.GITHUB_WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)


@router.post("/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(..., alias="X-GitHub-Event"),
    x_hub_signature_256: str = Header(..., alias="X-Hub-Signature-256"),
):
    payload_bytes = await request.body()

    if not verify_github_signature(payload_bytes, x_hub_signature_256):
        logger.warning("Invalid webhook signature received")
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = json.loads(payload_bytes)
    action = payload.get("action", "")

    logger.info(f"GitHub event: {x_github_event} / action: {action}")

    if x_github_event == "pull_request" and action in ("opened", "synchronize", "reopened"):
        background_tasks.add_task(handle_pull_request_event, payload)
        return {"status": "accepted", "event": x_github_event, "action": action}

    return {"status": "ignored", "event": x_github_event, "action": action}