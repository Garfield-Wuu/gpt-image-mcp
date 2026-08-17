"""gpt-image-2 生图 MCP server —— 让 Claude Code 对话里能直接调生图。

入口：
  gpt-image-mcp --mcp            （uv/pip 安装后）
  python -m gpt_image_mcp --mcp

工具：
  generate_image   文生图，保存为本地 PNG，返回绝对路径
  list_images      列出已生成的图片
"""
import os
import pathlib
import time

from mcp.server.fastmcp import FastMCP

from . import img_core  # 复用核心生图逻辑

mcp = FastMCP("gpt-image-mcp")

OUT_DIR = pathlib.Path(os.environ.get("GPT_IMAGE_OUT", str(pathlib.Path.cwd() / "out")))


@mcp.tool()
def generate_image(
    prompt: str,
    size: str = "1024x1024",
    quality: str = "medium",
    out_name: str = "",
) -> str:
    """Generate an image with OpenAI gpt-image-2 and save it as a local PNG.

    Returns the absolute path of the saved file (and generation metadata).

    Args:
        prompt: Describe the image in detail — subject, scene, style, composition,
            lighting, color. The more specific, the better the result.
        size: Canvas size. One of "1024x1024" (square), "1536x1024" (landscape),
            "1024x1536" (portrait). Defaults to "1024x1024".
        quality: Quality tier, one of "low"/"medium"/"high". low = fastest/cheapest,
            medium = balanced, high = finest detail but slower and more expensive.
        out_name: Output file name without extension. Leave empty to auto-number
            (e.g. 01_170000000.png).
    """
    if out_name:
        out_path = OUT_DIR / f"{out_name}.png"
    else:
        n = len(list(OUT_DIR.glob("*.png"))) if OUT_DIR.exists() else 0
        out_path = OUT_DIR / f"{n+1:02d}_{int(time.time())}.png"

    try:
        path, elapsed = img_core.generate_image(prompt, str(out_path), size, quality)
    except Exception as e:  # noqa: BLE001 - surface any API error to the model, never crash the server
        return f"Image generation failed: {type(e).__name__}: {e}"

    return (
        f"Image generated in {elapsed}s\n"
        f"Path: {path}\n"
        f"Model: {img_core.MODEL}  Size: {size}  Quality: {quality}"
    )


@mcp.tool()
def list_images() -> str:
    """List locally generated PNG files (absolute paths), newest first."""
    if not OUT_DIR.exists():
        return "No images generated yet."
    files = sorted(OUT_DIR.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        return "The output directory is empty — no images yet."
    return "\n".join(f"{i+1}. {p}" for i, p in enumerate(files))


if __name__ == "__main__":
    # FastMCP 2.x：默认 stdio；显式指定最稳
    mcp.run(transport="stdio")
