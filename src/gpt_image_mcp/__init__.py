"""gpt-image-mcp — OpenAI gpt-image-2 image generation as an MCP server and CLI.

Two entrypoints in one package:
  - MCP server (`gpt-image-mcp --mcp` / `python -m gpt_image_mcp --mcp`)
  - CLI generation (`gpt-image-mcp "<prompt>"`)

Everything is configured via environment variables: OPENAI_API_KEY, OPENAI_BASE_URL,
GPT_IMAGE_MODEL, GPT_IMAGE_OUT.
"""

from .img_core import (
    BASE_URL,
    MODEL,
    QUALITIES,
    SIZES,
    generate_image,
)

__all__ = [
    "BASE_URL",
    "MODEL",
    "QUALITIES",
    "SIZES",
    "generate_image",
]

__version__ = "0.1.0"
