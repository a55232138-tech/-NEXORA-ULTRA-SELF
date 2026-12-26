"""Opt-in group polls with one vote per participant."""
from __future__ import annotations


class GroupPollManager:
    MAX_OPTIONS = 8

    def __init__(self):
        self.polls = {}

    def handle(self, group_id: int, user_id: int, action: str) -> str:
        verb, _, value = action.strip().partition(" ")
        verb = verb.lower() or "help"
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
                "creator": user_id, "question": question, "options": options,
                "votes": {}, "active": True,
            }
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
            poll["votes"][user_id] = choice - 1
            return "✅ رأی ثبت شد.\n" + self._render(group_id, "📊 نتیجه فعلی")
        if verb == "results":
            return self._render(group_id, "📊 نتیجه نظرسنجی")
        if verb == "close":
            if user_id != poll["creator"]:
                return "فقط سازنده نظرسنجی می‌تواند آن را ببندد."
            poll["active"] = False
            return "🔒 نظرسنجی بسته شد.\n" + self._render(group_id, "📊 نتیجه نهایی")
        return "فرمان نامعتبر؛ .poll help"

    def _render(self, group_id: int, title: str) -> str:
        poll = self.polls[group_id]
        votes = poll["votes"]
        counts = [sum(1 for value in votes.values() if value == index)
                  for index in range(len(poll["options"]))]
        rows = [f"{i + 1}. {option} — {counts[i]} رأی"
                for i, option in enumerate(poll["options"])]
        return f"{title}\n{poll['question']}\n" + "\n".join(rows) + f"\nمجموع رأی‌ها: {len(votes)}"
