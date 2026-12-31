# PVNetwork v1.0.70 panel deployment · PVN-1058

[فارسی](#fa) · [Illustrated guide](UI-GUIDE.md#candidate-70) · [Change notes](RELEASE-NOTES-v1.0.70.md)

The main panel runs [0501eb3](https://github.com/DashSaman/OV-PvNetwork/commit/0501eb3516b8dd8c12fea0851e250baf3fde259e) as of 2026-12-31 UTC. Both [branch CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52863288592) and [PR CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52863296277) passed validation and installation on Debian 12, Ubuntu 22.04 and Ubuntu 24.04. Earlier runs reported a development dependency advisory. Updating the ESLint dependency js-yaml to 4.3.3 cleared both npm audits. A clean rebuild reproduced all 54 files of the tested reference build.

| Check | Result |
|---|---|
| Recovery | Before each switch, PostgreSQL was restored in a separate socket-only cluster. All 33 table counts, account and assignment fingerprints and usage counters matched their respective snapshots. The file rehearsals compared 305 files before the interface change and 349 before the panel upgrade, plus three runtime links each time. |
| Interface | Staged 44 new assets alongside the existing files. The index switch took 7.52 ms with all service processes unchanged. The old index remains available privately. |
| Panel | Compared 144 backend and script paths and 100 frontend, configuration and subscription files. The native source bundle matched byte for byte. Exercised 10 routes and 53 static assets with the staged application in process. One panel restart returned local health after 3.343 seconds. |
| Live verification | The local and public endpoints reported 1.0.70. Verified public sign-in, keyboard and reduced motion in Chromium, asset hashes, anonymous API denial, reseller filtering, backup summaries, subscription links and authenticated node callbacks. The checks created no customer accounts or sessions. |
| Continuity | No HTTP 5xx among 92 observed proxy responses after the panel switch. No panel traceback or startup failure. Account and assignment fingerprints matched and usage did not decrease. The node agent, VPN, tunnels, database, proxy and collector kept their process identities. Both temporary fallback timers were disarmed after success. |

## Browser evidence and limits

A local fixture covered 234 views across 13 languages, two display configurations and nine routes. The separate English and Persian responsive sweep covered nine widths. Profile selection produced 216 synthetic downloads across 108 configurations. A rendered scan measured 9,326 text observations and 874 control boundaries in 272 states. The control test covered 8,275 observations. The forced-color and 400% zoom tests passed. Eight native file inputs were also visually reviewed in Chromium.

The admin axe run reported zero violations across 228 scans and 336 entries requiring interpretation, including icon names, empty table fixtures, dynamic menu references and backgrounds. The subscription scan reported zero violations and 16 incomplete entries. These results do not certify every assistive technology or browser. No real customer VPN profile was used.

The deployed panel includes the matching source for future node installs. Existing node services were left running. No schema migration, credential rotation, firewall or VPN configuration change was required. The panel rollback restores the previous backend with the new interface. A separate index rollback restores the former interface after that step. Both leave current usage in place. Recovery locations and credentials are private. Public release and installer promotion remain separate.

<a id="fa"></a>
## گزارش فارسی

در ۱۰ دی ۱۴۰۵ به وقت تهران، پنل اصلی به نسخهٔ ۱.۰.۷۰ رسید. هر هشت بررسی گیت‌هاب موفق بود. ابتدا رابط جدید بدون ری‌استارت فعال شد. سپس با مجوز مالک، سرویس پنل یک بار راه‌اندازی شد و پس از ۳٫۳۴۳ ثانیه به درخواست سلامت پاسخ داد. نسخهٔ داخلی و عمومی هر دو ۱.۰.۷۰ بودند.

پیش از هر مرحله، بکاپ PostgreSQL در محیطی جدا بازیابی شد. تعداد ردیف‌های هر ۳۳ جدول، مشخصات حساب‌ها، تخصیص نودها و مصرف با همان لحظهٔ بکاپ تطابق داشتند. ورود، صفحهٔ اشتراک، دسترسی نماینده، ارتباط عامل نود و فایل‌های رابط بررسی شدند. در ۹۲ پاسخ مشاهده‌شده پس از تعویض پنل، خطای ۵xx ثبت نشد. سرویس‌های نود، VPN، پروکسی، دیتابیس و تونل‌ها ری‌استارت نشدند.

در آزمون محلی، ۲۳۴ نمایش در ۱۳ زبان، ۲۱۶ دانلود ساختگی، حالت رنگ‌های اجباری و بزرگ‌نمایی ۴۰۰٪ بررسی شدند. مواردی که ابزار خودکار دربارهٔ آن‌ها نتیجهٔ قطعی نداشت جداگانه ثبت شدند. این آزمون‌ها تمام مرورگرها و صفحه‌خوان‌ها را پوشش نمی‌دهند. از پروفایل واقعی کاربر برای اتصال VPN استفاده نشد.

بکاپ و دستورات بازگشت در محل خصوصی محفوظ‌اند. ابتدا می‌توان بک‌اند قبلی را با ظاهر جدید برگرداند و سپس در صورت نیاز ظاهر قبلی را بازیابی کرد. مصرف جدید کاربران با این روش حفظ می‌شود. نصب‌کنندهٔ عمومی و نسخهٔ سرویس‌های در حال اجرای نودها تغییر نکرده‌اند.

[راهنمای تصویری](UI-GUIDE.fa.md#candidate-70) · [تغییرات](RELEASE-NOTES-v1.0.70.fa.md)
