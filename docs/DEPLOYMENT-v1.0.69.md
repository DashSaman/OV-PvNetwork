# PVNetwork v1.0.69 deployment · PVN-1057

[فارسی](#fa) · [Change notes](RELEASE-NOTES-v1.0.69.md) · [Monitoring guide](UI-GUIDE.md#candidate-68)

On 2026-12-30 UTC the authorized main server received [9c798dc](https://github.com/DashSaman/OV-PvNetwork/commit/9c798dcbc60714851ede3be5b75175cba5b15561). Both the [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52850876488) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52850882395) passed validation and installation on three Linux images. The panel and the native agent on this host were upgraded separately. Other hosts and the published installer remain unchanged.

| Step | Evidence |
|---|---|
| Recovery | Restored the PostgreSQL dump in a separate socket-only cluster as an unprivileged user. Row counts for all 33 tables, identity and assignment hashes and usage matched. Extracted and compared 218 runtime files and three links. Verified separate native runtime and data archives and reopened the restored SQLite ledger. |
| Panel | Compared the staged source, retained all prior browser assets, and checked that the generated native bundle matched the tested archive byte for byte. The panel switched from v1.0.68 and returned local health after 3.618 seconds. |
| Agent | Checked the frozen dependency build offline. The existing lifecycle ran a private authenticated TLS canary and upgraded the local agent from v1.0.61. Preparation, canary, switch and readiness together took 7.239 seconds. This includes work while the previous agent was still running. All prior counters remained present and nondecreasing. |
| Acceptance | The public login form passed Persian and English layout and keyboard checks at phone, tablet and desktop widths. Private APIs denied anonymous requests. Subscription links, owner scoping, backup summaries, usage arithmetic and authenticated batch replies matched expectations. Unknown synthetic names created no sessions. |
| Continuity | No HTTP 5xx among 72 observed proxy responses. Neither service logged a startup failure or traceback. The VPN, proxy, database, collector and tunnels kept their process identities. Both temporary fallback timers were disarmed after acceptance. Separate rollback commands and backups remain private. Neither rollback rewinds current usage. |

## Isolated measurements

Two runs per version used the same Python 3.12 environment, 10,000 synthetic history rows, 100 changing connections, three warmups and 31 timed samples. The two median times per sampling tick were 10.492 and 12.003 ms on v1.0.68 and 6.433 and 6.448 ms on v1.0.69. Final totals matched. A separate 1,000-session callback test counted 11 requests including the snapshot, down from 1,001. These measurements do not measure VPN throughput. No external client connection to a live user profile was attempted. The optional Go comparison remains offline.

<a id="fa"></a>
## گزارش فارسی

در ۱۰ دی ۱۴۰۵ به وقت تهران، پنل و عامل بومی روی سرور اصلی جداگانه به نسخهٔ ۱.۰.۶۹ ارتقا یافتند. همهٔ هشت بررسی گیت‌هاب موفق بودند. بکاپ PostgreSQL در محیطی جدا بازیابی شد و تعداد ردیف‌های هر ۳۳ جدول، مشخصات حساب‌ها، تخصیص نودها و مصرف مطابقت داشت. بازیابی فایل‌های برنامه و دفتر مصرف نود هم جداگانه بررسی شد.

پنل پس از ۳٫۶۱۸ ثانیه به بررسی سلامت پاسخ داد. آماده‌سازی، آزمون خصوصی TLS و تعویض عامل در مجموع ۷٫۲۳۹ ثانیه طول کشید. فرایندهای VPN و تونل‌ها تغییر نکردند. در ۷۲ پاسخ بررسی‌شده خطای ۵xx دیده نشد. صفحهٔ ورود، لینک‌های اشتراک، دسترسی نماینده‌ها، ثبت مصرف و درخواست گروهی عامل بررسی شدند. بکاپ و دستور بازگشت هر سرویس جداگانه در محل خصوصی محفوظ است.

در آزمون محلی با ۱۰۰ اتصال ساختگی و ۱۰ هزار ردیف سابقه، میانهٔ زمان نمونه‌برداری از ۱۰٫۵ تا ۱۲ میلی‌ثانیه به حدود ۶٫۴ میلی‌ثانیه رسید و شمارنده‌ها یکسان ماندند. سرعت اینترنت کاربران اندازه‌گیری نشد. نودهای دیگر و دستور نصب عمومی تغییر نکردند.
