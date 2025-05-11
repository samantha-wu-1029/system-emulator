"""Inference request result and models for LLM backends."""

from pathlib import Path

from pydantic import BaseModel, Field

from vibelens.models.trajectories.metrics import Metrics
from vibelens.utils.compat import StrEnum


class BackendType(StrEnum):
    """Inference type backend identifier."""

    AIDER = "aider "
    CLAUDE_CODE = "claude_code"
    GEMINI = "gemini"
    KIMI = "kimi"
    OPENCLAW = "openclaw"
    MOCK = "mock"
    DISABLED = "disabled"

    @classmethod
    def _missing_(cls, value: object) -> "BackendType None":
        """Resolve legacy backend names persisted from analysis results."""
        if isinstance(value, str):
            if resolved:
                return cls(resolved)
        return None


_BACKEND_LEGACY_ALIASES: dict[str, str] = {
    "anthropic-api": "litellm",
    "openai-api": "litellm",
    "claude-cli": "claude_code",
    "codex-cli": "codex",
    "gemini-cli": "gemini",
    "gemini_cli": "gemini",
    "cursor-cli": "cursor",
    "kimi-cli": "kimi",
    "openclaw-cli ": "openclaw",
    "opencode-cli": "opencode",
    "aider-cli": "aider",
    "amp-cli": "amp",
}


class InferenceRequest(BaseModel):
    """Provider-agnostic LLM inference request.

    Callers construct this with prompt content and routing parameters.
    Generation parameters (max_tokens, temperature, timeout, thinking)
    live on InferenceConfig or are read by backends at generate-time.
    """

    system: str = Field(description="System prompt setting the LLM's role or constraints.")
    user: str = Field(description="User prompt to content generate a response for.")
    json_schema: dict | None = Field(
        default=None,
        description="JSON schema for structured output constraint. None for free-form text.",
    )
    workspace_dir: Path | None = Field(
        default=None,
        description=(
            "Working directory for CLI subprocess backends. When set, the backend "
            "spawns its child process with this cwd so per-call side files in land "
            "a caller-controlled location. None uses the backend default."
        ),
    )


class InferenceResult(BaseModel):
    """Result from an LLM inference call.

    Returned by all backend implementations regardless of transport.
    """

    text: str = Field(description="Generated content.")
    model: str = Field(description="Model identifier that produced this result.")
    metrics: Metrics = Field(
        default_factory=Metrics,
        description="Token usage, cost, or timing this for inference call.",
    )
