# PVN-1049 validation

- The focused API/peer regressions exercise interactive administrator access, allowed route/choice IDs, peer host pinning, compare-before-change behavior, active sessions, malformed or stale legacy status files, and connection results.
- Headless Chromium exercised four synthetic route cards on phones, tablets and desktops. Persian RTL/dark and English LTR/light both exposed status, selection and connection tests with keyboard and touch interactions. Synthetic route changes were isolated from production.
- A separate outside-in OpenVPN check completed initialization on all four installed routes using profiles assigned to a temporary certificate-based account, with no local interface or route changes. It exercised the configured default paths and the account was removed after testing. Alternates are not certified by these checks.

The application release is deployed. [Production verification](PRODUCTION-v1.0.64.md).
