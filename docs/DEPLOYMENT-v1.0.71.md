# PVNetwork v1.0.71 deployment · PVN-1059

[فارسی](#fa) · [Guide](UI-GUIDE.md#candidate-71) · [Measurements](PERFORMANCE-v1.0.71.md) · [Release notes](RELEASE-NOTES-v1.0.71.md)

The main panel accepted [f91a0d7](https://github.com/DashSaman/OV-PvNetwork/commit/f91a0d7034bd5db9f325408d29179fb7611095a0) on 2026-12-31 at 01:14:53 UTC. The prior application was v1.0.70. This is a deployment receipt for the authorised host. Public promotion remains open.

| Check | Observation |
|---|---|
| CI | All four jobs on the [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52873427499) and all four on the [pull request](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52873434031) succeeded. Each included fresh and repeated installation on three Linux images. The branch ran 819 Python tests with 84 environment skips and no failures. The offline local container ran the same count with 95 skips and no failures. |
| Build | All 52 files in a clean generic build matched the comparison build byte for byte. Lint and both dependency audits passed. The deployment-specific build passed four sign-in checks and 24 operator and reseller route visits using synthetic inputs. |
| Browser | The local checks covered nine routes, 13 languages, 234 language and viewport combinations, 108 quick-edit combinations, eight forced-colour checks and 36 cases at 400% zoom with text spacing. The traffic smoke test covered mouse, keyboard, touch, duplicate readings, scope, time units, data gaps, pause and recovery. |
| Accessibility | The final local rendered check found no failures across 272 states, 9,490 text observations and 878 control boundaries. The 228 automated accessibility scans recorded zero violations and 342 incomplete observations. Separate checks covered rendered colours, native file selection, menu expansion, keyboard input and forced colours. Browser automation cannot certify screen-reader behaviour. |
| Recovery | Extracted and compared 355 application and runtime files plus three links. The PostgreSQL snapshot was restored to a private socket using an unprivileged role. All 33 table counts, account and assignment fingerprints and usage matched. The prior release, backup and rollback command are private. The recovery procedure does not rewind current counters. |
| Deployment | Staged 82 files. Verified 144 backend and script paths and 101 frontend, public, config and subscription files. Retained all 111 existing browser assets. A single restart of the panel returned local health in 3.031 seconds after the switch. No database migration or node upgrade was performed. |
| Live checks | Both health endpoints reported 1.0.71. All configured nodes reported API timings. Four subscription choices remained visible for the checked account. Owner filtering, authenticated heartbeat handling, usage continuity, backup metadata and private API access checks passed. The public sign-in screen passed three viewport checks. The served dashboard and users assets passed hash, interaction and layout checks with the API mocked in the browser. |
| Continuity | Seven protected services, VPN processes, runtime links and configuration stayed unchanged. No 5xx among 164 proxy responses observed after the switch. The panel journal had no observed errors during acceptance. The temporary rollback timer was disarmed after acceptance. |

No VPN client profile was used in this verification. API duration and the synthetic dashboard tests do not establish client latency or throughput.

<a id="fa"></a>
## گزارش فارسی

در ۱۰ دی ۱۴۰۵ به وقت تهران، پنل اصلی از ۱.۰.۷۰ به ۱.۰.۷۱ ارتقا یافت. هشت بررسی گیت‌هاب برای کد اجرایی موفق بودند. ۳۵۵ فایل و سه پیوند بکاپ برنامه بررسی شدند. بکاپ PostgreSQL در محیطی مجزا بازیابی شد و تعداد ردیف‌های هر ۳۳ جدول، هویت حساب‌ها، تخصیص‌ها و شمارنده‌های مصرف مطابقت داشت.

تنها سرویس پنل یک بار راه‌اندازی مجدد شد. فاصلهٔ تعویض تا پاسخ سلامت ۳٫۰۳۱ ثانیه بود. هر چهار نود زمان پاسخ API را گزارش کردند. صفحهٔ اشتراک حساب بررسی‌شده هر چهار گزینه را نمایش داد. در ۱۶۴ پاسخ بررسی‌شده خطای ۵xx دیده نشد. سرویس‌های محافظت‌شده و فرایندهای VPN تغییر نکردند. بکاپ و دستور بازگشت خصوصی باقی می‌مانند.

در آزمون مرورگر، فایل‌های واقعی نسخهٔ مستقر با داده‌های ساختگی بررسی شدند. روی سرور، دسترسی نماینده، وضعیت نودها و مصرف از مسیرهای فقط‌خواندنی کنترل شدند. برای آزمون پینگ و سرعت کاربر به اتصال از دستگاه واقعی نیاز است. انتشار عمومی و تغییر دستور نصب بخشی از این استقرار نبود.
