"""gpt-image-mcp command-line entry point.

Usage:
  gpt-image-mcp "<prompt>" [--size 1024x1024] [--quality medium] [--out path]  # generate via CLI
  gpt-image-mcp --mcp                                                          # run as MCP server (stdio)

Environment variables (override defaults): OPENAI_API_KEY (required), OPENAI_BASE_URL,
GPT_IMAGE_MODEL, GPT_IMAGE_OUT.
"""
import argparse
import sys


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gpt-image-mcp", description="OpenAI gpt-image-2 image generation (MCP server + CLI)")
    p.add_argument("prompt", nargs="?", help="image description (required in CLI mode)")
    p.add_argument("--mcp", action="store_true", help="run as MCP server (stdio transport)")
    p.add_argument("--size", default=None, choices=["1024x1024", "1536x1024", "1024x1536"], help="canvas size (default: 1024x1024)")
    p.add_argument("--quality", default=None, choices=["low", "medium", "high"], help="quality tier (default: medium)")
    p.add_argument("--out", default=None, help="output file path (default: out/<seq>_<ts>.png)")
    p.add_argument("--no-interactive", action="store_true", help="skip interactive size/quality prompts in CLI mode")
    return p


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    # --mcp 模式优先（MCP 由 claude mcp add 调用时传 --mcp）
    if argv and (argv[0] in ("--mcp", "-mcp")):
        from .mcp_server import mcp
        mcp.run(transport="stdio")
        return 0

    parser = _build_parser()
    args = parser.parse_args(argv)

    if not args.prompt:
        parser.print_help()
        return 1

    from .img_core import main as cli_main
    # 复用 img_core 的 CLI，把 parser 参数映射过去
    cli_args = [args.prompt, f"--size={args.size or '1024x1024'}", f"--quality={args.quality or 'medium'}"]
    if args.out:
        cli_args.append(f"--out={args.out}")
    if args.no_interactive:
        cli_args.append("--no-interactive")
    return cli_main(cli_args)


if __name__ == "__main__":
    raise SystemExit(main())
