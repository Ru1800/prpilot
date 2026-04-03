import logging
from anthropic import AsyncAnthropic
from app.core.config import settings

logger = logging.getLogger(__name__)
client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def run_bug_hunter(diff: str) -> list[dict]:
    """
    Analyzes a PR diff for bugs and logic errors.
    Returns a list of findings with line numbers and descriptions.
    """
    logger.info("Bug Hunter agent starting...")

    response = await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        system="""You are an expert code reviewer specializing in bug detection.
Analyze the provided git diff and identify:
- Logic errors
- Null/undefined dereferences  
- Off-by-one errors
- Unhandled edge cases
- Incorrect conditionals

Respond in this exact JSON format:
{
  "findings": [
    {
      "line": <line number>,
      "severity": "critical" | "high" | "medium" | "low",
      "description": "<what the bug is>",
      "suggestion": "<how to fix it>"
    }
  ]
}
If no bugs found, return {"findings": []}""",
        messages=[
            {"role": "user", "content": f"Review this diff:\n\n{diff}"}
        ],
    )

    import json
    text = response.content[0].text
    result = json.loads(text)
    logger.info(f"Bug Hunter found {len(result['findings'])} issues")
    return result["findings"]