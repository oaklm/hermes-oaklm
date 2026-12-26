# OakLM for Hermes Agent

[OakLM](https://oaklm.com/?ref=hermes) as a model provider in [Hermes Agent](https://github.com/NousResearch/hermes-agent): DeepSeek, GLM, Qwen and Nemotron through one OpenAI-compatible API, paid by the token from prepaid credit or with a 30-day plan.

This plugin is made by OakLM. OakLM is not affiliated with Nous Research.

## Set up

You need Hermes Agent 1.1.0 or newer.

1. Create an account on [oaklm.com](https://oaklm.com/?ref=hermes), then create an API key in the console. New accounts can start with $0.25 of free credit, no card needed. The number per day is limited, and each network gets one about once a month.
2. Install the plugin. Hermes asks for your key and saves it as `OAKLM_API_KEY`:

   ```bash
   hermes plugins install oaklm/hermes-oaklm --enable
   ```

3. Run `hermes model` and pick **OakLM**, or start with a model:

   ```bash
   hermes chat --provider oaklm -m deepseek-flash-4.1-cyber
   ```

## Models

The picker reads the models on sale from `GET https://api.oaklm.com/v1/models`. Prices are on [oaklm.com/models](https://oaklm.com/models?ref=hermes).

| Model | Context |
| --- | --- |
| `deepseek-flash-4.1-cyber` | 1,000,000 |
| `glm-5.3-flash-cyber` | 1,000,000 |
| `deepseek-v4.1-flash-1214` | 1,000,000 |
| `deepseek-v4-pro-0813` | 1,000,000 |
| `glm-5.3` | 1,000,000 |
| `qwen3.8-flash` | 1,000,000 |
| `nemotron-3-super-120b` | 262,144 |

`deepseek-flash-4.1-cyber` is the most stable one, so Hermes also uses it for background tasks such as summaries, unless you choose another model for them. Some of the others are sometimes busy. A request that fails before any answer text arrives is free.

## Good to know

- **Text only.** The models can't see images.
- **Up to 8,192 or 16,384 tokens per reply, depending on the model.** OakLM sets this limit, so the plugin leaves out the limit in Hermes's own settings.
- **Reasoning.** Hermes's reasoning effort is sent as `reasoning_effort`. If you haven't set one, the model's own default applies, and Qwen3.8 Flash answers without thinking. `nemotron-3-super-120b` has no reasoning setting.
- **Extra input tokens.** Each request to `nemotron-3-super-120b` includes about 2,000 extra input tokens, and one to `qwen3.8-flash` up to about 2,000.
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
