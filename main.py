from __future__ import annotations
import argparse, json, logging
from pathlib import Path
from nexora.core import Command, build_registry
from nexora.games import GuessGame, TicTacToe, play_rps
from nexora.productivity import ProductivityStore, local_time
from nexora.text_tools import (
    decorate, persian_digits, reverse_text, remove_diacritics,
    text_stats, url_encode, url_decode, base64_encode, base64_decode, sha256_text,
)
from nexora.media_tools import create_qr, create_zip, extract_zip, image_to_text
from nexora.audio_tools import text_to_speech, speech_to_text

ROOT=Path(__file__).resolve().parent
CONFIG_PATH=ROOT/"config.json"

def load_config():
    if not CONFIG_PATH.exists():
        raise SystemExit("config.json پیدا نشد. ابتدا: cp config.example.json config.json")
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def make_registry():
    registry=build_registry()
    guess, ttt=GuessGame(), TicTacToe()
    store=ProductivityStore(ROOT/"nexora_data.sqlite3")
    registry.register(Command("games",".games","فهرست بازی‌ها",lambda _a,_c:"🎮 بازی‌ها و سرگرمی:\\n.guess start — حدس عدد\\n.rps rock|paper|scissors — سنگ‌کاغذقیچی\\n.ttt new — دوز محلی\\n.coin — شیر یا خط\\n.8ball — گوی جادویی\\n.choose گزینه۱، گزینه۲ — انتخاب تصادفی\\n.randint 1 100 — عدد تصادفی\\n.scramble کلمه — به‌هم‌ریختن حروف\\n.dice 20 — تاس چندوجهی"))
    registry.register(Command("guess",".guess start | .guess 42","بازی حدس عدد",lambda a,_c:guess.start() if a.lower()=="start" else guess.guess(a)))
    registry.register(Command("rps",".rps rock|paper|scissors","سنگ‌کاغذقیچی",lambda a,_c:play_rps(a)))
    registry.register(Command("ttt",".ttt new | .ttt 5","دوز دو نفره محلی",lambda a,_c:(ttt.reset() or "بازی جدید!\n"+ttt.render()) if a.lower()=="new" else ttt.move(a)))
    def notes(a):
        if not a:
            rows=store.list_notes()
            return "📝 یادداشت‌ها:\n"+("\n".join(f"#{i} {b}" for i,b in rows) or "یادداشتی ثبت نشده.")
        if a.startswith("del "):
            try: ok=store.delete_note(int(a[4:].strip()))
            except ValueError: return "روش: .note del شناسه"
            return "✅ یادداشت حذف شد." if ok else "❌ شناسه پیدا نشد."
        if a.startswith("find "):
            rows=store.search_notes(a[5:])
            return "🔎 نتیجه جست‌وجو:\n"+("\n".join(f"#{i} {b}" for i,b in rows) or "نتیجه‌ای پیدا نشد.")
        return f"✅ یادداشت #{store.add_note(a)} ذخیره شد."
    registry.register(Command("note",".note متن | .note del شناسه | .note find عبارت","یادداشت، حذف و جست‌وجوی محلی",lambda a,_c:notes(a)))
    registry.register(Command("notes",".notes","فهرست یادداشت‌ها",lambda _a,_c:notes("")))

    def reminder(a):
        if not a: return "روش: .remind YYYY-MM-DDTHH:MM متن | .reminders | .remind done شناسه"
        if a.startswith("done "):
            try: ok=store.complete_reminder(int(a[5:].strip()))
            except ValueError: return "روش: .remind done شناسه"
            return "✅ یادآور انجام‌شده شد." if ok else "❌ شناسه پیدا نشد."
        if a=="list":
            rows=store.list_reminders()
            return "⏰ یادآورها:\n"+("\n".join(f"#{i} {d} — {b}" for i,d,b,_ in rows) or "یادآور بازی وجود ندارد.")
        due,sep,body=a.partition(" ")
        if not sep: return "روش: .remind YYYY-MM-DDTHH:MM متن"
        try: return f"✅ یادآور #{store.add_reminder(due,body)} ذخیره شد."
        except ValueError: return "❌ تاریخ نامعتبر است؛ قالب YYYY-MM-DDTHH:MM را استفاده کن."
    registry.register(Command("remind",".remind تاریخ‌وساعت متن | .remind done شناسه","ثبت و تکمیل یادآور محلی",lambda a,_c:reminder(a)))
    registry.register(Command("reminders",".reminders","فهرست یادآورهای باز",lambda _a,_c:reminder("list")))

    def tasks(a):
        if not a or a=="list":
            rows=store.list_tasks()
            return "📌 کارهای باز:\n"+("\n".join(f"#{i} {b}" for i,b,_ in rows) or "کاری باقی نمانده.")
        action,_,value=a.partition(" ")
        if action=="add" and value.strip():
            return f"✅ کار #{store.add_task(value)} ثبت شد."
        if action=="done":
            try: ok=store.complete_task(int(value.strip()))
            except ValueError: return "روش: .task done شناسه"
            return "✅ کار انجام‌شده شد." if ok else "❌ شناسه پیدا نشد."
        if action=="del":
            try: ok=store.delete_task(int(value.strip()))
            except ValueError: return "روش: .task del شناسه"
            return "✅ کار حذف شد." if ok else "❌ شناسه پیدا نشد."
        if action=="all":
            rows=store.list_tasks(include_done=True)
            return "📋 همه کارها:\n"+("\n".join(f"#{i} [{'✓' if done else ' '}] {b}" for i,b,done in rows) or "کاری ثبت نشده.")
        return "روش: .task add متن | .task list | .task done شناسه | .task del شناسه | .task all"
    registry.register(Command("task",".task add متن | .task done شناسه | .task all","مدیریت فهرست کارها",lambda a,_c:tasks(a)))

    def bookmarks(a):
        action,_,value=a.partition(" ")
        if action=="add":
            parts=value.split("|",1)
            if len(parts)!=2: return "روش: .bookmark add عنوان|https://example.com"
            try: return f"🔖 نشانک #{store.add_bookmark(parts[0],parts[1])} ذخیره شد."
            except ValueError: return "❌ عنوان یا نشانی http(s) معتبر نیست."
        if action=="del":
            try: ok=store.delete_bookmark(int(value.strip()))
            except ValueError: return "روش: .bookmark del شناسه"
            return "✅ نشانک حذف شد." if ok else "❌ شناسه پیدا نشد."
        query=value if action=="find" else ""
        rows=store.list_bookmarks(query)
        return "🔖 نشانک‌ها:\\n"+("\\n".join(f"#{i} {title} — {url}" for i,title,url in rows) or "نشانکی پیدا نشد.")
    registry.register(Command("bookmark",".bookmark add عنوان|URL | .bookmark list | .bookmark find عبارت | .bookmark del شناسه","مدیریت نشانک‌های محلی",lambda a,_c:bookmarks(a or "list")))

    def snippets(a):
        action,_,value=a.partition(" ")
        if action=="set":
            name,sep,body=value.partition("|")
            if not sep: return "روش: .snippet set نام|متن"
            try: store.set_snippet(name,body)
            except ValueError: return "❌ نام یا متن قطعه نامعتبر است."
            return "✅ قطعه متن ذخیره شد."
        if action=="get":
            body=store.get_snippet(value)
            return body if body is not None else "❌ قطعه‌ای با این نام پیدا نشد."
        if action=="del":
            return "✅ قطعه حذف شد." if store.delete_snippet(value) else "❌ نام پیدا نشد."
        rows=store.list_snippets()
        return "📌 قطعه‌های ذخیره‌شده:\\n"+("\\n".join(name for name,_ in rows) or "قطعه‌ای ذخیره نشده.")
    registry.register(Command("snippet",".snippet set نام|متن | .snippet get نام | .snippet list | .snippet del نام","مدیریت متن‌های آماده",lambda a,_c:snippets(a or "list")))

    def habits(a):
        action,_,value=a.partition(" ")
        if action=="add":
            try: return f"✅ عادت #{store.add_habit(value)} ثبت شد."
            except ValueError: return "❌ نام عادت معتبر نیست."
        if action=="done":
            try: ok=store.check_habit(int(value.strip()))
            except ValueError: return "روش: .habit done شناسه"
            return "✅ عادت امروز ثبت شد." if ok else "❌ عادت پیدا نشد یا امروز قبلاً ثبت شده."
        if action=="streak":
            try: return f"🔥 تداوم فعلی: {store.habit_streak(int(value.strip()))} روز"
            except ValueError: return "روش: .habit streak شناسه"
        rows=store.list_habits()
        return "🎯 عادت‌ها:\\n"+("\\n".join(f"#{i} {name}" for i,name in rows) or "عادتی ثبت نشده.")
    registry.register(Command("habit",".habit add نام | .habit done شناسه | .habit streak شناسه | .habit list","پیگیری عادت‌های روزانه",lambda a,_c:habits(a or "list")))

    registry.register(Command("time",".time Asia/Tehran","ساعت منطقه زمانی",lambda a,_c:local_time(a or "Asia/Tehran")))
    registry.register(Command("digits",".digits 2026","تبدیل اعداد به فارسی",lambda a,_c:persian_digits(a)))
    def style(a):
        name,sep,txt=a.partition(" ")
        if not sep: return "روش: .style bold متن (bold/italic/bubble/fullwidth/mono)"
        try: return decorate(txt,name)
        except ValueError: return "استایل‌های مجاز: bold, italic, bubble, fullwidth, mono"
    registry.register(Command("style",".style bold متن","استایل متن لاتین",lambda a,_c:style(a)))

    registry.register(Command("reverse",".reverse متن","برعکس کردن متن",lambda a,_c:reverse_text(a)))
    registry.register(Command("clean",".clean متن","حذف اعراب و نشانه‌های ترکیبی",lambda a,_c:remove_diacritics(a)))
    def stats(a):
        s=text_stats(a)
        return f"تعداد نویسه: {s['characters']} | بدون فاصله: {s['characters_no_spaces']} | کلمه: {s['words']} | خط: {s['lines']}"
    registry.register(Command("count",".count متن","آمار متن",lambda a,_c:stats(a)))
    registry.register(Command("urlenc",".urlenc متن","کدگذاری URL",lambda a,_c:url_encode(a)))
    registry.register(Command("urldec",".urldec متن-کدشده","بازکردن کد URL",lambda a,_c:url_decode(a)))
    registry.register(Command("b64enc",".b64enc متن","کدگذاری Base64",lambda a,_c:base64_encode(a)))
    def b64dec(a):
        try: return base64_decode(a)
        except ValueError: return "❌ ورودی Base64 معتبر UTF-8 نیست."
    registry.register(Command("b64dec",".b64dec متن-کدشده","بازکردن Base64",lambda a,_c:b64dec(a)))
    registry.register(Command("sha256",".sha256 متن","محاسبه هش SHA-256 متن",lambda a,_c:sha256_text(a)))
    def file_args(a):
        return a.split("|", 1) if "|" in a else [a]
    def qr(a):
        parts=file_args(a)
        if len(parts)!=2: return "روش: .qr متن|مسیر-خروجی.png"
        return f"✅ QR ذخیره شد: {create_qr(parts[0],parts[1])}"
    def zip_cmd(a):
        parts=file_args(a)
        if len(parts)!=2: return "روش: .zip مسیر-فایل-یا-پوشه|خروجی.zip"
        return f"✅ فایل ZIP ساخته شد: {create_zip(parts[0],parts[1])}"
    def unzip_cmd(a):
        parts=file_args(a)
        if len(parts)!=2: return "روش: .unzip فایل.zip|پوشه-مقصد"
        return f"✅ استخراج شد: {extract_zip(parts[0],parts[1])}"
    def ocr(a):
        parts=a.split("|",1)
        if not parts or not parts[0].strip(): return "روش: .ocr مسیر-تصویر|eng یا fas"
        return image_to_text(parts[0],parts[1] if len(parts)>1 else "eng") or "متنی پیدا نشد."
    registry.register(Command("qr",".qr متن|خروجی.png","ساخت QR محلی",lambda a,_c:qr(a)))
    registry.register(Command("zip",".zip مسیر|خروجی.zip","فشرده‌سازی فایل/پوشه",lambda a,_c:zip_cmd(a)))
    registry.register(Command("unzip",".unzip فایل.zip|پوشه","استخراج امن ZIP",lambda a,_c:unzip_cmd(a)))
    registry.register(Command("ocr",".ocr تصویر|eng","استخراج متن تصویر (نیازمند ابزار اختیاری)",lambda a,_c:ocr(a)))
    def tts(a):
        parts=a.split("|",1)
        if len(parts)!=2: return "روش: .tts متن|خروجی.mp3"
        return f"🔊 فایل صوتی ساخته شد: {text_to_speech(parts[0],parts[1])}"
    def stt(a):
        parts=a.split("|",1)
        if len(parts)!=2: return "روش: .stt فایل.wav|پوشه-مدل-Vosk"
        return speech_to_text(parts[0],parts[1]) or "گفتاری تشخیص داده نشد."
    registry.register(Command("tts",".tts متن|خروجی.mp3","تبدیل متن به گفتار (نیازمند اینترنت و ابزار اختیاری)",lambda a,_c:tts(a)))
    registry.register(Command("stt",".stt فایل.wav|مدل-Vosk","تبدیل گفتار به متن آفلاین",lambda a,_c:stt(a)))
    registry.productivity_store = store
    return registry

def main():
    parser=argparse.ArgumentParser(description="NEXORA ULTRA SELF")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--connect",action="store_true",help="اتصال به حساب سروش پلاس")
    args=parser.parse_args()
    config=load_config()
    logging.basicConfig(
        level=getattr(logging, config.get("log_level", "INFO").upper(), logging.INFO),
        filename=str(ROOT / "nexora.log"),
        encoding="utf-8",
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    registry=make_registry()
    if args.connect:
        if not config.get("spluspy",{}).get("enabled",False):
            raise SystemExit("ابتدا spluspy.enabled را در config.json روی true بگذار.")
        from nexora.soroush_adapter import run_soroush
        run_soroush(config["spluspy"].get("session_name","nexora_ultra_session"),
                    config.get("prefix","."),lambda line:registry.dispatch(line,{"registry":registry},config.get("prefix",".")),
                    config.get("timezone", "Asia/Tehran"), registry.productivity_store)
        return
    if args.check:
        print("✅ تنظیمات و هسته سالم هستند.")
        print(f"نسخه: 0.2.0-dev | پیشوند: {config.get('prefix','.')}")
        return
    print("NEXORA ULTRA SELF 0.2.0-dev — برای خروج exit")
    while True:
        try: line=input("NEXORA> ").strip()
        except (EOFError,KeyboardInterrupt): print(); break
        if line.lower() in {"exit","quit","خروج"}: break
        output=registry.dispatch(line,{"registry":registry},config.get("prefix","."))
        if output: print(output)

if __name__=="__main__": main()
