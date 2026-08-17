# gpt-image-mcp

> **让 Claude Code 拥有生图超能力。** 在对话里直接说"帮我画一张图",Claude Code 就用
> OpenAI **`gpt-image-2`** 当场生成——不用切换应用,也不用复制提示词。

[![English README](https://img.shields.io/badge/English-README-blue)](README.md)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#环境要求)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/model_ctx_protocol-1.8-6a4caf)](https://modelcontextprotocol.io)

## 🎯 这是什么?

**给 Claude Code 用户:** 这个项目以 MCP server 的形式,把 `gpt-image-2` 生图能力直接接进
Claude Code。装一次、注册一次,Claude Code 就多出一个原生 `generate_image` 能力——你用
自然语言(任何语言)描述想要的图,Claude Code 负责优化提示词、调用 `gpt-image-2`、
把本地 PNG 交给你。如果你的 Claude 曾经只会"解释"而不会"画出来",这就是缺的那块拼图。

它同时也可作为独立 CLI 使用,并兼容任意其他 MCP 宿主——同一套核心,处处可用。

**无需 ChatGPT Plus 订阅** —— 只需一个支持 `gpt-image-2` 的 API key。

工作流:

```
你: "画一只戴宇航头盔的橘猫,星际背景,电影感布光"
  ↓  Claude Code 把口语优化成专业英文提示词(自动完成)
  ↓  gpt-image-mcp 调 OpenAI gpt-image-2
  ↓  PNG 落盘 → 返回本地绝对路径
你: 收图 ✓
```

---

## ✨ 特性

- **Claude Code 原生集成。** 注册一次,Claude Code 就拥有真正的 `generate_image` 工具——
  用自然语言描述任何场景,在对话内就能拿到本地 PNG。
- **双入口,单核心。** 同一套生图逻辑支撑 MCP server 与纯 CLI。
  - `gpt-image-mcp --mcp` → stdio MCP server,提供 `generate_image` / `list_images` 两个工具
  - `gpt-image-mcp "一只穿宇航服的猫"` → 一次成型 CLI 生图
- **任意 OpenAI 兼容后端。** 把 `OPENAI_BASE_URL` 指到哪都行(中转商、代理、自建网关)。
- **质量档位**对应 `gpt-image-2` 自身的 `low` / `medium` / `high` 旋钮,不引入额外模型,
  无额外成本意外。
- **密钥从不进代码。** 全部走环境变量,密钥不落仓库。
- **异步安全。** 图片以 base64 解码后流式写本地 PNG,API 不会擅自往你磁盘写东西。

## 🧰 环境要求

- Python **3.10+**
- OpenAI API key,或提供 `gpt-image-2`(或通过 `GPT_IMAGE_MODEL` 指定的兼容模型)的
  OpenAI 兼容端点(中转商 / 网关 / 自托管)。
- 可用 `pip` 或 `uv` 安装。

## 📦 安装

### 从 PyPI

```bash
pip install gpt-image-mcp           # pip
# 或
uv tool install gpt-image-mcp       # uv
```

### 从源码

```bash
git clone https://github.com/Garfield-Wuu/gpt-image-mcp
cd gpt-image-mcp
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -e .
```

## ⚙️ 配置

全部通过环境变量配置:

| 变量                  | 必填 | 默认                        | 说明                                              |
|-----------------------|------|-----------------------------|---------------------------------------------------|
| `OPENAI_API_KEY`      | ✅    | —                           | 你的 API key(官方或中转商)。绝不硬编码。          |
| `OPENAI_BASE_URL`     | ❌    | `https://api.openai.com/v1` | 任意 OpenAI 兼容端点根 URL(含 `/v1`)。            |
| `GPT_IMAGE_MODEL`     | ❌    | `gpt-image-2`               | 端点提供的模型名。                                |
| `GPT_IMAGE_OUT`       | ❌    | `<cwd>/out`                 | 生成 PNG 的保存目录。                             |

> **提示:** 默认 base URL 是官方 OpenAI 端点。要用中转商或代理,只需把 `OPENAI_BASE_URL`
> 设为它的 `/v1` 根目录——其他地方都不用改。

## 🚀 使用

### 作为 MCP server(Claude Code)

注册 server(把 `~/.venv` 换成你的实际环境路径):

```bash
claude mcp add gpt-image -s user \
  --env OPENAI_API_KEY="$OPENAI_API_KEY" \
  --env OPENAI_BASE_URL="$OPENAI_BASE_URL" \
  --env GPT_IMAGE_OUT="$PWD/out" \
  -- gpt-image-mcp --mcp
```

重启 Claude Code,两个工具即可用:

- **`generate_image`** — 生成图片并保存到本地。
  ```
  ┌─────────────────────────────────────────────────────────────┐
  │ "画一只戴宇航头盔的橘猫,星际背景,电影感布光"               │
  │    → gpt-image-mcp → 本地 PNG → 返回绝对路径               │
  └─────────────────────────────────────────────────────────────┘
  ```
  参数: `prompt`(必填)、`size`、`quality`、`out_name`。
- **`list_images`** — 列出之前生成的 PNG(新→旧)。

**在 Claude Code 里怎么说:**

> "画一张:一只戴宇航头盔的橘猫,星际背景,电影感布光,高清。" → 触发 `generate_image`

> "帮我生成一张 1536x1024 横向的高清海报:赛博朋克城市雨夜,霓虹倒影。" → 指定尺寸 + 质量

> "之前生成过哪些图?" → 触发 `list_images`

不需要任何特殊语法,用自己的话、任何语言描述想要的图即可,其余交给 Claude Code。

### 作为命令行

```bash
export OPENAI_API_KEY="sk-..."
gpt-image-mcp "赛博朋克雨夜的橙色虎斑猫,霓虹倒影,电影感" \
  --size 1536x1024 --quality high --out ./out/hero.png
```

不带 `--no-interactive` 且在 TTY 下运行时,CLI 会交互式让你选尺寸/质量。

## 🖼️ 参数

**`size`** — 画布方向:

| 值           | 方向 |
|--------------|------|
| `1024x1024`  | 方形 |
| `1536x1024`  | 横向 |
| `1024x1536`  | 竖向 |

**`quality`** — `gpt-image-2` 自身的质量旋钮(单模型;权衡点在速度/成本 vs 细节):

| 值       | 适用场景                          |
|----------|-----------------------------------|
| `low`    | 草稿 / 快速缩略图                 |
| `medium` | 平衡默认值                        |
| `high`   | 成稿 / 主视觉,细节更多但更慢      |

## 🛠️ 开发

```bash
pip install -e ".[dev]"
ruff check .            # 代码检查
pytest                  # 运行测试
python -m build         # 构建 sdist + wheel
```

目录结构:

```
src/gpt_image_mcp/
├── img_core.py    # 共享生图核心逻辑(无 MCP 依赖)
├── mcp_server.py  # FastMCP server: generate_image / list_images
└── __main__.py    # 命令行 + MCP 入口
```

## 🔐 安全

- **你的 API key 绝不内嵌到本包里**,调用时才从 `OPENAI_API_KEY` 读取。
- 除单次生图请求外,不记录、不传输任何内容。
- `.env` 和 `out/` 目录默认被 git 忽略。

## 📝 注意事项

- 每次请求通常约 10–60 秒,取决于端点和质量档位。
- 本项目 **与 OpenAI 无关联**,是独立的 MCP 封装。
- `gpt-image-2` 默认以 base64 返回图片,本工具解码后写本地磁盘;同时处理 `url` 回退。

## 📄 许可证

[MIT](LICENSE) © Garfield-Wuu。

## ⭐ 支持

如果这个项目帮你少踩了一个坑,麻烦点个 star。欢迎提交 Issue 和 PR。

---

## 🌐 English README

[**English README**](/README.md)
