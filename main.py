from __future__ import annotations
import argparse, json, logging
from pathlib import Path
from nexora.core import Command, build_registry
from nexora.games import GuessGame, TicTacToe, play_rps
from nexora.productivity import ProductivityStore, local_time
from nexora.text_tools import decorate, persian_digits
from nexora.media_tools import create_qr, create_zip, extract_zip, image_to_text\nfrom nexora.audio_tools import text_to_speech, speech_to_text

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
    registry.register(Command("games",".games","فهرست بازی‌ها",lambda _a,_c:"🎮 حدس عدد: .guess start | سنگ‌کاغذقیچی: .rps rock | دوز: .ttt new"))
    registry.register(Command("guess",".guess start | .guess 42","بازی حدس عدد",lambda a,_c:guess.start() if a.lower()=="start" else guess.guess(a)))
    registry.register(Command("rps",".rps rock|paper|scissors","سنگ‌کاغذقیچی",lambda a,_c:play_rps(a)))
    registry.register(Command("ttt",".ttt new | .ttt 5","دوز دو نفره محلی",lambda a,_c:(ttt.reset() or "بازی جدید!\n"+ttt.render()) if a.lower()=="new" else ttt.move(a)))
    registry.register(Command("note",".note متن | .notes","یادداشت محلی",lambda a,_c:("یادداشت‌ها:\n"+"\n".join(f"{i}. {b}" for i,b in store.list_notes()) if not a else f"✅ یادداشت #{store.add_note(a)} ذخیره شد.")))
    def reminder(a):
        if not a: return "روش: .remind 2026-12-31T18:30 متن یادآوری | .reminders"
        if a=="list": return "یادآورها:\n"+"\n".join(f"#{i} {d} — {b}" for i,d,b,_ in store.list_reminders())
        due,sep,body=a.partition(" ")
        if not sep: return "روش: .remind YYYY-MM-DDTHH:MM متن"
        try: return f"✅ یادآور #{store.add_reminder(due,body)} ذخیره شد."
        except ValueError: return "❌ تاریخ نامعتبر است؛ قالب YYYY-MM-DDTHH:MM را استفاده کن."
    registry.register(Command("remind",".remind YYYY-MM-DDTHH:MM متن","ثبت یادآور محلی",lambda a,_c:reminder(a)))
    registry.register(Command("reminders",".reminders","فهرست یادآورها",lambda _a,_c:reminder("list")))
    registry.register(Command("time",".time Asia/Tehran","ساعت منطقه زمانی",lambda a,_c:local_time(a or "Asia/Tehran")))
    registry.register(Command("digits",".digits 2026","تبدیل اعداد به فارسی",lambda a,_c:persian_digits(a)))
    def style(a):
        name,sep,txt=a.partition(" ")
        if not sep: return "روش: .style bold متن (bold/italic/bubble/fullwidth/mono)"
        try: return decorate(txt,name)
        except ValueError: return "استایل‌های مجاز: bold, italic, bubble, fullwidth, mono"
    registry.register(Command("style",".style bold متن","استایل متن لاتین",lambda a,_c:style(a)))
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
    return registry

def main():
    parser=argparse.ArgumentParser(description="NEXORA ULTRA SELF")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--connect",action="store_true",help="اتصال به حساب سروش پلاس")
    args=parser.parse_args()
    config=load_config()
    logging.basicConfig(level=getattr(logging,config.get("log_level","INFO").upper(),logging.INFO))
    registry=make_registry()
    if args.connect:
        if not config.get("spluspy",{}).get("enabled",False):
            raise SystemExit("ابتدا spluspy.enabled را در config.json روی true بگذار.")
        from nexora.soroush_adapter import run_soroush
        run_soroush(config["spluspy"].get("session_name","nexora_ultra_session"),
                    config.get("prefix","."),lambda line:registry.dispatch(line,{"registry":registry},config.get("prefix",".")))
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
