import main


def test_productivity_commands_are_wired_to_registry(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "ROOT", tmp_path)
    registry = main.make_registry()
    context = {"registry": registry}

    assert "ذخیره شد" in registry.dispatch(".bookmark add Docs|https://example.com", context)
    assert "Docs" in registry.dispatch(".bookmark list", context)
    assert "ذخیره" in registry.dispatch(".snippet set hello|سلام دنیا", context)
    assert registry.dispatch(".snippet get hello", context) == "سلام دنیا"
    assert "ثبت شد" in registry.dispatch(".habit add مطالعه", context)
    assert "ثبت شد" in registry.dispatch(".habit done 1", context)
    assert "1 روز" in registry.dispatch(".habit streak 1", context)
