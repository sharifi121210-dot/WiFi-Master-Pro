# WiFi Master Pro — Android starter project

این نسخه اولیه و قابل توسعه برای Android 13 با Python + Kivy است.

## امکانات موجود در نسخه اولیه
- داشبورد موبایلی
- خواندن وضعیت Wi-Fi و IP محلی
- تلاش برای اسکن شبکه‌های Wi-Fi اطراف با Android WifiManager
- جست‌وجوی ابتدایی IPهای پاسخ‌گو در شبکه محلی

## ساخت APK
ساخت APK اندروید با Buildozer معمولاً در Linux یا WSL2 انجام می‌شود؛
در Windows می‌توانید Ubuntu را از طریق WSL2 نصب کنید.

در ترمینال Ubuntu:
```bash
sudo apt update
sudo apt install -y python3-pip git zip unzip openjdk-17-jdk   build-essential autoconf libtool pkg-config zlib1g-dev   libncurses5-dev libncursesw5-dev libtinfo6 cmake
python3 -m pip install --user buildozer cython
cd WiFi_Master_Pro
buildozer android debug
```
APK در پوشه `bin/` ساخته می‌شود.

## محدودیت‌ها و مرحله بعد
- اسکن Wi-Fi در Android 13 به مجوزهای زمان اجرا، فعال بودن Location و محدودیت‌های سازنده گوشی وابسته است.
- نام دقیق دستگاه‌های متصل، مصرف اینترنت هر دستگاه، QoS و مسدودسازی را نمی‌توان از یک اپ عمومی و بدون همکاری مودم تضمین کرد.
- برای کنترل واقعی TP-Link باید مدل دقیق مودم، نسخه Firmware و روش ورود/رابط مدیریتی آن مشخص شود.
- این برنامه فعلاً هیچ دستگاهی را مسدود نمی‌کند و تنظیمات مودم را تغییر نمی‌دهد.
- فقط شبکه‌ای را بررسی کنید که مالک آن هستید یا اجازه مدیریت آن را دارید.

## اطلاعات لازم برای نسخه بعد
از برچسب پشت مودم عکس بفرستید یا مدل را بنویسید (مثلاً Archer C6, TL-WR840N).
همچنین اگر پنل مودم در مرورگر باز می‌شود، آدرس محلی آن را بگویید (معمولاً 192.168.0.1 یا 192.168.1.1).
رمز مدیریت مودم را در چت ارسال نکنید.
