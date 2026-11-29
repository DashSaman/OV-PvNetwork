# Panel login redirect behind a shared HTTPS listener

## 29 November 2026

Opening the public panel host at `/` failed before the login form loaded. The Nginx TLS virtual host listens on a private port behind a shared stream listener. Its exact `/` handler returned a local path, which Nginx converted to an absolute `Location` using that private port. The public login route itself was healthy.

The live fix sets `absolute_redirect off;` inside the existing exact-root `location = /` block. The temporary redirect now returns the existing panel path as a relative `Location`, keeping the browser on the current HTTPS origin. The HTTP-to-HTTPS redirect and other path handlers retain their settings. The panel application remains on its current version. [Nginx `absolute_redirect` documentation](https://nginx.org/en/docs/http/ngx_http_core_module.html#absolute_redirect).

The pre-change virtual host was backed up. Nginx configuration passed `nginx -t` and was reloaded gracefully. The Nginx master, panel and primary OpenVPN process identities and monitored listener ports matched their pre-change values. The public check exercises the root redirect, direct login and health endpoints. A clean Chromium visit verifies that the login form renders after following the root redirect and when opening the login URL directly.

## فارسی

آدرس اصلی پنل به‌دلیل ریدایرکت Nginx به پورت داخلی، فرم ورود را باز نمی‌کرد. ریدایرکت فقط برای مسیر `/` به آدرس نسبی تغییر کرد تا مرورگر روی همان نشانی HTTPS عمومی بماند. پیش از تغییر از تنظیمات نسخهٔ پشتیبان گرفته شد و Nginx پس از تأیید تنظیمات بازخوانی شد. فرم ورود از آدرس اصلی و لینک مستقیم در مرورگر بررسی شد.
