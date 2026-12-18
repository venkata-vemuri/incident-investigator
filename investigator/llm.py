"""Create the model client. The anthropic package is imported only when a real client is needed."""
import os

DEFAULT_MODEL = "claude-sonnet-5-5"


def model_name() -> str:
    return os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL)


def make_client():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set. Set it for this session only; never commit it.")
    import anthropic
    return anthropic.Anthropic()
