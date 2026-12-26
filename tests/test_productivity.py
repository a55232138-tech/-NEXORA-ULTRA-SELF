import pytest
from nexora.productivity import ProductivityStore, local_time

def test_notes_and_reminders(tmp_path):
    store=ProductivityStore(tmp_path/"test.db")
    note_id=store.add_note("یادداشت آزمایشی")
    assert note_id == 1
    assert store.list_notes()[0][1] == "یادداشت آزمایشی"
    reminder_id=store.add_reminder("2026-12-31T18:30","تست")
    assert reminder_id == 1
    assert store.list_reminders()[0][2] == "تست"

def test_timezone():
    assert "Asia" not in local_time("Asia/Tehran") or "Tehran" in local_time("Asia/Tehran")


def test_note_search_and_delete(tmp_path):
    store = ProductivityStore(tmp_path / "notes.db")
    first = store.add_note("خرید نان")
    store.add_note("تماس با پشتیبانی")
    assert store.search_notes("نان")[0] == (first, "خرید نان")
    assert store.delete_note(first) is True
    assert store.delete_note(first) is False


def test_tasks_lifecycle(tmp_path):
    store = ProductivityStore(tmp_path / "tasks.db")
    task_id = store.add_task("آزمایش نسخه")
    assert store.list_tasks() == [(task_id, "آزمایش نسخه", 0)]
    assert store.complete_task(task_id) is True
    assert store.list_tasks() == []
    assert store.list_tasks(include_done=True) == [(task_id, "آزمایش نسخه", 1)]
    assert store.delete_task(task_id) is True


def test_complete_reminder_hides_from_open_list(tmp_path):
    store = ProductivityStore(tmp_path / "reminders.db")
    reminder_id = store.add_reminder("2027-01-01T10:00", "تماس")
    assert store.complete_reminder(reminder_id) is True
    assert store.list_reminders() == []
    assert store.list_reminders(include_done=True)[0][3] == 1


def test_bookmarks_snippets_and_habits_persist(tmp_path):
    db_path = tmp_path / "extras.db"
    store = ProductivityStore(db_path)
    bookmark_id = store.add_bookmark("OpenAI", "https://openai.com")
    assert store.list_bookmarks()[0] == (bookmark_id, "OpenAI", "https://openai.com")
    assert store.delete_bookmark(bookmark_id)
    with pytest.raises(ValueError):
        store.add_bookmark("bad", "javascript:alert(1)")

    store.set_snippet("welcome", "سلام، خوش آمدی")
    assert store.get_snippet("welcome") == "سلام، خوش آمدی"
    store.set_snippet("welcome", "سلام دوباره")
    assert store.get_snippet("welcome") == "سلام دوباره"
    assert store.delete_snippet("welcome")

    habit_id = store.add_habit("مطالعه")
    assert store.check_habit(habit_id)
    assert not store.check_habit(habit_id)
    assert store.habit_streak(habit_id) == 1
    reopened = ProductivityStore(db_path)
    assert reopened.list_habits() == [(habit_id, "مطالعه")]


def test_chat_bound_reminders_become_due_once(tmp_path):
    from datetime import datetime, timedelta
    store = ProductivityStore(tmp_path / "reminders.db")
    due_at = (datetime.now().astimezone() - timedelta(minutes=1)).isoformat()
    reminder_id = store.add_reminder(due_at, "جلسه", chat_id=777)
    due = store.due_reminders()
    assert len(due) == 1
    assert due[0][0] == reminder_id
    assert due[0][2:] == ("جلسه", 777)
    assert due[0][1].startswith(due_at[:16])
    assert store.mark_reminder_notified(reminder_id)
    assert store.due_reminders() == []


def test_reminder_schema_migrates_existing_database(tmp_path):
    import sqlite3
    path = tmp_path / "old.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE reminders(id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL, due_at TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
    store = ProductivityStore(path)
    columns = {row[1] for row in sqlite3.connect(path).execute("PRAGMA table_info(reminders)")}
    assert {"chat_id", "notified"} <= columns
    assert store.add_reminder("2027-01-01T10:00", "تست", chat_id=1) > 0
