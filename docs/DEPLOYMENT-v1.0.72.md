# PVNetwork v1.0.72 deployment · PVN-1060

[فارسی](#fa) · [Panel guide](UI-GUIDE.md#candidate-72) · [Installation](INSTALLATION.md) · [Node installation](NODE-INSTALLATION.md) · [Release notes](RELEASE-NOTES-v1.0.72.md)

The authorised main panel switched from v1.0.71 to [18a066c](https://github.com/DashSaman/OV-PvNetwork/commit/18a066c9eb17f57e86ac49ab0d35313260877be1) at 03:03:50 UTC on 2026-12-31. The live checks passed. The public release and default installer promotion remain open.

## What changed

The earlier dashboard could treat entries in the cumulative usage ledger of a native node as connected accounts. The panel now combines a fresh per-node session sample with live node status. The account count uses the union of identities, while a connection on each of two nodes contributes to both cards. An incomplete result carries a warning. A node can respond to the API while no users are online. The top badge and the count have separate positions on mobile.

## Verification

| Area | Evidence |
|---|---|
| CI | Four [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52886894345) jobs and four [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52886927814) jobs passed. Both runs reported 834 Python tests with 84 skipped. Fresh and repeat installation succeeded on Ubuntu 22.04, Ubuntu 24.04 and Debian 12 guests. Local discovery reported 834 tests with 97 skipped. An isolated suite with some overlap ran 101 administrative tests successfully. |
| Packaging | The local installation kit passed preflight on all three distributions and rejected a deliberately corrupted archive. The clean and comparison frontend builds matched across 52 output files. Lint and both frontend dependency audits passed. The private mount passed 24 route visits and four sign-in checks. |
| Interface | A mobile sweep covered all 13 languages and nine routes. The two-language responsive suite covered nine widths. Separate checks exercised node reordering, different name lengths, swap states, partial reports, user filtering and 48 More menu destinations. |
| Accessibility | Locally, 228 automated scans recorded no violations and 346 incomplete observations. Rendered checks covered 272 states, 9,648 text observations and 874 control boundaries. Eight native file controls were reviewed before and after selection. Menu focus, keyboard navigation, forced colours and text spacing at 400% were checked separately. Assistive technology on a physical device remains unverified. |
| Recovery | Before each activation the application archive was extracted and 387 selected files and three links were checked. Each database snapshot was restored to a separate PostgreSQL instance on a private socket. All 33 table counts, account and assignment fingerprints and usage counters matched. A private rollback command returns the application to v1.0.71 while preserving current data. |
| Activation | The first external browser check closed its context during a font request. The operator rolled back to v1.0.71, verified health and corrected the external test to await font loading and pending responses. The same application revision passed a delayed-font rehearsal and was deployed again with a fresh rollback point. Only the panel restarted, three times including the rollback. Final switch to local health took 3.018 seconds. |
| Live service | The 94-file candidate matched the manifest. Checks covered 144 backend and script paths, 102 frontend and related files, and preservation of 142 prior assets. Local and public health reported v1.0.72. All four nodes responded and the checked subscription still offered four choices. Reseller filtering, authenticated heartbeat handling, swap and account checks passed. One older agent omitted its session count, so session coverage was incomplete. |
| Continuity | The acceptance window contained 158 observed proxy responses with no 5xx and no panel journal errors. The service remained active with zero automatic restarts. Protected services, VPN processes, account identities, assignments and usage continuity held. Both temporary rollback timers were disarmed. |

The browser exercised the actual served assets with synthetic account data. Production account comparisons ran separately with read-only database access. No remote agent was replaced and no database migration was required. An end-to-end remote node installation on an empty VPS and a new client throughput test remain unverified.

<a id="fa"></a>
## گزارش فارسی

پنل اصلی در ۱۰ دی ۱۴۰۵ به نسخهٔ ۱.۰.۷۲ ارتقا یافت. هشت بررسی گیت‌هاب برای کد اجرایی موفق بودند. پیش از هر دو بار فعال‌سازی، بکاپ PostgreSQL در محیط جداگانه بازیابی شد و هر ۳۳ جدول، هویت حساب‌ها، تخصیص‌ها و شمارنده‌های مصرف تطبیق داشتند.

در نوبت اول، مرورگر آزمایش پیش از پایان دریافت یک فونت بسته شد. پنل به ۷۱ برگشت و سلامت آن تأیید شد. آزمون اصلاح‌شده با تأخیر عمدی بارگذاری فونت هم موفق بود. همان کد با بکاپ تازه مستقر شد. فقط سرویس پنل، با احتساب بازگشت، در مجموع سه بار راه‌اندازی مجدد شد. در نوبت نهایی، پاسخ سلامت پس از ۳٫۰۱۸ ثانیه دریافت شد. در ۱۵۸ پاسخ بررسی‌شده خطای ۵xx دیده نشد.

هر چهار نود پاسخ دادند. یک نود قدیمی تعداد نشست را گزارش نمی‌کند. داشبورد ناقص بودن این آمار را نشان می‌دهد. شمارش حساب‌ها جداگانه انجام می‌شود. دسترسی نماینده، وضعیت حافظه، چهار گزینهٔ اشتراک و منوی بیشتر بررسی شدند. دادهٔ مرورگر نمایشی بود و حساب‌های واقعی با دسترسی فقط‌خواندنی کنترل شدند. نصب روی نود خالی واقعی و آزمون سرعت از سمت کاربر انجام نشد. انتشار عمومی و تغییر نصب‌کنندهٔ پیش‌فرض همچنان جداست.
