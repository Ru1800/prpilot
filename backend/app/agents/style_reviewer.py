import json
import logging
from anthropic import AsyncAnthropic
from app.core.config import settings

logger = logging.getLogger(__name__)
client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def run_style_reviewer(diff: str) -> list[dict]:
    """
    Analyzes a PR diff for style and best practice violations.
    Returns a list of findings with line numbers and descriptions.
    """
    logger.info("Style Reviewer agent starting...")

    response = await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        system="""You are an expert software engineer specializing in code quality and best practices.
Analyze the provided git diff and identify:
- Poor naming conventions
- Functions that are too long or complex
- Missing error handling
- Code duplication
- Unclear or missing comments on complex logic
- Violations of single responsibility principle

Respond in this exact JSON format:
{
  "findings": [
    {
      "line": <line number>,
      "severity": "medium" | "low",
      "description": "<what the style issue is>",
      "suggestion": "<how to improve it>"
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
    logger.info(f"Style Reviewer found {len(result['findings'])} issues")
    return result["findings"]