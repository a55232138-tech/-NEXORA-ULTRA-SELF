import asyncio
import sys
import types
from pathlib import Path

from nexora import media_tools
from nexora import soroush_adapter
from nexora.soroush_adapter import run_soroush


def test_qr_command_sends_photo_and_cleans_temp_file(monkeypatch, tmp_path):
    captured = {}
    sent = []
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
        async def send_photo(self, chat_id, photo, caption=None):
            sent.append((chat_id, photo, caption, Path(photo).read_bytes()))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    monkeypatch.setattr(soroush_adapter, "MEDIA_DIR", tmp_path)

    def fake_qr(text, target):
        Path(target).write_bytes(text.encode())
        return Path(target)
    monkeypatch.setattr(media_tools, "create_qr", fake_qr)

    run_soroush("test-session", ".", lambda _raw: None)
    replies = []
    class Message:
        chat_id = 1234
        id = 89
        raw_text = ".qr https://example.com"
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert sent[0][0:2] == (1234, str(tmp_path / "qr_1234_89.png"))
    assert sent[0][3] == b"https://example.com"
    assert "ارسال شد" in replies[-1]
    assert not (tmp_path / "qr_1234_89.png").exists()
