from __future__ import annotations
import random

class GuessGame:
    def __init__(self) -> None:
        self.target: int | None = None

    def start(self) -> str:
        self.target = random.randint(1, 100)
        return "🎯 عددی بین ۱ تا ۱۰۰ انتخاب کردم؛ حدست را بفرست."

    def guess(self, raw: str) -> str:
        if self.target is None:
            return "اول .guess start را بزن."
        try:
            value = int(raw)
        except ValueError:
            return "یک عدد صحیح بفرست."
        if not 1 <= value <= 100:
            return "عدد باید بین ۱ تا ۱۰۰ باشد."
        if value < self.target:
            return "بالاتر 🔼"
        if value > self.target:
            return "پایین‌تر 🔽"
        self.target = None
        return "🎉 آفرین! درست حدس زدی."

def play_rps(choice: str) -> str:
    aliases = {"سنگ":"rock", "کاغذ":"paper", "قیچی":"scissors"}
    choice = aliases.get(choice.strip().lower(), choice.strip().lower())
    options = ("rock", "paper", "scissors")
    if choice not in options:
        return "روش استفاده: .rps rock یا paper یا scissors"
    bot = random.choice(options)
    if choice == bot:
        result = "مساوی شد."
    elif (choice, bot) in {("rock","scissors"),("paper","rock"),("scissors","paper")}:
        result = "تو بردی! 🎉"
    else:
        result = "این دور من بردم."
    return f"تو: {choice} | من: {bot}\n{result}"
