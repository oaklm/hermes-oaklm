"""OakLM as a Hermes model provider: pick OakLM in ``hermes model`` or pass ``--provider oaklm``.

OakLM (https://oaklm.com) is an OpenAI-compatible API for text models, paid per token from prepaid credit or
with a 30-day plan. What this plugin adds over a custom endpoint:

* The picker lists the models on sale now, read from OakLM's own model list.
* The context window, tool support, reasoning and text-only input are declared for each model.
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

# id -> (context window in tokens, takes a reasoning effort), from https://oaklm.com/models on 2026-12-28.
# The picker reads GET https://api.oaklm.com/v1/models live. This is the fallback, and what Hermes knows
# about each model.
MODELS: dict[str, tuple[int, bool]] = {
    "deepseek-flash-4.1-cyber": (1_000_000, True),
    "kimi-k3.1-pro-cyber": (1_000_000, True),
    "glm-5.4": (1_000_000, True),
    "kimi-k3.2-flash": (1_000_000, True),
    "deepseek-v4.1-flash-1214": (1_000_000, True),
    "deepseek-v4-pro-0813": (1_000_000, True),
    "glm-5.3": (1_000_000, True),
    "glm-5.3-flash": (1_000_000, True),
    "qwen3.8-max": (1_000_000, True),
    "qwen3.8-flash": (1_000_000, True),
    "mimo-v2.6-pro": (1_000_000, True),
    "mimo-v2.6-flash": (700_000, True),
    "nemotron-3-super-120b": (262_144, False),
    "oak-flash": (240_000, True),
    "gpt-6.2-sol": (922_000, False),
    "gpt-6.1-terra": (922_000, False),
}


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
        effort = effort_for(reasoning_config) if MODELS.get(model or "", (0, True))[1] else None
        return {}, ({"reasoning_effort": effort} if effort else {})


plugin = Plugin()

plugin.provider(
    OakLMProfile(
        name="oaklm",
        display_name="OakLM",
        description="OakLM - DeepSeek, GLM, Kimi, Qwen and GPT by the token",
        signup_url="https://oaklm.com/?ref=hermes",
        env_vars=("OAKLM_API_KEY", "OAKLM_BASE_URL"),
        base_url="https://api.oaklm.com/v1",
        auth_type="api_key",
        api_mode="chat_completions",
        # Summaries and other background tasks. It is OakLM's most stable model.
        default_aux_model="deepseek-flash-4.1-cyber",
        # OakLM does not enforce JSON, so Hermes asks for it in the message instead.
        unsupported_response_formats=("json_object", "json_schema"),
        fallback_models=tuple(MODELS),
        model_capabilities={
            model: {
                "context_window": context_window,
                "supports_tools": True,
                "supports_reasoning": reasoning,
                "supports_vision": False,
                # OakLM ends a reply at each model's own limit by itself, so no number is needed here.
                "unsupported_params": ("max_tokens", "max_completion_tokens"),
            }
            for model, (context_window, reasoning) in MODELS.items()
        },
    )
)
