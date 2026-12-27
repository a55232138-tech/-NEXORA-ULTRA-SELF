from nexora.polls import GroupPollManager


def test_group_poll_creation_voting_and_results():
    polls = GroupPollManager()
    created = polls.handle(1, 10, "create بهترین رنگ؟|آبی|سبز|قرمز")
    assert "نظرسنجی جدید" in created
    assert "آبی" in created
    assert "رأی ثبت شد" in polls.handle(1, 20, "vote 2")
    assert "سبز — 1 رأی" in polls.handle(1, 10, "results")
    assert "مجموع رأی‌ها: 1" in polls.handle(1, 10, "results")


def test_poll_vote_can_change_and_only_creator_closes():
    polls = GroupPollManager()
    polls.handle(2, 1, "create پرسش؟|بله|خیر")
    polls.handle(2, 3, "vote 1")
    polls.handle(2, 3, "vote 2")
    assert "خیر — 1 رأی" in polls.handle(2, 1, "results")
    assert "فقط سازنده" in polls.handle(2, 4, "close")
    assert "بسته شد" in polls.handle(2, 1, "close")
    assert "بسته شده" in polls.handle(2, 3, "vote 1")


def test_poll_limits_options_and_group_isolation():
    polls = GroupPollManager()
    assert "۲ تا ۸ گزینه" in polls.handle(3, 1, "create پرسش؟|فقط یک گزینه")
    polls.handle(4, 1, "create پرسش؟|الف|ب")
    assert "یک نظرسنجی فعال" in polls.handle(4, 2, "create پرسش دوم؟|ج|د")
    assert "نظرسنجی فعالی وجود ندارد" in polls.handle(5, 2, "results")


def test_group_poll_and_votes_survive_restart(tmp_path):
    path = tmp_path / "polls.sqlite3"
    first = GroupPollManager(path)
    first.handle(50, 1, "create پرسش پایدار؟|الف|ب")
    first.handle(50, 20, "vote 2")
    reopened = GroupPollManager(path)
    assert "ب — 1 رأی" in reopened.handle(50, 2, "results")
    assert "بسته شد" in reopened.handle(50, 1, "close")
    reopened_again = GroupPollManager(path)
    assert "ب — 1 رأی" in reopened_again.handle(50, 2, "results")
    assert "بسته شده" in reopened_again.handle(50, 20, "vote 1")
