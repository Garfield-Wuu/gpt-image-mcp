# gpt-image-mcp

> Generate images with **OpenAI `gpt-image-2`** directly from your MCP client (Claude Code, and any MCP host) — or from the command line.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/model_ctx_protocol-1.8-6a4caf)](https://modelcontextprotocol.io)

A tiny, dependency-light MCP server that turns a natural-language request into a local
PNG, rendered by OpenAI's **gpt-image-2** model. Works against the official OpenAI API
*or* any OpenAI-compatible endpoint (resellers, proxies, self-hosted gateways) via a
single environment variable.

---

## ✨ Features

- **Two entrypoints, one core.** The same generation logic powers both an MCP server
  and a plain CLI.
  - `gpt-image-mcp --mcp` → stdio MCP server with `generate_image` / `list_images` tools
  - `gpt-image-mcp "a cat in a spacesuit"` → one-shot CLI generation
- **Any OpenAI-compatible backend.** Point `OPENAI_BASE_URL` anywhere you like.
- **Quality tiers** map to `gpt-image-2`'s own `low` / `medium` / `high` knob. No extra
  models, no extra cost surprises.
- **Keys never in code.** Everything is env-driven — secrets stay out of your repo.
- **Async-safe.** Images stream to disk as base64-decoded PNGs locally; the API never
  writes to your disk for you.

## 🧰 Requirements

- Python **3.10+**
- An OpenAI API key, or an OpenAI-compatible endpoint (reseller / gateway / self-hosted)
  that serves `gpt-image-2` (or a compatible model you set via `GPT_IMAGE_MODEL`).
- Python `>=3.10`, installable via `pip` or `uv`.

## 📦 Install

### From PyPI

```bash
pip install gpt-image-mcp           # pip
# or
uv tool install gpt-image-mcp       # uv
```

### From source

```bash
git clone https://github.com/Garfield-Wuu/gpt-image-mcp
cd gpt-image-mcp
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## ⚙️ Configuration

All configuration is via environment variables:

| Variable             | Required | Default                     | Description                                              |
|----------------------|----------|-----------------------------|----------------------------------------------------------|
| `OPENAI_API_KEY`     | ✅       | —                           | Your API key (official or reseller). Never hardcode it.  |
| `OPENAI_BASE_URL`    | ❌       | `https://api.openai.com/v1` | Any OpenAI-compatible endpoint base URL (incl. `/v1`).   |
| `GPT_IMAGE_MODEL`    | ❌       | `gpt-image-2`               | Model name served by the endpoint.                       |
| `GPT_IMAGE_OUT`      | ❌       | `<cwd>/out`                 | Directory where generated PNGs are saved.                |

> **Tip:** The default base URL is the official OpenAI endpoint. To use a reseller or
> proxy, just set `OPENAI_BASE_URL` to its `/v1` root — nothing else changes.

## 🚀 Usage

### As an MCP server (Claude Code)

Register the server (replace `~/.venv` with your actual env path):

```bash
claude mcp add gpt-image -s user \
  --env OPENAI_API_KEY="$OPENAI_API_KEY" \
  --env OPENAI_BASE_URL="$OPENAI_BASE_URL" \
  --env GPT_IMAGE_OUT="$PWD/out" \
  -- gpt-image-mcp --mcp
```

Restart Claude Code, and two tools become available:

- **`generate_image`** — generate an image and save it locally.
  ```
  ┌─────────────────────────────────────────────────────────────┐
  │ "画出:一只戴宇航头盔的橘猫,星际背景,电影感布光"             │
  │    → gpt-image-mcp → local PNG → absolute path returned    │
  └─────────────────────────────────────────────────────────────┘
  ```
  Parameters: `prompt` (required), `size`, `quality`, `out_name`.
- **`list_images`** — list previously generated PNGs (newest first).

Verify it's connected:

```bash
claude mcp list
# gpt-image  …  ✔ Connected
```

### As a CLI

```bash
export OPENAI_API_KEY="sk-..."
gpt-image-mcp "a cyberpunk orange tabby cat, neon rain, cinematic" \
  --size 1536x1024 --quality high --out ./out/hero.png
```

Without `--no-interactive`, the CLI lets you pick size/quality interactively when a TTY
is present.

## 🖼️ Parameters

**`size`** — canvas orientation:

| Value        | Orientation |
|--------------|-------------|
| `1024x1024`  | Square      |
| `1536x1024`  | Landscape   |
| `1024x1536`  | Portrait    |

**`quality`** — `gpt-image-2`'s own quality knob (single model; trade-off is
speed/cost vs. detail):

| Value    | Use case                         |
|----------|----------------------------------|
| `low`    | Drafts / quick thumbnails        |
| `medium` | Balanced default                 |
| `high`   | Final hero art, more detail/slower |

## 🛠️ Development

```bash
pip install -e ".[dev]"
ruff check .            # lint
mypy src/               # type-check (if used)
pytest                  # run tests
python -m build         # build sdist + wheel
```

Layout:

```
src/gpt_image_mcp/
├── img_core.py    # shared generation logic (no MCP dependency)
├── mcp_server.py  # FastMCP server: generate_image / list_images
└── __main__.py    # CLI + MCP entrypoints
```

## 🔐 Security

- **Your API key is never embedded in this package.** It is read from
  `OPENAI_API_KEY` at call time.
- Nothing is logged or transmitted beyond the single image-generation request.
- The `.env` and `out/` directories are git-ignored by default.

## 📝 Notes & caveats

- Each request typically takes ~10–60 s depending on endpoint and quality tier.
- This project is **not affiliated with OpenAI**; it's an independent MCP wrapper.
- `gpt-image-2` returns images as base64 by default, which this tool decodes and writes
  to disk locally. A `url` fallback is also handled.

## 📄 License

[MIT](LICENSE) © Garfield-Wuu.

## ⭐ Support

If this saved you a rabbit hole, a star is appreciated. Issues and PRs welcome.
