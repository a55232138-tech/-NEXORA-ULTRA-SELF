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
