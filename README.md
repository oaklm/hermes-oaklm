# OakLM for Hermes Agent

[OakLM](https://oaklm.com/?ref=hermes) as a model provider in [Hermes Agent](https://github.com/NousResearch/hermes-agent): DeepSeek, GLM, Kimi, Gemini, Qwen, MiniMax, Grok and Mistral through one OpenAI-compatible API, paid by the token from prepaid credit or with a 30-day plan.

This plugin is made by OakLM. OakLM is not affiliated with Nous Research.

## Set up

You need Hermes Agent 1.1.0 or newer.

1. Create an account on [oaklm.com](https://oaklm.com/?ref=hermes), then create an API key in the console. Top-ups start at $5, and the credit never expires.
2. Install the plugin. Hermes asks for your key and saves it as `OAKLM_API_KEY`:

   ```bash
   hermes plugins install oaklm --enable
   ```

3. Run `hermes model` and pick **OakLM**, or start with a model:

   ```bash
   hermes chat --provider oaklm -m deepseek-v4.1-flash-1214
   ```

## Models

The picker reads the models on sale from `GET https://api.oaklm.com/v1/models`. Prices are on [oaklm.com/models](https://oaklm.com/models?ref=hermes).

| Model | Context |
| --- | --- |
| `deepseek-v4.1-flash-1214` | 1,000,000 |
| `glm-5.4` | 1,000,000 |
| `kimi-k3.2-flash` | 1,000,000 |
| `gemini-4-neon` | 1,000,000 |
| `kimi-k3.1-pro` | 1,000,000 |
| `qwen4-max` | 983,000 |
| `minimax-m4` | 1,000,000 |
| `grok-4.7` | 500,000 |
| `mistral-5-flash` | 1,000,000 |
| `deepseek-v4-pro-0813` | 1,000,000 |
| `glm-5.3` | 1,000,000 |

Independent resellers answer for `kimi-k3.2-flash`, `gemini-4-neon`, `kimi-k3.1-pro`, `qwen4-max`, `minimax-m4`, `grok-4.7` and `mistral-5-flash`, and during an outage also for `deepseek-v4.1-flash-1214`, `deepseek-v4-pro-0813` and `glm-5.3`. They could read what you send, so leave out passwords and private data there.

`deepseek-v4.1-flash-1214` costs the least, so Hermes also uses it for background tasks such as summaries, unless you choose another model for them. Models are sometimes busy, and the picker then leaves them out. A request that fails before any answer text arrives is free.

## Good to know

- **Pictures.** Nine of the eleven models read them: attach one, or let Hermes open an image file with its vision tool. `deepseek-v4-pro-0813` and `glm-5.3` take text only, so Hermes has `deepseek-v4.1-flash-1214` describe an attached picture for them. We checked all three ways with Hermes 1.1.2 on 1 January 2027.
- **Up to 8,192 or 16,384 tokens per reply, depending on the model.** OakLM sets this limit, so the plugin leaves out the limit in Hermes's own settings.
- **Reasoning.** Hermes's reasoning effort is sent as `reasoning_effort`. If you haven't set one, the model's own default applies.
- **Cost.** What you were charged is in the OakLM console under Request logs.

## What it does with your data

- The plugin declares one model provider and nothing else: no tools, hooks, commands, background work or file access. It has no telemetry and never updates itself.
- Hermes sends your prompts, conversation history, tool definitions and tool results to `https://api.oaklm.com/v1` (or `OAKLM_BASE_URL`, if you set it) with your `OAKLM_API_KEY`. It reads the model list from the same address.
- OakLM does not store prompts or replies. It keeps request metadata such as the model, time, status and token counts. The model providers it uses may keep content under their own policies. See the [privacy policy](https://oaklm.com/privacy).
- Usage is charged to your OakLM account.

## Development

```bash
hermes plugins validate . --require-sdk
python -m unittest test_plugin   # with Hermes installed
```

MIT licence. Questions: support@oaklm.com
