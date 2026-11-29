# PVN-1050 production verification

Source `bff6a3c2142a31dd8a24cffd675ef3e35b8fe299` was used for the helper-only rollout. The application process continues to serve v1.0.64. The installed Router profile helper has SHA-256 `49e6ae3ff97ceba093bef3ed2a7677d54c3b1c3f2b4125847a1e46931b6aa20f`.

## English

- A separate TCP ingress and an opt-in Router listener serve the Finland node. The entry and backend use the same port. The separate relay uses Hysteria2 SL2. Credentials are issued per user from Users → Router / MikroTik. Import the `.router.ovpn` file with the issued username and password, and enable default routing only where desired. [RouterOS import reference](https://manual.mikrotik.com/docs/cli-reference/interface/ovpn-client/import-ovpn-configuration/).
- An outside-in OpenVPN check accepted the generated password and rejected a wrong password. A real RouterOS 7.23.2 client imported the generated file, acquired a VPN IPv4 address and pinged the VPN gateway. An internet destination replied to two of three probes through a dedicated temporary routing table. The router and WAN address translation counters both advanced. The test account, private files, temporary client, certificates and routes were removed.
- The live user dialog was checked in English at desktop width and Persian at mobile width. Finland appeared as an eligible node and the credential issuance control was available. Local and public health returned HTTP 200. The panel's recent log window had no 5xx responses or tracebacks.
- Four existing subscription profiles compared byte-for-byte. Main gateway and primary VPN processes, the existing gateway configuration, default routes and previous firewall rules matched their pre-change values. The new relay and listener were verified enabled and active. A fresh database backup was restored in isolation and its 33-table inventory was checked. Rollback material remains private.
- The other nodes' Router/password listener was left disabled. The same tunnel selector recommendations apply to the ordinary per-node VPN profiles. [Carrier comparison](OPENVPN-CARRIER-CHECK-2026-11-29.md).

## فارسی

- برای فنلاند ورودی TCP جداگانه روی مسیر Hysteria2 SL2 برقرار است. از بخش کاربران و گزینهٔ Router / MikroTik نام کاربری و رمز بسازید. فایل `.router.ovpn` را همراه همان اطلاعات در RouterOS وارد کنید. مسیر پیش‌فرض فقط با انتخاب مدیر دستگاه تغییر می‌کند.
- تست بیرونی رمز درست را پذیرفت و رمز اشتباه را رد کرد. RouterOS نسخهٔ ۷٫۲۳٫۲ فایل تولیدشده را وارد کرد و IP تونل گرفت. هم درگاه VPN و هم یک مقصد اینترنتی از داخل تونل به پینگ پاسخ دادند. حساب و فایل‌ها، گواهی‌ها، رابط و مسیرهای موقت پس از تست پاک شدند.
- پنجرهٔ صدور اعتبارنامه در عرض موبایل برای فارسی و در عرض دسکتاپ برای انگلیسی بررسی شد. سلامت پنل از داخل سرور و از اینترنت پاسخ موفق داد.
- چهار پروفایل موجود یکسان بودند. پردازه‌های اصلی و قوانین و مسیرهای قبلی نیز با وضعیت ثبت‌شده تطبیق داشتند. نسخهٔ پشتیبان پایگاه داده با بازیابی آزمایشی ۳۳ جدول بررسی شد. [مقایسهٔ مسیرها](OPENVPN-CARRIER-CHECK-2026-11-29.md).

The exact push and pull-request CI suites passed. [Immutable release](https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.65).

The exact push and pull-request CI suites passed. Public amd64 and arm64 installation checks passed all six guests. [Immutable release](https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.65).
