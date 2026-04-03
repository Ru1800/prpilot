import asyncio
import logging

logger = logging.getLogger(__name__)


def mock_bug_findings():
    return [
        {
            "path": "src/auth.py",
            "line": 42,
            "severity": "high",
            "description": "Null check missing before accessing user.email — will crash if user is None.",
            "suggestion": "Add `if user is None: return None` before accessing user properties.",
        },
        {
            "path": "src/payments.py",
            "line": 17,
            "severity": "critical",
            "description": "Off-by-one error in loop — last item in array is never processed.",
            "suggestion": "Change `range(len(items) - 1)` to `range(len(items))`.",
        },
    ]


def mock_security_findings():
    return [
        {
            "path": "src/database.py",
            "line": 8,
            "severity": "critical",
            "description": "Hardcoded database password found in source code.",
            "suggestion": "Move credentials to environment variables and use os.getenv().",
        },
    ]


def mock_style_findings():
    return [
        {
            "path": "src/utils.py",
            "line": 55,
            "severity": "low",
            "description": "Function `process_data` is 120 lines long — too complex.",
            "suggestion": "Break into smaller functions, each with a single responsibility.",
        },
        {
            "path": "src/models.py",
            "line": 23,
            "severity": "medium",
            "description": "Variable name `x` is not descriptive.",
            "suggestion": "Rename to something meaningful like `user_count`.",
        },
    ]


async def run_all_agents(diff: str) -> dict:
    """
    Simulates running all 3 agents in parallel.
    Returns mock findings for testing the full pipeline.
    """
    logger.info("Starting mock multi-agent review...")

    # Simulate agents running in parallel
    await asyncio.sleep(1)

    bug_findings = mock_bug_findings()
    security_findings = mock_security_findings()
    style_findings = mock_style_findings()

    results = {
        "bugs": bug_findings,
        "security": security_findings,
        "style": style_findings,
        "total_issues": (
            len(bug_findings) +
            len(security_findings) +
            len(style_findings)
        ),
    }

    logger.info(
        f"Mock review complete — "
        f"{len(bug_findings)} bugs, "
        f"{len(security_findings)} security, "
        f"{len(style_findings)} style"
    )

    return results