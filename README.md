# وال‌گالری | Wall Gallery

![نمایی از سایت وال‌گالری](screenshot.png)

### [مشاهده سایت وال‌گالری ↗](https://matrixteam.cv/wallpaper-directory/)

دایرکتوری مستقل ۵۰ منبع والپیپر، با رابط فارسی و انگلیسی، تم ذغالی تیره و آبی، جست‌وجو، هشت دسته و طراحی واکنش‌گرا. سایت کاملاً استاتیک است و فایل `index.html` مستقیم و بدون سرور هم باز می‌شود. فونت Vazirmatn به‌صورت محلی در پوشه `fonts` قرار دارد و هیچ منبع خارجی (CDN) بارگذاری نمی‌شود.

## نکات مهم

این فهرست بر پایه منابع ارائه‌شده گردآوری شده و **رایگان بودن، عدم نیاز به ثبت‌نام، کیفیت و مجوز تک‌تک تصاویر مستقلاً تأیید نشده است**. ممکن است بعضی خدمات بخش پولی یا محتوای بزرگسال داشته باشند. پیش از استفاده، مجوز هر تصویر و شرایط سایت را بررسی کنید. والپیپرهای متحرک ممکن است به نرم‌افزار جداگانه نیاز داشته باشند. این پروژه میزبان تصاویر نیست و با سرویس‌های فهرست‌شده وابستگی ندارد.

## English

A bilingual (Persian and English), responsive, static directory of 50 wallpaper resources. Open `index.html` directly. Free access, account requirements, image licenses and availability are not independently verified and may vary; check the source before use. Some sites have paid or adult content, and live wallpapers may need additional software.

## اجرا

فایل `index.html` را باز کنید، یا برای توسعه از یک سرور محلی استفاده کنید:

```sh
python3 -m http.server 8000
```

## ویرایش داده‌ها

داده‌ها در `data.json` نگهداری می‌شوند و برای پشتیبانی از اجرای مستقیم در HTML نیز جاسازی شده‌اند. بعد از ویرایش JSON، `python3 scripts/sync.py` را اجرا کنید. توضیح‌های انگلیسی در آرایه `descriptionsEN` در HTML و به ترتیب داده‌ها قرار دارند و هنگام افزودن یا جابه‌جایی موارد باید همگام شوند. نام دستگاه‌ها در جاوااسکریپت با نگاشت `platformEN` به انگلیسی برگردانده می‌شوند. آمار بخش معرفی (تعداد منابع، دسته‌بندی‌ها و منابع متحرک) هنگام بارگذاری از همان داده‌ها محاسبه می‌شود. تصویر `hero.jpg` برای بنر و فونت `fonts/Vazirmatn-VF.woff2` (با مجوز SIL OFL در `fonts/OFL.txt`) برای نمایش صفحه لازم است. سپس `python3 -m unittest discover -s tests` را اجرا کنید.

## انتشار با GitHub Pages

مخزن را در حساب GitHub خود بسازید و فایل‌ها را push کنید. در Settings → Pages، گزینه Deploy from a branch و شاخه main و پوشه root را انتخاب کنید. انتشار به دسترسی حساب شما نیاز دارد و از پیش فعال نشده است.

## مجوز

کد این پروژه تحت مجوز MIT منتشر می‌شود. این مجوز شامل محتوای وب‌سایت‌های دیگر یا تصاویر آن‌ها نیست.
