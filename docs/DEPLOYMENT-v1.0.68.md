# Panel deployment · PVN-1056

[فارسی](#fa) · [Changes](RELEASE-NOTES-v1.0.68.md) · [Desktop and phone guide](UI-GUIDE.md#candidate-68)

On 2026-12-30 the owner approved a panel-only deployment of [629def7](https://github.com/DashSaman/OV-PvNetwork/commit/629def7fecc1c7ab2f918dce14df4b13580bbef2). The [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52774385190) and [pull request](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52774393194) each passed validation and all three native installation jobs. The published installer still targets v1.0.67.

| Check | Result |
|---|---|
| Before switching | Compared the running backend with the previous source and the staged backend with the candidate. Preserved the existing configuration, data and Python environment links, along with older hashed assets for open tabs. |
| Recovery | Verified the runtime archive by extracting critical files and comparing their hashes. Restored a native PostgreSQL dump in an isolated cluster with a private Unix socket. Row counts in all 33 tables, identity and assignment fingerprints and usage matched the exported snapshot. |
| Switch | Changed the application link and restarted only the panel. Local health returned in 3.294 seconds from the switch. No HTTP 5xx was observed in the proxy log during the initial checks. The database, VPN, tunnel and proxy processes kept their PIDs. |
| After switching | Local and public health and HTML returned 200. Current and previous assets loaded. The public login form passed Persian and English layout and keyboard checks. A subscription rendered the expected links. Private endpoints rejected unauthenticated reads. Read-only calls to the staged handlers verified owner filtering and the new backup summary. |
| Rollback | The prior release, a checked backup, checksums and a scoped rollback command were retained privately. Automatic reversal was armed for the change. The checks passed without reverting. The schema did not change, so application rollback preserves newer usage. |

These checks do not establish end-to-end VPN connectivity from a separate client. They did not use an administrator password or change access credentials. The follow-up review in [#94](https://github.com/DashSaman/OV-PvNetwork/pull/94) was excluded.

<a id="fa"></a>
## گزارش فارسی

در ۹ دی ۱۴۰۵ با اجازهٔ مالک فقط پنل به نسخهٔ ۱.۰.۶۸ ارتقا یافت. فایل‌های لازم برای بازگشت، کلیدها و نسخهٔ قبلی در محل خصوصی محفوظ ماندند. بکاپ PostgreSQL در محیطی جدا بازیابی شد. تعداد ردیف‌های هر ۳۳ جدول، مشخصات حساب‌ها، تخصیص نودها و شمارنده‌های مصرف با لحظهٔ بکاپ یکسان بود.

فقط سرویس پنل یک بار راه‌اندازی دوباره شد. فاصلهٔ جابه‌جایی تا پاسخ سالم محلی ۳٫۲۹۴ ثانیه بود. در بازهٔ بررسی خطای ۵xx در گزارش پراکسی دیده نشد. شناسهٔ فرایندهای شبکه و پایگاه داده تغییر نکرد. صفحهٔ ورود، فایل‌های قدیمی و تازه، لینک‌های اشتراک، تفکیک کاربران بر اساس مالک و خلاصهٔ پشتیبان‌ها بررسی شدند.

بازگشت خودکار لازم نشد. تغییرات درخواست ۹۴، اتصال واقعی از یک شبکهٔ بیرونی و انتشار عمومی خارج از این استقرار هستند. [راهنمای فارسی](UI-GUIDE.fa.md#candidate-68)
