"""Opt-in two-player group tic-tac-toe."""
from __future__ import annotations

import random


class GroupTicTacToe:
    WINS = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6))

    def __init__(self):
        self.games: dict[int, dict] = {}

    def handle(self, chat_id: int, user_id: int, action: str) -> str:
        parts = action.strip().split(maxsplit=1)
        verb = parts[0].lower() if parts else "help"
        value = parts[1].strip() if len(parts) > 1 else ""
        game = self.games.get(int(chat_id))

        if verb == "help":
            return (".tttgroup start — ساخت بازی\n.tttgroup join — ورود بازیکن دوم\n"
                    ".tttgroup move 1..9 — حرکت\n.tttgroup status — وضعیت\n.tttgroup stop — توقف سازنده")
        if verb == "start":
            if game and not game["finished"]:
                return "در این گروه بازی فعالی وجود دارد."
            self.games[int(chat_id)] = {
                "owner": int(user_id), "players": [int(user_id)], "board": [None] * 9,
                "turn": 0, "finished": False,
            }
            return "⭕ بازی دوز گروهی ساخته شد؛ بازیکن دوم با .tttgroup join وارد شود.\n" + self._render(self.games[int(chat_id)])
        if not game:
            return "بازی فعالی نیست؛ .tttgroup start را بزن."
        if verb == "join":
            if game["finished"]:
                return "این بازی تمام شده است."
            if int(user_id) in game["players"]:
                return "تو قبلاً وارد این بازی شده‌ای."
            if len(game["players"]) >= 2:
                return "ظرفیت این بازی تکمیل است."
            game["players"].append(int(user_id))
            return "✅ وارد بازی شدی؛ علامت تو O است.\n" + self._render(game)
        if verb == "status":
            return self._render(game)
        if verb == "stop":
            if int(user_id) != game["owner"]:
                return "فقط سازنده می‌تواند بازی را متوقف کند."
            game["finished"] = True
            return "🛑 بازی متوقف شد."
        if verb == "move":
            if len(game["players"]) != 2:
                return "ابتدا بازیکن دوم باید با .tttgroup join وارد شود."
            if game["finished"]:
                return "بازی تمام شده است."
            if int(user_id) not in game["players"]:
                return "برای حرکت باید عضو همین بازی باشی."
            if game["players"][game["turn"]] != int(user_id):
                return "نوبت بازیکن دیگری است."
            try:
                pos = int(value) - 1
            except ValueError:
                return "خانه‌ای از ۱ تا ۹ انتخاب کن: .tttgroup move 5"
            if pos not in range(9) or game["board"][pos] is not None:
                return "این خانه معتبر یا خالی نیست."
            mark = "X" if game["turn"] == 0 else "O"
            game["board"][pos] = mark
            if any(all(game["board"][i] == mark for i in line) for line in self.WINS):
                game["finished"] = True
                return self._render(game) + f"\n🏆 برنده: {game['players'][game['turn']]} ({mark})"
            if all(cell is not None for cell in game["board"]):
                game["finished"] = True
                return self._render(game) + "\n🤝 بازی مساوی شد."
            game["turn"] = 1 - game["turn"]
            return self._render(game) + f"\nنوبت: {game['players'][game['turn']]}"
        return "فرمان نامعتبر؛ .tttgroup help"

    @staticmethod
    def _render(game: dict) -> str:
        cells = [cell if cell is not None else str(i + 1) for i, cell in enumerate(game["board"])]
        return ("\n".join((" | ".join(cells[i:i + 3]) for i in (0, 3, 6))) +
                f"\nبازیکنان: {game['players'][0]}" +
                (f" و {game['players'][1]}" if len(game["players"]) > 1 else " و منتظر بازیکن دوم"))


class TwoPlayerDuel:
    """Two-player chat games: simultaneous rock-paper-scissors or closest guess."""
    def __init__(self):
        self.games: dict[int, dict] = {}

    def handle(self, chat_id: int, user_id: int, action: str) -> str:
        parts = action.strip().split(maxsplit=1)
        verb = parts[0].lower() if parts else "help"
        value = parts[1].strip().lower() if len(parts) > 1 else ""
        game = self.games.get(int(chat_id))
        if verb == "help":
            return ("🎮 بازی دونفره: .duel start rps یا .duel start guess\n"
                    ".duel join — ورود نفر دوم\n.duel play rock|paper|scissors یا .duel play عدد\n"
                    ".duel status — وضعیت | .duel stop — توقف سازنده")
        if verb == "start":
            if value not in {"rps", "guess"}:
                return "نوع بازی: rps یا guess"
            if game and not game["finished"]:
                return "در این گفتگو یک بازی دونفره فعال است."
            game = {"owner": int(user_id), "players": [int(user_id)], "kind": value,
                    "moves": {}, "target": random.randint(1, 50), "finished": False}
            self.games[int(chat_id)] = game
            return ("✊ بازی سنگ‌کاغذقیچی ساخته شد؛ نفر دوم .duel join بزند." if value == "rps"
                    else "🎯 مسابقه حدس عدد ساخته شد؛ عددی بین ۱ تا ۵۰ انتخاب شده، نفر دوم .duel join بزند.")
        if not game:
            return "بازی فعالی نیست؛ .duel start rps را بزن."
        if verb == "join":
            if int(user_id) in game["players"]:
                return "تو قبلاً عضو این بازی هستی."
            if len(game["players"]) >= 2:
                return "ظرفیت بازی تکمیل است."
            game["players"].append(int(user_id))
            return "✅ بازیکن دوم وارد شد؛ هر دو با .duel play حرکتتان را ثبت کنید."
        if verb == "status":
            return f"🎮 نوع: {game['kind']} | بازیکنان: {', '.join(map(str, game['players']))} | حرکت ثبت‌شده: {len(game['moves'])}/2"
        if verb == "stop":
            if int(user_id) != game["owner"]:
                return "فقط سازنده بازی می‌تواند آن را متوقف کند."
            game["finished"] = True
            return "🛑 بازی دونفره متوقف شد."
        if verb == "play":
            if game["finished"]:
                return "این بازی تمام شده است."
            if int(user_id) not in game["players"] or len(game["players"]) != 2:
                return "فقط دو بازیکن ثبت‌شده می‌توانند بازی کنند؛ ابتدا نفر دوم join کند."
            if int(user_id) in game["moves"]:
                return "حرکتت ثبت شده؛ منتظر بازیکن دیگر بمان."
            if game["kind"] == "rps":
                aliases = {"سنگ": "rock", "کاغذ": "paper", "قیچی": "scissors"}
                move = aliases.get(value, value)
                if move not in {"rock", "paper", "scissors"}:
                    return "روش: .duel play rock یا paper یا scissors"
            else:
                try:
                    move = int(value)
                except ValueError:
                    return "روش: .duel play عدد بین ۱ تا ۵۰"
                if not 1 <= move <= 50:
                    return "عدد باید بین ۱ تا ۵۰ باشد."
            game["moves"][int(user_id)] = move
            if len(game["moves"]) < 2:
                return "✅ حرکتت ثبت شد؛ نتیجه پس از حرکت بازیکن دیگر اعلام می‌شود."
            first, second = game["players"]
            a, b = game["moves"][first], game["moves"][second]
            if game["kind"] == "rps":
                if a == b:
                    result = "🤝 مساوی!"
                elif (a, b) in {( "rock", "scissors"), ("paper", "rock"), ("scissors", "paper")}:
                    result = f"🏆 برنده: {first}"
                else:
                    result = f"🏆 برنده: {second}"
                details = f"{first}: {a} | {second}: {b}"
            else:
                da, db = abs(a - game["target"]), abs(b - game["target"])
                result = "🤝 مساوی!" if da == db else f"🏆 برنده: {first if da < db else second}"
                details = f"عدد هدف: {game['target']} | {first}: {a} (اختلاف {da}) | {second}: {b} (اختلاف {db})"
            game["finished"] = True
            return f"{details}\\n{result}"
        return "فرمان نامعتبر؛ .duel help"
