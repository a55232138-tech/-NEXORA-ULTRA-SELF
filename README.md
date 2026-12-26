# NEXORA ULTRA SELF

سلف‌بات مستقل و ماژولار برای Soroush Plus؛ این پروژه جدا از NEXORA SELF قبلی است و هیچ فایلی از آن را تغییر نمی‌دهد.

## وضعیت
این commit اسکلت اجرایی و امن پروژه را اضافه می‌کند: تنظیمات، رجیستری فرمان‌ها، ابزارهای پایه، بازی‌های دوستانه، تست‌ها و اسکریپت‌های نصب/به‌روزرسانی. اتصال واقعی به حساب Soroush Plus در لایه adapter انجام می‌شود؛ تا زمانی که API دقیق نسخه نصب‌شده SplusPy بررسی نشده، ورود یا ارسال پیام را حدس نمی‌زنیم.

## نصب در Termux
```bash
pkg update -y && pkg install -y python git
git clone https://github.com/a55232138-tech/-NEXORA-ULTRA-SELF.git
cd -- -NEXORA-ULTRA-SELF
bash install.sh
```

## اجرا
```bash
cp config.example.json config.json
nano config.json
python main.py --check
python main.py
```

## فرمان‌های فعلی هسته
- `.help` راهنما
- `.ping` بررسی پاسخ‌گویی
- `.status` وضعیت برنامه
- `.calc 12*8` محاسبه امن عبارت ریاضی
- `.games` فهرست بازی‌ها
- `.guess start` شروع حدس عدد
- `.guess 42` حدس عدد
- `.rps rock|paper|scissors` سنگ‌کاغذقیچی

## امنیت
- توکن و اطلاعات نشست را در GitHub قرار ندهید.
- فایل `config.json` و نشست‌ها در `.gitignore` هستند.
- فرمان‌های گروهی/انبوه، ارسال ناخواسته و اقدامات مخرب در این نسخه پیاده‌سازی نشده‌اند.
- قابلیت‌های صوتی به‌صورت اختیاری و بدون ارسال داده به سرویس بیرونی فعال می‌شوند؛ اتصال TTS/STT در مرحله بعدی تکمیل می‌شود.

## به‌روزرسانی
```bash
bash update.sh
```

نسخه: 0.1.0-dev


## ابزارهای اضافه‌شده در توسعه
- `.qr متن|خروجی.png` ساخت QR (نیازمند `pip install -r requirements-media.txt`)
- `.zip مسیر|خروجی.zip` فشرده‌سازی فایل یا پوشه
- `.unzip فایل.zip|پوشه` استخراج امن ZIP با جلوگیری از path traversal
- `.ocr تصویر|eng` OCR اختیاری؛ علاوه بر نصب وابستگی‌ها، برنامه Tesseract و زبان موردنیاز باید روی دستگاه نصب باشند.
- `.tts متن|خروجی.mp3` ساخت گفتار فارسی با Edge TTS؛ نیازمند اینترنت و `pip install -r requirements-audio.txt`
- `.stt فایل.wav|پوشه-مدل-Vosk` تبدیل گفتار به متن آفلاین؛ فایل WAV باید mono/PCM16 باشد و مدل زبان Vosk جداگانه دریافت شود.

وابستگی‌های رسانه و صوت عمداً اختیاری‌اند تا نصب پایه در Termux سبک بماند. تست‌های خودکار با GitHub Actions روی Python 3.11 تا 3.13 اجرا می‌شوند.
