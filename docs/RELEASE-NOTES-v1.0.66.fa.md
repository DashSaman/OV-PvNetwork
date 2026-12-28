# PVNetwork v1.0.66 — PVN-1054

هنگام نصب Python 3، دستورات مدیریت بسته‌ها ورودی جدا دارند. نصب‌کننده مجوز مسیر عمومی تأیید دامنه را به‌صورت صریح تعیین می‌کند. مسیر اصلی سایت بعد از آماده شدن پنل به مسیر ورود تنظیم‌شده هدایت می‌شود. در زمان صدور گواهی فقط درخواست تأیید دامنه پاسخ می‌گیرد.

[Validation](VALIDATION-v1.0.66.md)

[آموزش تصویری نصب روی سرور خالی](LAB-INSTALL.fa.md#https) · [گزارش آزمون](VALIDATION-v1.0.66.md)

```bash
curl -fsSL https://raw.githubusercontent.com/DashSaman/OV-PvNetwork/v1.0.66/install.sh | sudo bash -s -- --domain panel.example.com --email operator@example.com
```
