# Performance checks · PVN-1059

[فارسی](#fa) · [Interface notes](RELEASE-NOTES-v1.0.71.md)

## Dashboard v1.0.70 to v1.0.71

We loaded each production build in a fresh headless Chromium context at 1440 × 900 in Persian dark mode. Both builds received the same two-node fixture. Each run warmed up with 30 updates and measured the next 60, waiting two animation frames between samples. Four runs per build were interleaved in the order A B B A A B B A. Timings are medians of Chromium performance counters. The test deliberately accelerated the clock and requests. Live polling is still once per second while visible and can be paused.

| Measure | v1.0.70 | v1.0.71 | Reduction |
|---|---:|---:|---:|
| Dashboard JS requested, uncompressed bytes | 884,724 | 512,484 | 42.1% |
| Same files compressed individually using gzip level 6, bytes | 278,118 | 169,741 | 39.0% |
| Script time across 60 updates, ms | 763.16 | 110.86 | 85.5% |
| Main-thread task time across 60 updates, ms | 1,038.53 | 330.93 | 68.1% |
| JS heap after explicit collection, bytes | 10,086,860 | 4,618,732 | 54.2% |

The shared entry script and preloads increased from 156,580 to 156,742 gzip bytes. The savings come from the dashboard's lazy assets. Heap covers JavaScript objects only. It excludes other browser memory, graphics buffers and server memory. Script time is part of main-thread task time. These percentages must not be added together. The chart uses the collector timestamp. API response time measures the status call the panel already makes.

## Native usage collection v1.0.68 to v1.0.69

The isolated Python 3.12 processes used a synthetic SQLite ledger with 10,000 rows. Each version ran four times per workload in alternating order. Each process warmed up three times and then sampled 61 changing status files. Reported values are medians of the four per-run medians. CPU time is measured inside the sampling call. Resident memory is measured after each call, before reading the final aggregate. Final per-user usage and the sum of both directions matched in each pair.

| Connections | CPU ms per sample, 68 → 69 | CPU reduction | Resident KiB, 68 → 69 | RSS reduction |
|---:|---:|---:|---:|---:|
| 100 | 6.704 → 2.330 | 65.2% | 50,754 → 42,740 | 15.8% |
| 1,000 | 32.243 → 19.307 | 40.1% | 44,114 → 42,150 | 4.5% |

[The earlier 31-sample test](DEPLOYMENT-v1.0.69.md) measured elapsed time on a different run. It also checked the separate heartbeat protocol. In that test a snapshot and 1,000 individual requests became one snapshot and ten batches of 100. Only compatible agents take that path. No new Go or Rust service was deployed. These checks do not establish a change in VPN ping, packet loss or throughput.

<a id="fa"></a>
## نتیجهٔ فارسی

**داشبورد ۷۱ در مقایسه با ۷۰** در چهار اجرای جدا برای هر نسخه، دو نود ساختگی و ۶۰ به‌روزرسانی یکسان در مرورگر Chromium آزمایش شد. میانهٔ زمان اجرای جاوااسکریپت از ۷۶۳ به ۱۱۱ میلی‌ثانیه و زمان کل کار رشتهٔ اصلی از ۱۰۳۹ به ۳۳۱ میلی‌ثانیه رسید. مصرف حافظهٔ اشیای جاوااسکریپت بعد از جمع‌آوری حافظهٔ بلااستفاده ۵۴٫۲٪ کمتر شد. برای کل داشبورد ۳۹٪ جاوااسکریپت فشردهٔ کمتری لازم بود. بخش مشترک ورود ۱۶۲ بایت فشرده بزرگ‌تر شد.

**ثبت مصرف نود بومی در ۶۹ در مقایسه با ۶۸** با ۱۰ هزار ردیف سابقه و ۱۰۰ اتصال، زمان CPU هر نمونه ۶۵٫۲٪ و حافظهٔ فرایند ۱۵٫۸٪ کمتر شد. با ۱۰۰۰ اتصال، کاهش به‌ترتیب ۴۰٫۱٪ و ۴٫۵٪ بود. جمع مصرف و تفکیک دریافت و ارسال یکسان ماند. این اندازه‌گیری‌ها مربوط به فرایند آزمایشی‌اند و به کل سرور یا سرعت اینترنت کاربران تعمیم داده نمی‌شوند. برای پینگ و افت بسته باید مسیر واقعی کاربر متصل به VPN را سنجید.
