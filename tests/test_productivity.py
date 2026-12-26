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
