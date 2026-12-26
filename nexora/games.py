from __future__ import annotations
import random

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
