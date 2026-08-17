"""本地开发启动器（非 pip 入口）—— 便于在克隆仓库内直接跑 MCP/CLI。

正式入口（pip/uv 安装后）用 `gpt-image-mcp`，见 src/gpt_image_mcp/__main__.py。
也可在仓库根直接：
  python -m gpt_image_mcp --mcp
  python -m gpt_image_mcp "一只橘猫"
"""

import pathlib
import sys

src = pathlib.Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(src))

from gpt_image_mcp import __main__

if __name__ == "__main__":
    raise SystemExit(__main__.main())
