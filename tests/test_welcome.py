import pytest

from nexora.welcome import GroupWelcomeManager


def test_group_welcome_configuration_isolated_per_group():
    welcome = GroupWelcomeManager()
    welcome.set(10, "به گروه خوش آمدی!")
    assert welcome.get(10) == "به گروه خوش آمدی!"
    assert welcome.get(11) is None
    assert welcome.disable(10)
    assert not welcome.disable(10)
    with pytest.raises(ValueError):
        welcome.set(10, "")


def test_group_goodbye_configuration():
    welcome = GroupWelcomeManager()
    welcome.set_goodbye(5, "خدانگهدار!")
    assert welcome.get_goodbye(5) == "خدانگهدار!"
    assert welcome.get_goodbye(6) is None
    assert welcome.disable_goodbye(5)


def test_group_welcome_and_goodbye_persist_after_restart(tmp_path):
    path = tmp_path / "settings.sqlite3"
    first = GroupWelcomeManager(path)
    first.set(10, "خوش آمدی")
    first.set_goodbye(10, "خداحافظ")
    reopened = GroupWelcomeManager(path)
    assert reopened.get(10) == "خوش آمدی"
    assert reopened.get_goodbye(10) == "خداحافظ"
    assert reopened.disable(10)
    reopened_again = GroupWelcomeManager(path)
    assert reopened_again.get(10) is None
    assert reopened_again.get_goodbye(10) == "خداحافظ"
