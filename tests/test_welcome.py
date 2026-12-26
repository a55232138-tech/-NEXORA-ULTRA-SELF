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
