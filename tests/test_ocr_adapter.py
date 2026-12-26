import asyncio
import sys
import types
from pathlib import Path

from nexora import media_tools
from nexora import soroush_adapter
from nexora.soroush_adapter import run_soroush


def test_ocr_command_downloads_replied_image_and_returns_text(monkeypatch, tmp_path):
    captured = {}
    class FakeClient:
        def __init__(self, _session):
            self.handlers = captured.setdefault("handlers", {})
        def on_message(self, filter_value):
            def decorator(fn):
                self.handlers[filter_value] = fn
                return fn
            return decorator
        def start(self):
            pass
        def run_until_disconnected(self):
            pass

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    monkeypatch.setattr(soroush_adapter, "MEDIA_DIR", tmp_path)
    calls = []
    def fake_ocr(path, language):
        calls.append((Path(path).read_bytes(), language))
        return "متن استخراج‌شده"
    monkeypatch.setattr(media_tools, "image_to_text", fake_ocr)

    run_soroush("test-session", ".", lambda _raw: None)
    replies = []
    class Reply:
        async def download(self, file=None):
            Path(file).write_bytes(b"image-bytes")
            return file
    class Message:
        chat_id = 1234
        id = 90
        raw_text = ".ocr fas"
        async def get_reply_message(self):
            return Reply()
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert calls == [(b"image-bytes", "fas")]
    assert "متن استخراج‌شده" in replies[-1]
    assert not (tmp_path / "ocr_1234_90.img").exists()
