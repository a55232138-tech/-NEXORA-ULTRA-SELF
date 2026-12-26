# راهنمای بسته ابزارهای آفلاین

این ابزارها در رجیستری هسته ثبت شده‌اند و در حالت ترمینال و اتصال سروش قابل استفاده‌اند.

## متن
- `.cleanws متن` یکدست‌سازی فاصله‌ها
- `.dedupe` به‌همراه متن چندخطی: حذف خط‌های تکراری
- `.sortlines` مرتب‌سازی خطوط
- `.freq متن` فراوانی واژه‌ها
- `.slug متن` شناسه URL-friendly
- `.palindrome متن` بررسی قرینه بودن
- `.acronym عبارت` ساخت سرواژه

## تبدیل و رمزگذاری
- `.morse TEXT` و `.unmorse CODE`
- `.rot13 متن`
- `.bin متن` و `.unbin BINARY`
- `.hex متن` و `.unhex HEX`

## داده و حریم خصوصی
- `.jsonfmt JSON` قالب‌بندی JSON
- `.jsonmin JSON` فشرده‌سازی JSON
- `.urls متن` استخراج لینک‌ها
- `.emails متن` استخراج ایمیل‌ها
- `.mask متن` پوشاندن ایمیل و شماره تلفن

## ابزارهای عمومی
- `.password [طول]` ساخت رمز با طول ۸ تا ۱۲۸
- `.uuid` ساخت شناسه UUID
- `.dice [وجه]` تاس ۲ تا ۱۰۰۰ وجهی
- `.utc` زمان فعلی UTC

## نمونه
```text
.slug Hello World
.morse SOS 42
.jsonfmt {"name":"NEXORA","active":true}
.password 32
.dedupe
خط اول
خط اول
خط دوم
```

ابزارها محلی‌اند و وابستگی به API مدیریتی سروش ندارند. برای فهرست فرمان‌های ثبت‌شده از `.help` استفاده کن. تست‌های واحد مربوط به این بسته در `tests/test_extra_tools.py` قرار دارند.


## ابزارهای تکمیلی متن و سرگرمی
- `.wrap عرض|متن` شکستن متن در عرض مشخص (۱۰ تا ۲۰۰)
- `.noblank متن` حذف خطوط خالی
- `.revwords متن` معکوس کردن ترتیب واژه‌ها
- `.title متن` تبدیل به Title Case
- `.sentence متن` تبدیل به Sentence case
- `.chars متن` شمارش پرتکرارترین نویسه‌ها
- `.initials عبارت` حروف اول واژه‌ها
- `.repeattext تعداد|متن` تکرار متن (حداکثر ۲۰ بار)
- `.choose گزینه۱، گزینه۲` انتخاب تصادفی
- `.randint حداقل حداکثر` عدد تصادفی در بازه
- `.coin` شیر یا خط
- `.8ball` پاسخ سرگرمی گوی جادویی
- `.scramble کلمه` به‌هم‌ریختن حروف
- `.wordlines متن` آمار خطوط و واژه‌ها
- `.nopunct متن` حذف علائم نگارشی
- `.altcase متن` حروف یکی‌درمیان بزرگ و کوچک

این فرمان‌ها ابزارهای محلی‌اند؛ برای انتخاب تصادفی یا بازی سرگرمی به مجوز مدیریتی گروه نیاز ندارند. برای فهرست دقیق فرمان‌ها در هر نسخه، `.help` را اجرا کن.


## فرمان‌های تکمیلی متن و داده
- تغییر حالت نوشتار: `.title`, `.sentence`, `.camel`, `.snake`, `.kebab`
- چیدمان و واژه‌ها: `.wrap 72|متن`, `.revwords`, `.sortwords`, `.uniquewords`, `.shufflelines`
- HTML و URL: `.htmlesc`, `.htmlunesc`, `.striphtml`, `.domain`, `.isurl`
- نگارش و مقایسه: `.mdtable`, `.diff متن اول||متن دوم`, `.quote`, `.unquote`
- شمارش و پالایش: `.lines`, `.words`, `.chars`, `.redact`
- گزینه و داده: `.choose گزینه۱، گزینه۲`, `.kvjson`, `.fingerprint`

نمونه:
```text
.camel hello world
.domain https://example.com/path
.diff نسخه اول||نسخه دوم
.kvjson
name=Ali
age=16
```
