from __future__ import annotations
import random
import sqlite3

class GuessGame:
    def __init__(self): self.target=None
    def start(self):
        self.target=random.randint(1,100)
        return "🎯 عددی بین ۱ تا ۱۰۰ انتخاب کردم؛ حدست را بفرست."
    def guess(self,raw):
        if self.target is None: return "اول .guess start را بزن."
        try: value=int(raw)
        except ValueError: return "یک عدد صحیح بفرست."
        if not 1<=value<=100: return "عدد باید بین ۱ تا ۱۰۰ باشد."
        if value<self.target: return "بالاتر 🔼"
        if value>self.target: return "پایین‌تر 🔽"
        self.target=None
        return "🎉 آفرین! درست حدس زدی."

def play_rps(choice):
    aliases={"سنگ":"rock","کاغذ":"paper","قیچی":"scissors"}
    choice=aliases.get(choice.strip().lower(),choice.strip().lower())
    options=("rock","paper","scissors")
    if choice not in options: return "روش استفاده: .rps rock یا paper یا scissors"
    bot=random.choice(options)
    if choice==bot: result="مساوی شد."
    elif (choice,bot) in {("rock","scissors"),("paper","rock"),("scissors","paper")}: result="تو بردی! 🎉"
    else: result="این دور من بردم."
    return f"تو: {choice} | من: {bot}\n{result}"

class TicTacToe:
    WINS=((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))
    def __init__(self): self.reset()
    def reset(self): self.board=[" "]*9; self.turn="X"; self.finished=False
    def render(self):
        b=[v if v!=" " else str(i+1) for i,v in enumerate(self.board)]
        return f"{b[0]} | {b[1]} | {b[2]}\n--+---+--\n{b[3]} | {b[4]} | {b[5]}\n--+---+--\n{b[6]} | {b[7]} | {b[8]}"
    def move(self,raw):
        if self.finished: return "بازی تمام شده؛ .ttt new برای شروع دوباره."
        try: pos=int(raw)-1
        except ValueError: return "خانه‌ای از ۱ تا ۹ انتخاب کن."
        if pos not in range(9) or self.board[pos]!=" ": return "این خانه معتبر یا خالی نیست."
        self.board[pos]=self.turn
        if any(all(self.board[i]==self.turn for i in line) for line in self.WINS):
            self.finished=True
            return self.render()+f"\n🏆 برنده: {self.turn}"
        if " " not in self.board:
            self.finished=True
            return self.render()+"\n🤝 مساوی!"
        self.turn="O" if self.turn=="X" else "X"
        return self.render()+f"\nنوبت {self.turn}"


class GroupPartyGames:
    """Opt-in, per-group multiplayer mini-games with simple score tracking."""
    QUIZ = (
        ("پایتخت ژاپن کدام شهر است؟", ("توکیو", "tokyo")),
        ("حاصل ۹ ضربدر ۷ چند است؟", ("63", "۶۳")),
        ("بزرگ‌ترین سیاره منظومه شمسی؟", ("مشتری", "jupiter")),
        ("آب در فشار معمولی در چند درجه سانتی‌گراد می‌جوشد؟", ("100", "۱۰۰", "صد")),
    )
    WORDS = (("کتابخانه", "جایی برای نگهداری و امانت کتاب"), ("باران", "از ابرها می‌بارد"), ("آفتاب", "روشنایی روز"))
    SCRAMBLE_WORDS = (("کتاب", "چیزی برای خواندن"), ("باران", "از ابرها می‌بارد"), ("مدرسه", "محل درس خواندن"), ("سروش", "یک پیام‌رسان ایرانی"))

    def __init__(self, db_path=None):
        self.sessions = {}
        self.leaderboards = {}
        self.db_path = str(db_path) if db_path is not None else None
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS group_game_scores(
                        group_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        score INTEGER NOT NULL DEFAULT 0,
                        PRIMARY KEY(group_id,user_id)
                    )
                """)

    def _leaderboard(self, group_id):
        group_id = int(group_id)
        if group_id not in self.leaderboards:
            if self.db_path:
                with sqlite3.connect(self.db_path) as db:
                    rows = db.execute(
                        "SELECT user_id,score FROM group_game_scores WHERE group_id=?",
                        (group_id,),
                    ).fetchall()
                self.leaderboards[group_id] = {int(uid): int(score) for uid, score in rows}
            else:
                self.leaderboards[group_id] = {}
        return self.leaderboards[group_id]

    def _record_score(self, group_id, user_id):
        board = self._leaderboard(group_id)
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    INSERT INTO group_game_scores(group_id,user_id,score) VALUES(?,?,1)
                    ON CONFLICT(group_id,user_id) DO UPDATE SET score=score+1
                """, (int(group_id), int(user_id)))
            board[user_id] = board.get(user_id, 0) + 1
        else:
            board[user_id] = board.get(user_id, 0) + 1
        return board[user_id]

    @staticmethod
    def _normalize_answer(value: str) -> str:
        table = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
        return value.translate(table).casefold().strip()

    def handle(self, group_id: int, user_id: int, action: str) -> str:
        action = action.strip()
        parts = action.split(maxsplit=1)
        verb = parts[0].lower() if parts else "help"
        value = parts[1].strip() if len(parts) > 1 else ""
        session = self.sessions.get(group_id)

        if verb == "help":
            return ("🎮 بازی گروهی با شرکت داوطلبانه:\n"
                    ".party start quiz|math|word|scramble — شروع بازی\n"
                    ".party join — پیوستن\n"
                    ".party answer پاسخ — پاسخ دادن\n"
                    ".party status — امتیازها\n.party top — جدول رتبه‌بندی\n.party stop — توقف (فقط سازنده)")
        if verb == "start":
            kind = value.lower()
            if kind not in {"quiz", "math", "word", "scramble"}:
                return "نوع بازی: quiz یا math یا word یا scramble"
            if session:
                return "در این گروه یک بازی فعال است؛ ابتدا تمام یا متوقفش کنید."
            if kind == "quiz":
                question, answers = random.choice(self.QUIZ)
                data = {"question": question, "answers": tuple(a.casefold() for a in answers)}
            elif kind == "math":
                a, b = random.randint(2, 20), random.randint(2, 12)
                data = {"question": f"{a} × {b} چند می‌شود؟", "answers": (str(a*b),)}
            elif kind == "word":
                word, hint = random.choice(self.WORDS)
                data = {"question": f"کلمه چند حرفی: {len(word)} حرف\nراهنما: {hint}", "answers": (word.casefold(),)}
            else:
                word, hint = random.choice(self.SCRAMBLE_WORDS)
                letters = list(word)
                random.shuffle(letters)
                scrambled = "".join(letters)
                if scrambled == word and len(word) > 1:
                    scrambled = scrambled[1:] + scrambled[0]
                data = {"question": f"حروف به‌هم‌ریخته: {scrambled}\nراهنما: {hint}", "answers": (word.casefold(),)}
            self.sessions[group_id] = {
                "kind": kind, "owner": user_id, "players": {user_id},
                "scores": {}, "question": data["question"], "answers": data["answers"],
            }
            return f"🎯 بازی {kind} شروع شد!\n{data['question']}\nبرای شرکت .party join و سپس .party answer پاسخ"
        if not session:
            if verb == "top":
                board = self._leaderboard(group_id)
                rows = sorted(board.items(), key=lambda item: (-item[1], str(item[0])))[:10]
                return "🏆 جدول امتیازهای گروه:\n" + ("\n".join(f"{i}. {uid}: {score}" for i, (uid, score) in enumerate(rows, 1)) if rows else "هنوز امتیازی ثبت نشده.")
            if verb == "status":
                if self._leaderboard(group_id):
                    return self.handle(group_id, user_id, "top")
                return "بازی فعالی نیست؛ برای شروع .party start quiz را بزن."
            return "بازی فعالی نیست؛ برای شروع .party start quiz را بزن."
        if verb == "join":
            session["players"].add(user_id)
            session["scores"].setdefault(user_id, 0)
            return "✅ وارد بازی شدی؛ حالا پاسخ را با .party answer پاسخ بفرست."
        if verb == "answer":
            if user_id not in session["players"]:
                return "برای پاسخ دادن ابتدا .party join را بزن."
            if not value:
                return "روش: .party answer پاسخ"
            normalized = self._normalize_answer(value)
            accepted = {self._normalize_answer(item) for item in session["answers"]}
            if normalized not in accepted:
                return "❌ پاسخ درست نیست؛ دوباره تلاش کن."
            winner_score = self._record_score(group_id, user_id)
            self.sessions.pop(group_id, None)
            return (f"✅ پاسخ درست بود!\n🏆 برنده: {user_id} | امتیاز کل: {winner_score}\n"
                    "برای دور بعد .party start یا جدول .party top")
        if verb == "status":
            scores = session["scores"]
            rows = [f"{uid}: {score}" for uid, score in sorted(scores.items(), key=lambda item: (-item[1], str(item[0])))]
            return f"🎮 شرکت‌کنندگان: {len(session['players'])}\n" + ("\n".join(rows) if rows else "هنوز امتیازی ثبت نشده.")
        if verb == "top":
            board = self._leaderboard(group_id)
            rows = sorted(board.items(), key=lambda item: (-item[1], str(item[0])))[:10]
            return "🏆 جدول امتیازهای گروه:\n" + ("\n".join(f"{i}. {uid}: {score}" for i, (uid, score) in enumerate(rows, 1)) if rows else "هنوز امتیازی ثبت نشده.")
        if verb == "stop":
            if user_id != session["owner"]:
                return "فقط سازنده بازی می‌تواند آن را متوقف کند."
            self.sessions.pop(group_id, None)
            return "🛑 بازی این گروه متوقف شد."
        return "فرمان نامعتبر؛ .party help"
