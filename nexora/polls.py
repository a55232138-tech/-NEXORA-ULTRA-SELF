"""Opt-in group polls with SQLite persistence and one active vote per participant."""
from __future__ import annotations

import sqlite3


class GroupPollManager:
    MAX_OPTIONS = 8

    def __init__(self, db_path=None):
        self.db_path = str(db_path) if db_path is not None else None
        self.polls = {}
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS group_polls(
                        group_id INTEGER PRIMARY KEY,
                        creator INTEGER NOT NULL,
                        question TEXT NOT NULL,
                        active INTEGER NOT NULL
                    )
                """)
                db.execute("""
                    CREATE TABLE IF NOT EXISTS group_poll_options(
                        group_id INTEGER NOT NULL,
                        option_index INTEGER NOT NULL,
                        label TEXT NOT NULL,
                        PRIMARY KEY(group_id,option_index)
                    )
                """)
                db.execute("""
                    CREATE TABLE IF NOT EXISTS group_poll_votes(
                        group_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        option_index INTEGER NOT NULL,
                        PRIMARY KEY(group_id,user_id)
                    )
                """)
                for group_id, creator, question, active in db.execute(
                    "SELECT group_id,creator,question,active FROM group_polls"
                ):
                    options = [row[0] for row in db.execute(
                        "SELECT label FROM group_poll_options WHERE group_id=? ORDER BY option_index",
                        (group_id,),
                    )]
                    votes = {int(uid): int(choice) for uid, choice in db.execute(
                        "SELECT user_id,option_index FROM group_poll_votes WHERE group_id=?",
                        (group_id,),
                    )}
                    self.polls[int(group_id)] = {
                        "creator": int(creator), "question": question,
                        "options": options, "votes": votes, "active": bool(active),
                    }

    def _save(self, group_id):
        if not self.db_path:
            return
        poll = self.polls[int(group_id)]
        with sqlite3.connect(self.db_path) as db:
            db.execute("""
                INSERT INTO group_polls(group_id,creator,question,active) VALUES(?,?,?,?)
                ON CONFLICT(group_id) DO UPDATE SET
                    creator=excluded.creator, question=excluded.question, active=excluded.active
            """, (int(group_id), poll["creator"], poll["question"], int(poll["active"])))
            db.execute("DELETE FROM group_poll_options WHERE group_id=?", (int(group_id),))
            db.execute("DELETE FROM group_poll_votes WHERE group_id=?", (int(group_id),))
            db.executemany(
                "INSERT INTO group_poll_options(group_id,option_index,label) VALUES(?,?,?)",
                [(int(group_id), i, value) for i, value in enumerate(poll["options"])],
            )
            db.executemany(
                "INSERT INTO group_poll_votes(group_id,user_id,option_index) VALUES(?,?,?)",
                [(int(group_id), uid, choice) for uid, choice in poll["votes"].items()],
            )

    def handle(self, group_id: int, user_id: int, action: str) -> str:
        verb, _, value = action.strip().partition(" ")
        verb = verb.lower() or "help"
        group_id = int(group_id)
        poll = self.polls.get(group_id)
        if verb == "help":
            return (".poll create پرسش|گزینه۱|گزینه۲ — ساخت نظرسنجی\n"
                    ".poll vote شماره — ثبت یا تغییر رأی\n"
                    ".poll results — مشاهده نتیجه\n.poll close — بستن (فقط سازنده)")
        if verb == "create":
            parts = [part.strip() for part in value.split("|")]
            if len(parts) < 3 or len(parts) > self.MAX_OPTIONS + 1:
                return "❌ پرسش و ۲ تا ۸ گزینه لازم است."
            question, options = parts[0], parts[1:]
            if not question or len(question) > 200 or any(not item or len(item) > 100 for item in options):
                return "❌ طول پرسش یا گزینه‌ها معتبر نیست."
            if poll and poll["active"]:
                return "❌ در این گروه یک نظرسنجی فعال وجود دارد."
            self.polls[group_id] = {
                "creator": int(user_id), "question": question,
                "options": options, "votes": {}, "active": True,
            }
            self._save(group_id)
            return self._render(group_id, "📊 نظرسنجی جدید")
        if not poll:
            return "نظرسنجی فعالی وجود ندارد؛ .poll create را بزن."
        if verb == "vote":
            if not poll["active"]:
                return "این نظرسنجی بسته شده است."
            try:
                choice = int(value)
            except ValueError:
                return "روش: .poll vote شماره گزینه"
            if not 1 <= choice <= len(poll["options"]):
                return "شماره گزینه معتبر نیست."
            poll["votes"][int(user_id)] = choice - 1
            self._save(group_id)
            return "✅ رأی ثبت شد.\n" + self._render(group_id, "📊 نتیجه فعلی")
        if verb == "results":
            return self._render(group_id, "📊 نتیجه نظرسنجی")
        if verb == "close":
            if int(user_id) != poll["creator"]:
                return "فقط سازنده نظرسنجی می‌تواند آن را ببندد."
            poll["active"] = False
            self._save(group_id)
            return "🔒 نظرسنجی بسته شد.\n" + self._render(group_id, "📊 نتیجه نهایی")
        return "فرمان نامعتبر؛ .poll help"

    def _render(self, group_id: int, title: str) -> str:
        poll = self.polls[int(group_id)]
        votes = poll["votes"]
        counts = [sum(1 for value in votes.values() if value == index)
                  for index in range(len(poll["options"]))]
        rows = [f"{i + 1}. {option} — {counts[i]} رأی"
                for i, option in enumerate(poll["options"])]
        return f"{title}\n{poll['question']}\n" + "\n".join(rows) + f"\nمجموع رأی‌ها: {len(votes)}"
