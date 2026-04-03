import json
import logging
from anthropic import AsyncAnthropic
from app.core.config import settings

logger = logging.getLogger(__name__)
client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def run_security_scanner(diff: str) -> list[dict]:
    """
    Analyzes a PR diff for security vulnerabilities.
    Returns a list of findings with line numbers and descriptions.
    """
    logger.info("Security Scanner agent starting...")

    response = await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        system="""You are an expert security engineer specializing in code vulnerability detection.
Analyze the provided git diff and identify:
- SQL injection risks
- Hardcoded secrets or API keys
- Insecure authentication or authorization
- Cross-site scripting (XSS) vulnerabilities
- Sensitive data exposure
- Insecure dependencies

Respond in this exact JSON format:
{
  "findings": [
    {
      "line": <line number>,
      "severity": "critical" | "high" | "medium" | "low",
      "description": "<what the vulnerability is>",
      "suggestion": "<how to fix it>"
    }
  ]
}
If no issues found, return {"findings": []}""",
        messages=[
            {"role": "user", "content": f"Review this diff:\n\n{diff}"}
        ],
    )

    text = response.content[0].text
    result = json.loads(text)
    logger.info(f"Security Scanner found {len(result['findings'])} issues")
    return result["findings"]