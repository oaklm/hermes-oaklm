"""OakLM as a Hermes model provider: pick OakLM in ``hermes model`` or pass ``--provider oaklm``.

OakLM (https://oaklm.com) is an OpenAI-compatible API for language models, paid per token from prepaid
credit or with a 30-day plan. What this plugin adds over a custom endpoint:

* The picker lists the models on sale now, read from OakLM's own model list.
* The context window, tool support, reasoning and picture input are declared for each model.
* Hermes's reasoning effort goes out as ``reasoning_effort``. With none set, the model's default applies.
* Hermes leaves the output limit to OakLM, so a retry after a cut-off reply never asks for more than it allows.

The plugin declares one model provider and nothing else. It opens no connections, reads no credentials and
touches no files: Hermes reads ``OAKLM_API_KEY`` and makes every request.
"""

from __future__ import annotations

from typing import Any

from hermes_sdk import Plugin
from hermes_sdk.providers import ProviderProfile

# The levels the API accepts.
EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra")

# id -> context window in tokens, from https://oaklm.com/models on 2027-01-01.
# The picker reads GET https://api.oaklm.com/v1/models live. This is the fallback, and what Hermes knows
# about each model.
MODELS: dict[str, int] = {
    "deepseek-v4.1-flash-1214": 1_000_000,
    "glm-5.4": 1_000_000,
    "kimi-k3.2-flash": 1_000_000,
    "gemini-4-neon": 1_000_000,
    "kimi-k3.1-pro": 1_000_000,
    "qwen4-max": 983_000,
    "minimax-m4": 1_000_000,
    "grok-4.7": 500_000,
    "mistral-5-flash": 1_000_000,
    "deepseek-v4-pro-0813": 1_000_000,
    "glm-5.3": 1_000_000,
}

# These two take text only. All others read pictures, also the ones that a tool returns.
TEXT_ONLY = {"deepseek-v4-pro-0813", "glm-5.3"}


def effort_for(reasoning_config: Any) -> str | None:
    """The ``reasoning_effort`` to send, or None to leave it out and use the model's default."""
    if not isinstance(reasoning_config, dict):
        return None
    if reasoning_config.get("enabled") is False:
        return "none"
    effort = str(reasoning_config.get("effort") or "").strip().lower()
    return effort if effort in EFFORTS else None


class OakLMProfile(ProviderProfile):
    """OakLM's Chat Completions API."""

    def build_api_kwargs_extras(
        self, *, reasoning_config: dict | None = None, model: str | None = None, **context: Any
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        effort = effort_for(reasoning_config)
        return {}, ({"reasoning_effort": effort} if effort else {})


plugin = Plugin()

plugin.provider(
    OakLMProfile(
        name="oaklm",
        display_name="OakLM",
        description="OakLM - DeepSeek, GLM and Kimi by the token",
        signup_url="https://oaklm.com/?ref=hermes",
        env_vars=("OAKLM_API_KEY", "OAKLM_BASE_URL"),
        base_url="https://api.oaklm.com/v1",
        auth_type="api_key",
        api_mode="chat_completions",
        # Summaries and other background tasks. It is the model that costs the least.
        default_aux_model="deepseek-v4.1-flash-1214",
        # OakLM does not enforce JSON, so Hermes asks for it in the message instead.
        unsupported_response_formats=("json_object", "json_schema"),
        fallback_models=tuple(MODELS),
        model_capabilities={
            model: {
                "context_window": context_window,
                "supports_tools": True,
                "supports_reasoning": True,
                "supports_vision": model not in TEXT_ONLY,
                # OakLM ends a reply at each model's own limit by itself, so no number is needed here.
                "unsupported_params": ("max_tokens", "max_completion_tokens"),
            }
            for model, context_window in MODELS.items()
        },
    )
)
