"""Core image-generation module for gpt-image-2: the single shared entrypoint
used by both the CLI and the MCP server.

Usage (module imported or run directly):
    python img_core.py "prompt" [--out path] [--size 1024x1024] [--quality medium]
"""
import argparse
import base64
import os
import pathlib
import sys
import time

from openai import OpenAI

API_KEY = os.environ.get("OPENAI_API_KEY")
# 默认指向 OpenAI 官方端点。通过 OPENAI_BASE_URL 可切换到任意 OpenAI 兼容网关
# （reseller / proxy / self-hosted），例如设成中转商地址即可走第三方渠道。
BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("GPT_IMAGE_MODEL", "gpt-image-2")

# 常用尺寸，供命令行让用户选，避免打错字
SIZES = ["1024x1024", "1536x1024", "1024x1536"]
QUALITIES = ["low", "medium", "high"]


def generate_image(prompt, out_path, size="1024x1024", quality="medium"):
    """调用 gpt-image-2 生图并写入本地文件。返回 (输出路径, 耗时秒)。"""
    if not API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is not set. Provide it via the MCP env injection "
            "(OPENAI_API_KEY) or `export OPENAI_API_KEY=...` before running."
        )
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    t0 = time.time()
    resp = client.images.generate(
        model=MODEL,
        prompt=prompt,
        size=size,
        quality=quality,
        n=1,
    )
    elapsed = round(time.time() - t0, 1)
    data = resp.data[0]

    if getattr(data, "b64_json", None):
        payload = base64.b64decode(data.b64_json)
    elif getattr(data, "url", None):
        import urllib.request

        payload = urllib.request.urlopen(data.url).read()
    else:
        raise RuntimeError("response contained neither b64_json nor url")

    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(payload)
    return str(out), elapsed


def pick(prompt_text, items, default=0):
    print(f"  0) Default: {items[default]}")
    for i, it in enumerate(items):
        print(f"  {i+1}) {it}")
    while True:
        raw = input(f"  Select (Enter = default) [{items[default]}]: ").strip()
        if not raw:
            return items[default]
        try:
            n = int(raw)
            if 0 <= n <= len(items):
                return items[n] if n > 0 else items[default]
        except ValueError:
            pass
        print("  Invalid input, try again")


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    parser = argparse.ArgumentParser(description="Generate images with OpenAI gpt-image-2")
    parser.add_argument("prompt", nargs="+", help="describe the image to generate")
    parser.add_argument("--out", default=None, help="output file path (default: out/<seq>_<ts>.png)")
    parser.add_argument("--size", choices=SIZES, default=None, help="canvas size (default: 1024x1024)")
    parser.add_argument("--quality", choices=QUALITIES, default=None, help="quality tier (default: medium)")
    parser.add_argument("--no-interactive", action="store_true", help="skip interactive size/quality prompts")
    args = parser.parse_args(argv)

    prompt = " ".join(args.prompt)
    size = args.size
    quality = args.quality

    if (not args.no_interactive) and sys.stdin.isatty():
        if size is None:
            print("Select size:")
            size = pick("size", SIZES)
        if quality is None:
            print("Select quality:")
            quality = pick("quality", QUALITIES)
    size = size or "1024x1024"
    quality = quality or "medium"

    # 输出目录：默认 <cwd>/out，每次调用一个自增子目录
    base_dir = os.environ.get("GPT_IMAGE_OUT", "out")
    run_dir = pathlib.Path(base_dir)
    n = len(list(run_dir.glob("*.png"))) if run_dir.exists() else 0
    out_path = args.out or str(run_dir / f"{n+1:02d}_{int(time.time())}.png")

    print(f"Generating (model={MODEL}, size={size}, quality={quality})... up to ~2 min")
    path, elapsed = generate_image(prompt, out_path, size, quality)
    print(f"Done in {elapsed}s")
    print(f"Saved: {pathlib.Path(path).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
