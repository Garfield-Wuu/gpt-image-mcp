"""Unit tests for gpt_image_mcp. All API calls are mocked — no network, no cost."""

import base64
import pathlib

import pytest

from gpt_image_mcp import img_core, mcp_server


class FakeImage:
    """Mimics a single OpenAI images response entry."""

    def __init__(self, b64=None, url=None):
        self.b64_json = b64
        self.url = url


class FakeImages:
    """Replaces client.images; records kwargs passed to generate()."""

    def __init__(self, image):
        self._image = image
        self.calls = []

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        return type("Resp", (object,), {"data": [self._image]})()


def make_fake_client_class(b64=None, url=None):
    images = FakeImages(FakeImage(b64=b64, url=url))

    class _FakeOpenAI:
        def __init__(self, **kwargs):
            self.images = images

    return _FakeOpenAI, images


# ---------- constants ----------


def test_default_base_url_and_model():
    assert img_core.BASE_URL == "https://api.openai.com/v1"
    assert img_core.MODEL == "gpt-image-2"
    assert img_core.SIZES == ["1024x1024", "1536x1024", "1024x1536"]
    assert img_core.QUALITIES == ["low", "medium", "high"]


# ---------- generate_image ----------


def test_generate_image_writes_png_from_b64(monkeypatch, tmp_path):
    png_bytes = b"\x89PNG-fake-payload-123"
    FakeOpenAI, images = make_fake_client_class(b64=base64.b64encode(png_bytes).decode())
    monkeypatch.setattr(img_core, "API_KEY", "sk-test")
    monkeypatch.setattr(img_core, "OpenAI", FakeOpenAI)

    out = tmp_path / "img.png"
    path, elapsed = img_core.generate_image("a cat", str(out), size="1024x1024", quality="high")

    assert pathlib.Path(path).read_bytes() == png_bytes
    assert elapsed >= 0
    kwargs = images.calls[0]
    assert kwargs["model"] == "gpt-image-2"
    assert kwargs["size"] == "1024x1024"
    assert kwargs["quality"] == "high"
    assert kwargs["n"] == 1


def test_generate_image_creates_parent_dir(monkeypatch, tmp_path):
    png_bytes = b"png"
    FakeOpenAI, _ = make_fake_client_class(b64=base64.b64encode(png_bytes).decode())
    monkeypatch.setattr(img_core, "API_KEY", "sk-test")
    monkeypatch.setattr(img_core, "OpenAI", FakeOpenAI)

    out = tmp_path / "nested" / "deep" / "a.png"
    path, _ = img_core.generate_image("x", str(out))
    assert pathlib.Path(path).exists()


def test_generate_image_url_fallback(monkeypatch, tmp_path):
    import urllib.request

    png_bytes = b"\x89PNG-from-url"
    FakeOpenAI, _ = make_fake_client_class(url="https://example.com/x.png")
    monkeypatch.setattr(img_core, "API_KEY", "sk-test")
    monkeypatch.setattr(img_core, "OpenAI", FakeOpenAI)
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda url: type("R", (object,), {"read": lambda self: png_bytes})()
    )

    path, _ = img_core.generate_image("x", str(tmp_path / "u.png"))
    assert pathlib.Path(path).read_bytes() == png_bytes


def test_generate_image_raises_without_api_key(monkeypatch):
    monkeypatch.setattr(img_core, "API_KEY", None)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        img_core.generate_image("x", "/tmp/x.png")


# ---------- CLI entrypoint (img_core.main) ----------


def test_cli_missing_key_raises_value_error(monkeypatch, capsys):
    monkeypatch.setattr(img_core, "API_KEY", None)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        img_core.main(["a cat", "--no-interactive"])
    captured = capsys.readouterr()
    assert "Generating" in captured.out  # 先打印再报错


# ---------- MCP server ----------


def test_tools_registered():
    names = set(mcp_server.mcp._tool_manager._tools.keys())
    assert {"generate_image", "list_images"} <= names


def test_list_images_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_server, "OUT_DIR", tmp_path)
    # tmp_path 目录存在但为空 → 走到 "directory is empty" 分支
    assert "empty" in mcp_server.list_images()


def test_list_images_no_dir(tmp_path, monkeypatch):
    missing = tmp_path / "nope"
    monkeypatch.setattr(mcp_server, "OUT_DIR", missing)
    assert "No images generated yet" in mcp_server.list_images()


def test_list_images_lists_files_newest_first(tmp_path, monkeypatch):
    a = tmp_path / "01_100.png"
    b = tmp_path / "02_200.png"
    a.write_bytes(b"1")
    b.write_bytes(b"2")
    monkeypatch.setattr(mcp_server, "OUT_DIR", tmp_path)
    out = mcp_server.list_images()
    assert "02_200.png" in out
    assert "01_100.png" in out
    assert out.index("02_200.png") < out.index("01_100.png")


def test_generate_image_surfaces_error_to_model(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(mcp_server, "OUT_DIR", tmp_path)
    monkeypatch.setattr(img_core, "API_KEY", None)  # 强制走异常分支
    result = mcp_server.generate_image("a scene")
    assert "Image generation failed" in result
    assert "OPENAI_API_KEY" in result


def test_generate_image_respects_out_name(tmp_path, monkeypatch):
    FakeOpenAI, _ = make_fake_client_class(b64=base64.b64encode(b"png").decode())
    monkeypatch.setattr(img_core, "API_KEY", "sk-test")
    monkeypatch.setattr(img_core, "OpenAI", FakeOpenAI)
    monkeypatch.setattr(mcp_server, "OUT_DIR", tmp_path)

    result = mcp_server.generate_image("a cat", out_name="cover")
    assert (tmp_path / "cover.png").exists()
    assert "cover.png" in result
