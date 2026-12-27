# ممیزی سازگاری SplusPy

این ممیزی بر اساس مستندات عمومی API نسخه 2.2.11 انجام شده است؛ وابستگی پروژه نیز در requirements.txt روی spluspy==2.2.11 قفل است.

منبع مرجع نسخه: https://itskillmaster.github.io/spluspy/
مخزن upstream: https://github.com/Itskillmaster/spluspy

## مواردی که در مرجع API وجود دارند

### چرخه اتصال و فیلترها
- SoroushClient(session)
- client.start() و client.run_until_disconnected()
- client.on_message(filters.me / filters.group / filters.private)
- filters.new_chat_members و filters.left_chat_member

### پیام
- message.reply(), message.edit(), message.delete()
- message.get_reply_message(), message.download()
- message.copy(), message.forward()
- message.pin(), message.react(), message.mark_read()
- ویژگی‌های message.raw_text، message.text، message.chat_id، message.sender_id، message.is_group و message.is_channel

### گفتگو و حساب
- client.get_me(), client.get_dialogs()
- client.update_profile(), client.update_username()
- client.archive_chat(), client.unarchive_chat()
- client.get_chat(), client.get_user(), client.read_chat_history()
- client.create_group(), client.create_channel()
- client.join_chat(), client.leave_chat()

### مدیریت گروه و رسانه
- client.edit_admin(), client.edit_permissions(), client.kick_participant()
- client.block_user(), client.unblock_user()
- client.send_message(), client.send_file(), client.send_photo(), client.send_voice()
- Button.text() و پشتیبانی پارامتر buttons در message.edit()/reply()

## مواردی که هنوز نیازمند تست واقعی هستند
وجود متد در مستندات کتابخانه تضمین نمی‌کند که endpoint سرور برای همه حساب‌ها/گروه‌ها مجاز یا فعال باشد. این موارد فقط با حساب آزمایشی قابل تأییدند:
- ارسال، ویرایش و حذف در گروه/پیوی واقعی
- مجوزهای مدیر و محدودیت‌های گروه
- ساخت گروه/کانال و پیوستن به لینک
- عملکرد کیبورد در نسخه Android/Termux مورد استفاده
- دریافت درست رویدادهای ورود/خروج عضو

## محدودیت ادعا
این سند فقط وجود API در مرجع نسخه قفل‌شده را ثبت می‌کند؛ به معنی تأیید عملیاتی همه قابلیت‌ها در سرور یا تأییدیه رسمی سروش‌پلاس نیست. نشست کاربر نباید در GitHub یا فایل گزارش منتشر شود.
