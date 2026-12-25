<a href="https://beatapi.io/gpt-6-3-astra-api?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api"><img src="./assets/readme-hero.webp" width="100%" alt="GPT-6.3 Astra developer tools on BeatAPI"></a>

<p align="center"><a href="https://youtu.be/VirHRkHwaPc"><strong>▶ Watch 60s Launch Demo (EN)</strong></a> · <a href="https://youtu.be/aYf80AfVKVg">日本語</a> · <a href="https://youtu.be/iZKAASBNQUE">한국어</a> · <a href="https://youtu.be/C0U1_O926nM">Русский</a> · <a href="https://youtu.be/M5Qcw3aaJrs">Shorts</a> · <a href="https://beatapi.io/gpt-6-3-astra-api?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api">Live BeatAPI Pricing (75% Off) →</a></p>

[Astra prompts](https://github.com/BeatAPI/awesome-gpt-6-3-astra-prompts?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [3D prompt library](https://github.com/BeatAPI/awesome-3d-prompts?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [API starter](https://github.com/BeatAPI/gpt-6-3-astra-api?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [MCP server](https://github.com/BeatAPI/gpt-6-3-astra-mcp?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [n8n workflows](https://github.com/BeatAPI/n8n-nodes-gpt-6-3-astra?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api)

# GPT-6.3 Astra API starter kit

Run a tool call, resume a timed shot brief, or render and review a Blender scene through BeatAPI.

## Quick start

Create a [BeatAPI key](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) and export it as `BEATAPI_API_KEY`. From the repository root, use Python 3.10+ on macOS or Linux.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r python/requirements.txt
python -m python.client respond 'How many frames are in two seconds of this scene?'
python -m python.client chat 'Describe a rim light in one sentence.'
```

The first example asks Astra to call the local `scene_fps` function and sends its result back with the original call ID. The sample scene runs at 24 fps. Responses supports reasoning and tool calls. Chat Completions serves existing chat integrations.

## Switch clients

Use the same two values wherever a client exposes a compatible provider. The gateway advertises Responses and Chat Completions for this model.

```text
Base URL = https://api.beatapi.io/v1
Model ID = gpt-6.3-astra
```

| Client | Setup | Select or invoke Astra |
|---|---|---|
| Codex CLI | Merge [the provider block](configs/codex.toml) into `~/.codex/config.toml` | Set `model_provider="beatapi"` and `model="gpt-6.3-astra"` |
| OpenCode v2 | Merge [opencode.json](configs/opencode.json) into your project config | Select `beatapi/gpt-6.3-astra` |
| Cursor | Set OpenAI API key and custom base URL in [Models settings](configs/cursor.txt) | Add the model ID where custom models are available |
| Claude Code | Start the [local Messages bridge](configs/claude-gateway.yaml) and use [the two-terminal commands](configs/claude-host.sh) | Launch `claude --model gpt-6.3-astra` |
| OpenAI SDK | Read the key from your environment and set the base URL | [Run sdk.py](configs/sdk.py) |

The Claude Code host route translates Messages into Responses on loopback. For tool-only access, build the sibling MCP server and run [the MCP registration command](configs/claude-code.sh) from its repository. Other Claude client features depend on bridge support. Cursor model availability depends on the installed version and feature.

## Run with Node or cURL

```sh
npm ci && npm run build
node node/example.mjs respond 'Read the scene frame rate.'
node node/example.mjs chat 'Suggest a lens for a tabletop shot.'
bash curl/examples.sh responses
bash curl/examples.sh chat
BRIEF_FILE=shot-brief.txt bash curl/examples.sh cache
```

[TypeScript client and types](typescript/client.ts) compile to `dist/`. The cache sample sends the same long prefix twice with different questions. Inspect `usage.input_tokens_details.cached_tokens` to measure reuse. A cache hit depends on eligibility and timing.

## Run a clock-budgeted revision

```sh
python -m python.persistent 'Deliver a 12s storyboard with shot duration, camera move and lighting per shot.' --hours 4 --interval 1800 --limit 8
```

The local runner saves the draft, acceptance evidence, call count, next checkpoint and absolute deadline to `checkpoint.json`. Restart with the same criteria and path to resume. Use `--hours 8` or `--hours 24` for a longer first run. Every revision uses a separate request. The call cap and deadline bound future starts. A model's acceptance judgment still needs a human or task-specific test. The Node entry point shares this checkpoint format: `node node/persistent.mjs 'Your criteria'` with the Python environment active.

For a proof-writing session, make each checkpoint name the lemma, remaining assumptions and a counterexample check. For a systems refactor, use a bounded module and attach the current test result to the criteria. Independent verification matters before accepting either artifact.

## Render and review with a soundtrack

Install Blender and FFmpeg, put both on PATH, and supply a short WAV cue. Use a fresh output directory.

```sh
python -m python.render_review cue.wav shot-run --passes 2
# Or use the same render loop from Node
node node/render-loop.mjs cue.wav second-shot-run --passes 2
```

Each pass animates a beveled cube, exports 48 frames at 24 fps, muxes a two-second MP4, and saves the critique next to the movie. The default review sends four time-stamped frames and a WAV excerpt. A numeric exposure adjustment changes the next render. The model's prose is never executed as Blender code.

For **native video review**, add `--hosted-video` when the gateway supplies compatible hosted video IDs and supports server-side `video_read`. For an existing compatible ID use `VIDEO_FILE_ID=… bash curl/examples.sh media` or `node node/example.mjs review FILE_ID [cue.wav]`. A workflow upload URL alone cannot stand in for a hosted video ID. Native video may sample selected moments; timecode accuracy depends on the source and sampling.

A Three.js pipeline can export its own short shot with audio and use the same review request. For example, compare camera jitter at 0.5-second intervals against the previous render, then adjust the camera curve in your own scene code.

## Token costs

| Input length per request | Rate card | Input | Cached input | Cache write | Output |
|---|---|---:|---:|---:|---:|
| ≤272,000 tokens | BeatAPI | $2.00 | $0.10 | $2.50 | $10.00 |
| ≤272,000 tokens | OpenAI Standard | $8.00 | $0.40 | $10.00 | $40.00 |
| >272,000 tokens | BeatAPI | $4.00 | $0.20 | $5.00 | $15.00 |
| >272,000 tokens | OpenAI Standard | $16.00 | $0.80 | $20.00 | $60.00 |

USD per million tokens, checked December 12, 2026. Each BeatAPI rate is one quarter of the corresponding standard rate, matching GPT-6.2 Astra on this card. With 100,000 uncached input tokens and 1,000 output tokens, one standard-length request costs an estimated **$0.21 on BeatAPI** and **$0.84 at OpenAI Standard**. Media processing, retries and additional calls can change the total.

The published model limits are 1,050,000 context tokens and 128,000 maximum output tokens. Persistent Mode here is a client-run clock with checkpoints. The host must stay available or resume from its saved state.

[Model overview](https://beatapi.io/gpt-6-3-astra-api?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [API keys](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api) · [Documentation](https://beatapi.io/docs?utm_source=github&utm_medium=referral&utm_campaign=gpt-6-3-astra-api)
