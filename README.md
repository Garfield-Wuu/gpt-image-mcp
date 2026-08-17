# gpt-image-mcp

> **Give Claude Code the image-generation superpower.** Say "draw me a picture", and
> Claude Code generates it right in your conversation using OpenAI **`gpt-image-2`** —
> no need to switch apps or copy prompts.
>
> **让 Claude Code 拥有生图超能力。** 在对话里直接说"帮我画一张图",Claude Code 就用
> OpenAI **`gpt-image-2`** 当场生成——不用切换应用,也不用复制提示词。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/model_ctx_protocol-1.8-6a4caf)](https://modelcontextprotocol.io)

## 🎯 What is this? / 这是什么?

**For Claude Code users:** this project plugs `gpt-image-2` image generation straight
into Claude Code as an MCP server. Install once, register once, and Claude Code gains a
native `generate_image` ability — you describe the image in plain language (any
language), and Claude Code produces the prompt, calls `gpt-image-2`, and hands you a
local PNG. If you've ever wanted Claude to "just draw it" instead of explaining it, this
is the missing piece.

**给 Claude Code 用户:** 这个项目以 MCP server 的形式,把 `gpt-image-2` 生图能力直接接进
Claude Code。装一次、注册一次,Claude Code 就多出一个原生 `generate_image` 能力——你用
自然语言(任何语言)描述想要的图,Claude Code 负责优化提示词、调用 `gpt-image-2`、
把本地 PNG 交给你。如果你的 Claude 曾经只会"解释"而不会"画出来",这就是缺的那块拼图。

It also works as a standalone CLI and with any other MCP host — the same core, everywhere.
同时它也可作为独立 CLI 使用,并兼容任意其他 MCP 宿主——同一套核心,处处可用。

Workflow / 工作流:

```
You: "画一只戴宇航头盔的橘猫,星际背景,电影感布光"
  ↓  Claude Code 把口语优化成专业英文提示词(自动完成)
  ↓  gpt-image-mcp 调 OpenAI gpt-image-2
  ↓  PNG 落盘 → 返回本地绝对路径
You: 收图 ✓
```

---

## ✨ Features / 特性

- **Native Claude Code integration.** Register once, and Claude Code gains a real
  `generate_image` tool — describe any scene in plain language, get a local PNG back
  inside your chat. **No ChatGPT Plus subscription needed** — just any
  `gpt-image-2`-capable API key.
- **Claude Code 原生集成。** 注册一次,Claude Code 就拥有真正的 `generate_image` 工具——用
  自然语言描述任何场景,在对话内就能拿到本地 PNG。**无需 ChatGPT Plus 订阅**,只需一个支持
  `gpt-image-2` 的 API key。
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

**What to say in Claude Code / 在 Claude Code 里怎么说:**

> "画一张:一只戴宇航头盔的橘猫,星际背景,电影感布光,高清。" → 触发 `generate_image`
>
> "帮我生成一张 1536x1024 横向的高清海报:赛博朋克城市雨夜,霓虹倒影。" → 指定尺寸 + 质量
>
> "之前生成过哪些图?" → 触发 `list_images`

No magic syntax needed — just describe the image in your own words, in any language.
Claude Code handles the rest. / 不需要任何特殊语法,用自己的话、任何语言描述想要的图即可,
其余交给 Claude Code。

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
