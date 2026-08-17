# gpt-image-mcp

> Generate images with **OpenAI `gpt-image-2`** directly from your MCP client (Claude Code, and any MCP host) — or from the command line.
>
> 通过 MCP 客户端(Claude Code 及任何 MCP 宿主)或命令行,直接用 **OpenAI `gpt-image-2`** 生图。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/model_ctx_protocol-1.8-6a4caf)](https://modelcontextprotocol.io)

A tiny, dependency-light MCP server that turns a natural-language request into a local
PNG, rendered by OpenAI's **gpt-image-2** model. Works against the official OpenAI API
*or* any OpenAI-compatible endpoint (resellers, proxies, self-hosted gateways) via a
single environment variable.

一个轻量、零冗余依赖的 MCP server,把你的自然语言请求渲染成本地 PNG,由 OpenAI **gpt-image-2**
模型生成。既可连官方 OpenAI API,*也可*通过单个环境变量切换任意 OpenAI 兼容端点(中转商、代理、自建网关)。

---

## ✨ Features / 特性

- **Two entrypoints, one core.** The same generation logic powers both an MCP server
  and a plain CLI.
- **双入口,单核心。** 同一套生图逻辑支撑 MCP server 与纯 CLI。
  - `gpt-image-mcp --mcp` → stdio MCP server with `generate_image` / `list_images` tools
  - `gpt-image-mcp "a cat in a spacesuit"` → one-shot CLI generation
- **Any OpenAI-compatible backend.** Point `OPENAI_BASE_URL` anywhere you like.
- **任意 OpenAI 兼容后端。** 把 `OPENAI_BASE_URL` 指到哪都行。
- **Quality tiers** map to `gpt-image-2`'s own `low` / `medium` / `high` knob. No extra
  models, no extra cost surprises.
- **质量档位**对应 `gpt-image-2` 自身的 `low` / `medium` / `high` 旋钮,不引入额外模型、无额外成本意外。
- **Keys never in code.** Everything is env-driven — secrets stay out of your repo.
- **密钥从不进代码。** 全部走环境变量,密钥不落仓库。
- **Async-safe.** Images stream to disk as base64-decoded PNGs locally; the API never
  writes to your disk for you.
- **异步安全。** 图片以 base64 解码后流式写本地 PNG,API 不会擅自往你磁盘写东西。

## 🧰 Requirements / 环境要求

- Python **3.10+**
- An OpenAI API key, or an OpenAI-compatible endpoint (reseller / gateway / self-hosted)
  that serves `gpt-image-2` (or a compatible model you set via `GPT_IMAGE_MODEL`).
- 需要 OpenAI API key,或提供 `gpt-image-2`(或通过 `GPT_IMAGE_MODEL` 指定的兼容模型)的
  OpenAI 兼容端点(中转商 / 网关 / 自托管)。
- Python `>=3.10`, installable via `pip` or `uv`. / 可用 `pip` 或 `uv` 安装。

## 📦 Install / 安装

### From PyPI / 从 PyPI

```bash
pip install gpt-image-mcp           # pip
# or / 或
uv tool install gpt-image-mcp       # uv
```

### From source / 从源码

```bash
git clone https://github.com/Garfield-Wuu/gpt-image-mcp
cd gpt-image-mcp
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -e .
```

## ⚙️ Configuration / 配置

All configuration is via environment variables: / 全部通过环境变量配置。

| Variable | Required / 必填 | Default / 默认 | Description / 说明 |
|---|---|---|---|
| `OPENAI_API_KEY` | ✅ | — | Your API key (official or reseller). Never hardcode it. 你的 API key(官方或中转商)。绝不硬编码。 |
| `OPENAI_BASE_URL` | ❌ | `https://api.openai.com/v1` | Any OpenAI-compatible endpoint base URL (incl. `/v1`). 任意 OpenAI 兼容端点根 URL(含 `/v1`)。 |
| `GPT_IMAGE_MODEL` | ❌ | `gpt-image-2` | Model name served by the endpoint. 端点提供的模型名。 |
| `GPT_IMAGE_OUT` | ❌ | `<cwd>/out` | Directory where generated PNGs are saved. 生成 PNG 的保存目录。 |

> **Tip:** The default base URL is the official OpenAI endpoint. To use a reseller or
> proxy, just set `OPENAI_BASE_URL` to its `/v1` root — nothing else changes.
>
> **提示:** 默认 base URL 是官方 OpenAI 端点。要用中转商或代理,只需把 `OPENAI_BASE_URL`
> 设为它的 `/v1` 根目录——其他地方都不用改。

## 🚀 Usage / 使用

### As an MCP server (Claude Code) / 作为 MCP server

Register the server (replace `~/.venv` with your actual env path): / 注册 server(把 `~/.venv` 换成你的实际环境路径):

```bash
claude mcp add gpt-image -s user \
  --env OPENAI_API_KEY="$OPENAI_API_KEY" \
  --env OPENAI_BASE_URL="$OPENAI_BASE_URL" \
  --env GPT_IMAGE_OUT="$PWD/out" \
  -- gpt-image-mcp --mcp
```

Restart Claude Code, and two tools become available: / 重启 Claude Code,两个工具即可用:

- **`generate_image`** — generate an image and save it locally. 生成图片并保存到本地。
  ```
  ┌─────────────────────────────────────────────────────────────┐
  │ "画出:一只戴宇航头盔的橘猫,星际背景,电影感布光"             │
  │    → gpt-image-mcp → local PNG → absolute path returned    │
  └─────────────────────────────────────────────────────────────┘
  ```
  Parameters / 参数: `prompt` (required / 必填), `size`, `quality`, `out_name`.
- **`list_images`** — list previously generated PNGs (newest first). 列出之前生成的 PNG(新→旧)。

Verify it's connected / 验证已连接:

```bash
claude mcp list
# gpt-image  …  ✔ Connected
```

### As a CLI / 作为命令行

```bash
export OPENAI_API_KEY="sk-..."
gpt-image-mcp "a cyberpunk orange tabby cat, neon rain, cinematic" \
  --size 1536x1024 --quality high --out ./out/hero.png
```

Without `--no-interactive`, the CLI lets you pick size/quality interactively when a TTY
is present. / 不带 `--no-interactive` 且在 TTY 下运行时,CLI 会交互式让你选尺寸/质量。

## 🖼️ Parameters / 参数

**`size`** — canvas orientation / 画布方向:

| Value / 值 | Orientation / 方向 |
|---|---|
| `1024x1024` | Square / 方形 |
| `1536x1024` | Landscape / 横向 |
| `1024x1536` | Portrait / 竖向 |

**`quality`** — `gpt-image-2`'s own quality knob (single model; trade-off is
speed/cost vs. detail). / `gpt-image-2` 自身的质量旋钮(单模型;权衡点在速度/成本 vs 细节):

| Value / 值 | Use case / 适用场景 |
|---|---|
| `low` | Drafts / quick thumbnails 草稿 / 快速缩略图 |
| `medium` | Balanced default 平衡默认值 |
| `high` | Final hero art, more detail/slower 成稿 / 主视觉,细节更多但更慢 |

## 🛠️ Development / 开发

```bash
pip install -e ".[dev]"
ruff check .            # lint / 代码检查
mypy src/               # type-check (if used) 类型检查(如使用)
pytest                  # run tests 运行测试
python -m build         # build sdist + wheel 构建分发包
```

Layout / 目录结构:

```
src/gpt_image_mcp/
├── img_core.py    # shared generation logic (no MCP dependency) 共享生图核心逻辑(无 MCP 依赖)
├── mcp_server.py  # FastMCP server: generate_image / list_images
└── __main__.py    # CLI + MCP entrypoints 命令行 + MCP 入口
```

## 🔐 Security / 安全

- **Your API key is never embedded in this package.** It is read from
  `OPENAI_API_KEY` at call time. / **你的 API key 绝不内嵌到本包里**,调用时才从 `OPENAI_API_KEY` 读取。
- Nothing is logged or transmitted beyond the single image-generation request.
  / 除单次生图请求外,不记录、不传输任何内容。
- The `.env` and `out/` directories are git-ignored by default. / `.env` 和 `out/` 目录默认被 git 忽略。

## 📝 Notes & caveats / 注意事项

- Each request typically takes ~10–60 s depending on endpoint and quality tier.
  / 每次请求通常约 10–60 秒,取决于端点和质量档位。
- This project is **not affiliated with OpenAI**; it's an independent MCP wrapper.
  / 本项目 **与 OpenAI 无关联**,是独立的 MCP 封装。
- `gpt-image-2` returns images as base64 by default, which this tool decodes and writes
  to disk locally. A `url` fallback is also handled. / `gpt-image-2` 默认以 base64 返回图片,
  本工具解码后写本地磁盘;同时处理 `url` 回退。

## 📄 License / 许可证

[MIT](LICENSE) © Garfield-Wuu.

## ⭐ Support / 支持

If this saved you a rabbit hole, a star is appreciated. Issues and PRs welcome.
如果这个项目帮你少踩了一个坑,麻烦点个 star。欢迎提交 Issue 和 PR。
