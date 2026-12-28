import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush, _normalize_command, _panel
from nexora.core import build_registry


def test_adapter_registers_owner_only_handler_and_dispatches(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, session):
            captured["session"] = session
            captured["handlers"] = {}
        def on_message(self, filter_value):
            def decorator(fn):
                captured["handlers"][filter_value] = fn
                return fn
            return decorator
        def start(self):
            captured["started"] = True
        def run_until_disconnected(self):
            captured["ran"] = True
    fake_filters = types.SimpleNamespace(me=object(), group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = fake_filters
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda line: "OK" if line == ".ping" else None)
    assert captured["session"] == "test-session"
    assert fake_filters.me in captured["handlers"]
    assert fake_filters.group in captured["handlers"]
    assert captured["started"] is True
    assert captured["ran"] is True



def test_group_party_handler_replies_to_group_participants(monkeypatch):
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

    group_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=object(), group=group_filter, private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _line: None)
    replies = []

    class Message:
        chat_id = 123
        sender_id = 456
        raw_text = ".party start math"
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][group_filter](None, Message()))
    assert replies and "بازی math شروع شد" in replies[0]



def test_group_poll_handler_is_available_to_members(monkeypatch):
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

    group_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=object(), group=group_filter, private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    replies = []

    class Message:
        chat_id = 555
        sender_id = 99
        async def reply(self, text):
            replies.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".poll create کدام؟|اول|دوم"
        await captured["handlers"][group_filter](None, msg)
        assert any("نظرسنجی جدید" in text for text in replies)
        msg.sender_id = 100
        msg.raw_text = ".poll vote 2"
        await captured["handlers"][group_filter](None, msg)
        assert any("رأی ثبت شد" in text for text in replies)
    asyncio.run(scenario())



def test_native_message_actions_are_wired(monkeypatch):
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
    run_soroush("test-session", ".", lambda _raw: None)
    events = []

    class Message:
        raw_text = ".react ❤️"
        async def react(self, emoji):
            events.append(("react", emoji))
        async def mark_read(self):
            events.append(("read", True))
        async def pin(self):
            events.append(("pin", True))
        async def delete(self):
            events.append(("delete", True))
        async def edit(self, text):
            events.append(("edit", text))
        async def reply(self, text):
            events.append(("reply", text))

    async def scenario():
        msg = Message()
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".markread"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".pin"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".delete"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert ("react", "❤️") in events
    assert ("read", True) in events
    assert ("pin", True) in events
    assert ("delete", True) in events



def test_private_auto_reply_is_owner_controlled(monkeypatch):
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

    me_filter, private_filter = object(), object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=private_filter, new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class OwnerMessage:
        raw_text = ".afk الان در دسترس نیستم"
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    class Incoming:
        out = False
        sender_id = 777
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        await captured["handlers"][me_filter](None, OwnerMessage())
        await captured["handlers"][private_filter](None, Incoming())
        await captured["handlers"][private_filter](None, Incoming())
        assert responses.count("الان در دسترس نیستم") == 1
        back = OwnerMessage()
        back.raw_text = ".back"
        await captured["handlers"][me_filter](None, back)
        await captured["handlers"][private_filter](None, Incoming())
        assert responses.count("الان در دسترس نیستم") == 1
    asyncio.run(scenario())


def test_panel_uses_native_reply_keyboard_when_available(monkeypatch):
    captured = {}
    class FakeButton:
        @staticmethod
        def text(value):
            return ("button", value)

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
    fake_module.filters = types.SimpleNamespace(
        me=me_filter, group=object(), private=object(),
        new_chat_members=object(), left_chat_member=object()
    )
    fake_module.Button = FakeButton
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    events = []

    class Message:
        raw_text = ".panel"
        async def edit(self, text, **kwargs):
            events.append((text, kwargs))

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert events
    assert len(events[0][1]["buttons"]) == 6
    assert events[0][1]["buttons"][0] == [
        ("button", ".پنل حساب"), ("button", ".پنل رسانه")
    ]
    assert events[0][1]["buttons"][-1] == [
        ("button", ".پنل"), ("button", ".پینگ")
    ]


def test_ai_command_is_owner_message_only_and_uses_provider(monkeypatch):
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
    fake_module.filters = types.SimpleNamespace(
        me=me_filter, group=object(), private=object(),
        new_chat_members=object(), left_chat_member=object()
    )
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    import nexora.ai_tools
    monkeypatch.setattr(nexora.ai_tools, "generate_response", lambda prompt, instructions: f"AI:{prompt}")
    run_soroush("test-session", ".", lambda _raw: None)
    replies = []

    class Message:
        raw_text = ".ai سلام"
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert replies == ["AI:سلام"]


def test_group_ttt_commands_are_routed_to_group_members(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, _session):
            self.handlers = captured.setdefault("handlers", {})
        def on_message(self, filter_value):
            def decorator(fn):
                self.handlers[filter_value] = fn
                return fn
            return decorator
        def start(self): pass
        def run_until_disconnected(self): pass

    group_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(
        me=object(), group=group_filter, private=object(),
        new_chat_members=object(), left_chat_member=object()
    )
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    replies = []

    class Message:
        chat_id = 88
        sender_id = 1
        async def reply(self, text): replies.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".tttgroup start"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 2
        msg.raw_text = ".tttgroup join"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 1
        msg.raw_text = ".tttgroup move 1"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 2
        msg.raw_text = ".tttgroup move 4"
        await captured["handlers"][group_filter](None, msg)
        assert any("بازیکنان" in item for item in replies)
        assert any("نوبت: 1" in item for item in replies)
        msg.sender_id = 1
        msg.raw_text = ".duel start rps"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 2
        msg.raw_text = ".duel join"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 1
        msg.raw_text = ".duel play rock"
        await captured["handlers"][group_filter](None, msg)
        msg.sender_id = 2
        msg.raw_text = ".duel play scissors"
        await captured["handlers"][group_filter](None, msg)
        assert any("برنده: 1" in item for item in replies)

    asyncio.run(scenario())


def test_self_command_is_edited_then_deleted_after_delay():
    from nexora.soroush_adapter import _edit_and_expire
    events = []
    class Message:
        async def edit(self, text):
            events.append(("edit", text))
        async def delete(self):
            events.append(("delete", True))
    async def scenario():
        message = Message()
        await _edit_and_expire(message, "نتیجه", delay=0)
        await asyncio.sleep(0)
        await asyncio.sleep(0)
    asyncio.run(scenario())
    assert ("edit", "نتیجه") in events
    assert ("delete", True) in events


def test_owner_group_duel_command_is_edited_in_place(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, _session): self.handlers = captured.setdefault("handlers", {})
        def on_message(self, filter_value):
            def decorator(fn):
                self.handlers[filter_value] = fn
                return fn
            return decorator
        def start(self): pass
        def run_until_disconnected(self): pass
    me_filter, group_filter = object(), object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=group_filter, private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    events = []
    class Message:
        out = True
        is_group = True
        chat_id = 123
        sender_id = 10
        raw_text = ".duel start rps"
        async def edit(self, text): events.append(("edit", text))
        async def delete(self): events.append(("delete", True))
    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert events and events[0][0] == "edit"
    assert "سنگ‌کاغذقیچی" in events[0][1]



def test_persian_command_aliases_normalize_to_real_commands():
    assert _normalize_command("پنل") == ".panel"
    assert _normalize_command("راهنما") == ".help"
    assert _normalize_command("بازیگروهی") == ".party"
    assert _normalize_command("دوز") == ".tttgroup"
    assert _normalize_command("رقابت") == ".duel"
    assert _normalize_command("translate") == ".translate"



def test_persian_aliases_dispatch_to_implemented_core_tools():
    registry = build_registry()
    cases = [
        ("محاسبه", "3*7", "21"),
        ("فراوانی", "سیب سیب گلابی", "سیب: 2"),
        ("قرینه", "level", "بله"),
        ("بازکردنشانزده", "6869", "hi"),
        ("حذفخطخالی", "اول\n\nدوم", "اول\nدوم"),
        ("وارونواژه", "یک دو سه", "سه دو یک"),
        ("جمله", "sALAM dONYA", "Salam donya"),
        ("تکرارمتن", "2|سلام", "سلام\nسلام"),
        ("بیس۳۲", "A", "IE======"),
        ("پاکسازیخط", "  اول  \n دوم ", "اول\nدوم"),
        ("اعتبارجیسون", '{"ok":true}', "JSON معتبر"),
        ("پاراگراف", "اول\n\nدوم", "2"),
        ("هشتگها", "سلام #خبر #سروش", "#خبر"),
        ("منشنها", "@alpha @beta", "@alpha"),
        ("واژهیکتا", "one one two", "2"),
        ("جملهها", "اول! دوم؟", "2"),
        ("زمانمطالعه", "one two three", "3 واژه"),
    ]
    for alias, args, expected in cases:
        command = _normalize_command(alias) + (" " + args if args else "")
        result = registry.dispatch(command, {"registry": registry})
        assert expected in result, (alias, result)



def test_panel_has_compact_sections_and_short_navigation():
    home = _panel()
    assert "NEXORA ULTRA" in home
    for section in ("حساب", "رسانه", "هوش", "ابزار", "بازی", "شخصی", "زمان"):
        assert f".پنل {section}" in home
        page = _panel(section)
        assert "NEXORA ULTRA" in page
        assert ".پنل بازگشت به خانه" in page


def test_panel_unknown_section_returns_helpful_fallback():
    assert "بخش پیدا نشد" in _panel("ناموجود")


def test_adapter_supports_real_spluspy_2211_client_export(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, session):
            captured["session"] = session
        def on_message(self, _filter):
            return lambda fn: fn
        def start(self):
            captured["started"] = True
        def run_until_disconnected(self):
            captured["running"] = True

    fake_module = types.ModuleType("spluspy")
    fake_module.Client = FakeClient
    fake_module.filters = types.SimpleNamespace(
        me=object(), group=object(), private=object(),
        new_chat_members=object(), left_chat_member=object()
    )
    fake_module.Button = None
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)

    run_soroush("real-api-session", ".", lambda _line: None)

    assert captured["session"] == "real-api-session"
    assert captured["started"] is True
    assert captured["running"] is True
