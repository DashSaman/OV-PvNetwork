## v1.0.71 candidate — PVN-1059

- Show real network history alongside panel CPU, RAM and disk. Inspect a point, select 30, 60 or 90 seconds, or pause and resume updates. Leave breaks for missed samples.
- Measure node status response time without sending another request. Retain the identity assigned by the controller.
- Replace the chart dependency with accessible SVG, refresh both panel themes and use compact cards on phones. The database, VPN services and published installer stay unchanged.
- [English notes](docs/RELEASE-NOTES-v1.0.71.md) · [تغییرات فارسی](docs/RELEASE-NOTES-v1.0.71.fa.md) · [Measurements](docs/PERFORMANCE-v1.0.71.md)

## v1.0.70 candidate — PVN-1058

- Apply the PVNetwork gold shield palette to sign-in, navigation, dashboards, tables and dialogs. Bundle the fonts locally and load the interactive crest only on eligible sign-in screens.
- Distinguish stale traffic from live readings. Separate destructive actions, translate operation totals and keep units readable in both directions.
- Keep profile downloads disabled while node choices are unavailable. Preserve quick edits across equivalent node lists and improve keyboard focus in both themes.
- [English notes and previews](docs/RELEASE-NOTES-v1.0.70.md) · [یادداشت و تصاویر فارسی](docs/RELEASE-NOTES-v1.0.70.fa.md)

## v1.0.69 candidate — PVN-1057

- Separate durable sampling from usage reporting. Share overlapping reports, batch disconnect events and skip unchanged SQLite counters.
- Refresh existing native leases in authenticated groups of up to 100. Preserve per-user recovery, assignment checks, device limits, snapshot grace and legacy callbacks. Avoid PostgreSQL index locks on normal session requests.
- Add an isolated Go reader comparison. It is excluded from production node bundles. [English](docs/RELEASE-NOTES-v1.0.69.md) · [فارسی](docs/RELEASE-NOTES-v1.0.69.fa.md)

## v1.0.68 candidate — PVN-1056

- The owner-authorized panel deployment passed [recovery and live checks](docs/DEPLOYMENT-v1.0.68.md). The public installer remains pinned to v1.0.67.
- Load routes and secondary languages on demand. Share concurrent dashboard samples, keep the last user list during interruptions and write history in a single database operation.
- Improve two-factor sign-in and audit consistency. Separate backup retention from access controls, keep listing read-only and verify all backup payloads on export. [English](docs/RELEASE-NOTES-v1.0.68.md) / [فارسی](docs/RELEASE-NOTES-v1.0.68.fa.md)

## v1.0.67 candidate - PVN-1055

- Light mode now pairs headings, counters, filters, table rows and account fields with light surfaces and dark text. Switch themes in Users and open Add user to compare. Screenshots use sample data. [English](docs/RELEASE-NOTES-v1.0.67.md) / [FA](docs/RELEASE-NOTES-v1.0.67.fa.md).

## v1.0.66 candidate — PVN-1054

- Protect a piped bootstrap while installing Python 3, set the ACME webroot mode explicitly and direct the exact site root to the selected panel path. [English](docs/RELEASE-NOTES-v1.0.66.md) · [فارسی](docs/RELEASE-NOTES-v1.0.66.fa.md)

## v1.0.65 candidate — PVN-1050

- Give the isolated Router/OpenVPN profile exporter an optional public host. [English notes](docs/RELEASE-NOTES-v1.0.65.md) · [یادداشت فارسی](docs/RELEASE-NOTES-v1.0.65.fa.md).

## v1.0.64 candidate — PVN-1049

- Add OpenVPN route status, outside-in connection checks and runtime selection with a live-session guard. [English notes](docs/RELEASE-NOTES-v1.0.64.md) · [یادداشت فارسی](docs/RELEASE-NOTES-v1.0.64.fa.md).

## v1.0.63 candidate — PVN-1048

- Fix bulk user status and usage baseline handling. Stage and verify destination OpenVPN profiles before transfer or rebalance and defer moves with a live session at the source.
- Stop OpenVPN profile issuance for ineligible subscriptions while keeping the existing subscription URL and valid account profiles.
- Restore the subscription logo with a same-origin image endpoint.
- Show per-account results in the Operations Center. [English notes](docs/RELEASE-NOTES-v1.0.63.md) · [یادداشت فارسی](docs/RELEASE-NOTES-v1.0.63.fa.md).

## v1.0.62 verified scoped helper and public QA — PVN-1047

- Apply administrator retention in the real native timer/CLI backup path, preserving pins/recovery references and at least three intact verified checkpoints; zero keeps pruning disabled.
- Recover stale journal-owned backup rehearsal databases without FORCE, and expire known failed payloads only after recovery. Preserve unknown contents, symlinks, customer state and active services.
- فارسی: نگهداری در مسیر واقعی بکاپ خودکار اجرا می‌شود؛ دیتابیس آزمایشی قطع‌شده با ژورنال معتبر و بدون قطع اجباری اتصال جمع می‌شود. [Tests and operational scope](docs/VALIDATION-v1.0.62.md).

- Preserve the selected restore source and damaged checkpoints; report maintenance warnings separately from a verified backup. Source certifi/follow-redirects locks clear inherited audit blockers. [Scoped activation and rollback evidence](docs/PRODUCTION-v1.0.62.md): two actual installed-entrypoint backups, customer/configuration/PID preservation and zero service restarts; application stays60.

## v1.0.61 candidate — PVN-1045

- Pass request/name/context explicitly to the subscription TemplateResponse API; preserve template context, assignment/download authorization, offline behavior and HTML escaping.
- Actual ASGI-route red/green regression: six tests exercise healthy, missing, no-node, unavailable, disabled/draining/maintenance and denied-download states with synthetic SQLite/external-node boundaries. [Evidence](docs/VALIDATION-v1.0.61.md).
- فارسی: سازگاری قالب اشتراک در مسیر واقعی اصلاح می‌شود؛ امنیت60 حفظ شده و استقرار پس از CI، فایل عمومی و بکاپ قابل‌بازیابی انجام خواهد شد.

## v1.0.60 candidate — PVN-1046

- Require aiohttp>=3.14.4,<4 and replace locked3.14.3 with3.14.4. Keep pywebpush and its guarded synchronous requests transport unchanged; no database or node-configuration change.
- Original audit reports three advisory entries in3.14.3. Fresh corrected audit, legitimate Web Push encryption/transport controls, full CI/public artifact and backed-up deployment results are recorded in [validation](docs/VALIDATION-v1.0.60.md).
- فارسی: حداقل aiohttp به نسخهٔ اصلاح‌شدهٔ3.14.4 ارتقا می‌یابد؛ مسیر امن Web Push حفظ می‌شود. تست، CI و استقرار مجاز باید پیش از اعلام تکمیل ثبت شوند.

## v1.0.59 verified public QA and authorized Production — PVN-1044

- Subsequent documentation CI dependency audit is blocked by [PVN-1046](docs/incidents/2026-10-19-dependency-audit-aiohttp.md); no dependency remediation or current clean audit is claimed in immutable59.

- Show readable structured node errors and translated field labels in automatic deployment and manual registration; exclude raw validation input/context. Preserve string/fallback messages, SSH trust, secret clearing and native dialog focus/retry.
- Exact-source/tag CI, anonymous artifacts, all six public x86/ARM fresh/repeat guests, recoverable native backup/canary/rollback readiness and four actual deployed EN/FA validation cases PASS. Complete customer identities and protected services are preserved; sampled panel maintenance 136.78 seconds.
- [Validation](docs/VALIDATION-v1.0.59.md), [Production evidence](docs/PRODUCTION-v1.0.59.md), [English illustrated guide](docs/NODE-VALIDATION-v1.0.59.md), [فارسی](docs/NODE-VALIDATION-v1.0.59.fa.md). Broader Stable limits remain open.
- فارسی: نمایش `[object Object]` نصب نود با پیام خوانای هر فیلد اصلاح و روی پنل مجاز مستقر شد؛ CI، فایل عمومی، شش مهمان، بکاپ قابل‌بازیابی، rollback و بررسی واقعی رابط پاس شدند. اطلاعات کاربران و سرویس‌های محافظت‌شده حفظ شدند؛ Stable 37 تغییر نکرد.

## v1.0.58 verified public QA — PVN-1042: Rendered accessibility and deployment results

- Continue manual contrast work across themes, actual scroll positions, populated tables and gradients; name node-weight controls and distinguish chart series.
- Keep deployment running/error/success states inside the existing native modal, expose log/progress/error semantics, restore keyboard focus and clear SSH secrets on rejected submissions. Preserve strict SSH host verification.
- [Actual evidence and remaining gates](docs/VALIDATION-v1.0.58.md), [English illustrated guide](docs/MANUAL-ACCESSIBILITY-v1.0.58.md), [راهنمای تصویری فارسی](docs/MANUAL-ACCESSIBILITY-v1.0.58.fa.md). Exact-source CI, anonymous assets and six official public x86/ARM fresh/repeat guests PASS. Owner-authorized exact-artifact panel activation, native backup/canary/rollback-readiness and scoped live form checks PASS. [Production evidence and inherited message limitation](docs/PRODUCTION-v1.0.58.md). Remaining manual/infrastructure gates stay open; no Stable promotion.
- فارسی: کنتراست، ورودی وزن نود و پنجرهٔ نتیجهٔ نصب اصلاح شدند؛ CI دقیق، دانلود عمومی و نصب هر شش مهمان پاس شدند. فعال‌سازی پنل مجاز و بررسی محدود فرم واقعی تأیید شدند؛ شرط‌های دستی، زیرساخت و محدودیت قدیمی پیام خطا جدا ثبت هستند.

## v1.0.57 verified QA — PVN-1041: Keyboard accessibility

- Native dialog focus/containment/Escape/return across existing admin flows and subscription QR; keyboard row/mobile menus; labels, primary headings/skip link, alerts and scroll-region focus.
- Restore visible focus and effective reduced-motion preferences; improve light-theme secondary text and mobile navigation contrast. Add real-route axe and keyboard regression gates with synthetic data and explicit manual-review results.
- Exact-source CI, anonymous assets,228 axe scans and six public x86/ARM native fresh/repeat guests PASS. Broader manual/ACME/external-VPS/Production gates remain explicit; no live service mutation. [Validation](docs/VALIDATION-v1.0.57.md), [English guide](docs/ACCESSIBILITY.md), [راهنمای فارسی](docs/ACCESSIBILITY.fa.md).
- فارسی: دسترسی کیبورد، فوکوس پنجره‌ها، برچسب‌ها، کاهش حرکت و کنتراست اصلاح شدند؛ تست‌ها و محدودیت‌ها جدا ثبت می‌شوند.

## v1.0.56 verified QA — PVN-1040: Safe automatic certificate activation

- Fresh HTTPS installation persists a successful-renewal Certbot hook: validate Nginx configuration, then gracefully reload only Nginx. No forced renewal, panel/VPN restart or rewrite of existing certificate lineages.
- Missing-hook contract reproduced before the fix. Exact CI733 tests/80 explicit skips, all4 TLS fixtures on6 public x86/ARM native guests, and anonymous artifact SHA verification PASS. Public ACME/external-VPS tests remain NOT TESTED. [Scope and upgrade limits](docs/RELEASE-NOTES-v1.0.56.md).
- فارسی: نصب تازه پس از تمدید موفق گواهی، تنظیمات Nginx را بررسی و فقط همان سرویس را reload می‌کند؛ پیکربندی گواهی‌های قدیمی و سرویس‌های زنده تغییر نکرده‌اند.

## v1.0.55 verified QA — PVN-1039: Live diagnostic log backup policy

- Exclude only panel `data/app.log` from native restorable runtime/source snapshots. Active diagnostic writes no longer invalidate an otherwise consistent database/key snapshot. The original log remains on the host; this backup is not a log archive.
- Keep all key/trust files and unknown `.log` files in the existing consistency checks. A key or unknown state-file change still refuses verification.
- Actual Linux red/green regression and all exact CI/artifact/public-bootstrap/native backup/canary gates passed. Owner-authorized limited panel update activated1.0.55 with local/public health, cached-profile download and installed EN/FA CLI verified; all identities, env/key/VPN configs and co-hosted MainPIDs preserved. Sampled panel maintenance267.99seconds. [Validation](docs/VALIDATION-v1.0.55.md); broader stable/mission gates remain explicit.
- فارسی: نوشتن هم‌زمان لاگ تشخیصی دیگر بکاپ معتبر را متوقف نمی‌کند؛ کنترل ثبات کلیدها و فایل‌های دیگر حفظ شده است. لاگ روی میزبان باقی می‌ماند.

## v1.0.54 candidate — PVN-1038: Default profile node identity

- Match initial profile-download selection to the string node ID used by options and the existing scoped download handler.
- Reproduce the real built-preview failure: visible default node, zero outbound profile requests and "Selected node not found."
- Add real browser default/explicit download and empty/failed-list regressions in English/Persian, both themes and supported width/native-zoom matrices.
- v1.0.53 official public bootstrap passed Ubuntu 22.04/24.04 and Debian 12; this core workflow correction keeps it QA. Final v1.0.54 CI/artifact/public bootstrap and authorized Production remain gated.

## v1.0.53 candidate — PVN-1037: Verified existing credential alias

- Recognize only the fixed canonical-to-legacy PVNetwork credential-key link after strict root/permission/ancestor checks.
- Archive regular key bytes under the existing logical v2 name; restore the verified target atomically while preserving the existing link.
- Reject arbitrary, broken, redirected, permissive or non-root aliases; recheck identity before replacing the target.
- Add ten real root POSIX fixtures, including actual Fernet decrypt/restore; exact CI/backup/canary and publication/Production gates remain pending.

## v1.0.52 candidate — PVN-1036: Portable release line endings

- Explicit LF text export policy; binary image/archive/font assets remain byte-identical.
- Reproduce actual Windows-style Git archive conversion, preserve executable bits and execute exported entry points in Linux Bash.
- Four archive regressions and twelve related Linux contracts passed; final exact artifact/native/CI/publication and authorized Production gates remain open.
- UI is unchanged from v1.0.51; its current synthetic captures remain applicable.

## v1.0.51 candidate — PVN-1035: Theme-aware form contrast

- Pair form value text with an opaque surface from the same theme, including focus and select options.
- Give light/dark placeholders explicit readable colors; preserve dimensions and form behavior.
- Old build reproduced 1.13–2.16 contrast bounds; new rendered matrix passed 108 EN/FA/theme/width/native-zoom cases and 7,128 control observations at a 4.5:1 floor.
- Focused 20 Linux contracts passed; final CI/artifact/publication and authorized Production gates remain open.

## v1.0.50 candidate — PVN-1034: Inert subscription QR data

- Move node labels/URLs out of inline JavaScript into escaped data attributes.
- Preserve QR payload, mouse/keyboard operation and download navigation suppression.
- Real Jinja/browser attack regression: 24 cases passed; full Linux 712 tests, 706 passes/six PostgreSQL skips.
- Preserve 13 languages; a 6,318-view layout sweep passed on the preceding frontend and the 108-case quick-edit sweep passed on this build. Add its manual reproducer and current synthetic Demo captures.
- Final exact CI/artifact, publication and authorized Production gates remain open.

## v1.0.49 candidate — PVN-1033: Downloaded profile endpoint

- Remove stale remote/protocol directives before returning the current endpoint.
- Preserve inline identity, private download headers and invalid-profile retry.
- Real handler regression and full Linux suite passed; final CI/release gates open.

## v1.0.48 candidate — PVN-1032: SQLite domain ingestion

- Fix the real collector ingest failure on supported SQLite installations.
- Preserve existing schemas/IDs, atomic hit aggregation and PostgreSQL behavior.
- Add real database, concurrent writer, maximum payload and rollback regressions.
- Candidate publication and authorized Production gates remain open.

## v1.0.47 candidate — PVN-1031: Responsive editor and header

- One stable quick-edit form outside table scrolling; drafts survive breakpoint changes.
- Narrow header rows, touch-sized controls, accessible logout and bundled logo assets.
- Native Chromium zoom regression, keyboard/mouse saves and synthetic EN/FA screenshots.
- Remains a candidate with final CI, full mission, publication and Production gates open.

## v1.0.46 candidate — PVN-1030: Tenant and push boundaries

- Scope every reseller presence/dashboard UUID map, including cached responses.
- Read-only user GET/session diagnostics; reset uses explicit POST with write scope.
- Shared approved-origin, public-IP-pinned TLS push transport with redirects/proxies disabled.
- One test route, atomic per-user hourly budget and bounded delivery outside the event loop.
- SQLite/PostgreSQL, real ASGI, encrypted push/VAPID and Web regression coverage; final release and Production gates remain open.

## v1.0.45 candidate — PVN-1029: Bilingual operational CLI

- 25 EN/FA operations, scoped services/node reconciliation, bounded read-only diagnostics and private structured support exports; hidden credentials, dry-run, confirmation and stable exit codes.
- Existing native lifecycle engines retained; CLI resources installed with recovery entry points. Managed TLS renewal selects only the panel certificate.
- Web node-reconciliation progress and internal panel-port settings, staged canary/proxy verification, exact rollback and interrupted settings recovery.
- Candidate only. Final integration/CI, full mission, immutable public assets and owner-authorized Production gates remain open.

## v1.0.44 candidate — PVN-1028: Private node archive Web workflow

- Main-admin backup, download, upload, compatible restore and interrupted-restore recovery over existing pinned SSH password/key authentication.
- Node edits preserve an omitted/blank stored private key instead of requiring its export/re-entry; canonical and legacy tunnel-address fields remain compatible.
- Refuse renaming a node whose name is embedded in customer/session identities; empty nodes remain renameable and existing clients are preserved.
- Fixed root-private stream helpers, bounded transfers and SHA256 receipts; no caller filesystem paths or SSH credentials in persisted jobs.
- Private one-hour controller copies bind to the registered node identity; bounded storage, guarded cleanup and explicit offline/downtime/start choices. EN/FA modal supports progress, retry, keyboard/touch and nine widths.
- Actual owned native SSH backup/download/upload/compatible restore preserved OpenVPN PID/configuration/secrets and monotonic accounting. Exact final-source CI, full mission and Production/public release gates remain open.

## v1.0.43 candidate — PVN-1027: Independent HTTPS node source

- Self-contained manifest/checksum source bundle, pinned SSH and frozen private agent tools; no dependency on an installed controller-local node or unverified remote setup script.
- Authenticated HTTPS, issuing-controller callback proof, durable CA/credential digests and preserved legacy compatibility. Registration failure rolls back only owned provisioning; public job validation errors exclude secret input values.
- Integer multi-session accounting with durable reconnect/final-disconnect samples; periodic device leases and identity-safe management commands. Identical settings do not restart OpenVPN.
- Staged agent-only upgrades, durable recovery and retained code rollback; prospective fixtures survived injected failures/SIGKILL while preserving active VPN. Callback redirects/environment proxies and runtime-file bundle collection are refused.
- Real corrected demo TLS/TUN/upload/download, controller accounting, targeted disable, duplicate-device denial and direct Internet HTTPS evidence recorded in `docs/NODE-CANDIDATE.md`. Exact final source matrix, adoption, agent management, UI/CLI, authorized Production and publication gates remain open.

## v1.0.42 candidate — PVN-1026: Verified native lifecycle

- Native SQLite/PostgreSQL snapshots with actual restore and row/file checksums; owned encryption/trust files included and transaction backups pinned.
- Isolated frozen build, compatible-schema clone canary, atomic release pointer, retained code/live data and durable update/restore/rollback recovery.
- Existing v1 PostgreSQL uploads use the staged native restore engine; missing old-format crypto keys are explicitly outside that format.
- Real local systemd and native database evidence recorded in `docs/LIFECYCLE-CANDIDATE.md`; candidate CI, authorized Production and publication gates remain open.

## v1.0.40 candidate — PVN-1024: Bounded configuration-aware self-healing

- Targeted, independently tested patch; publication/deployment evidence remains governed by the active ledger.
- No database migration, certificate or VPN configuration changes.

## v1.0.39 candidate — PVN-1022: Alphanumeric migration smoke validation

- Targeted, independently tested patch; publication/deployment evidence remains governed by the active ledger.
- No database migration, certificate or VPN configuration changes.

## v1.0.38 candidate — PVN-1023: Frontend dependency security refresh

- Targeted, independently tested patch; publication/deployment evidence remains governed by the active ledger.
- No database migration, certificate or VPN configuration changes.

## v1.0.35 — PVN-1019 presence rate-dict hotfix

- /users/presence was returning 500 since the split-rate change: the endpoint still coerced each rate to float while the payload had become {down, up, total} dicts — the very reason live speeds stopped appearing in the panel. Rates now pass through as dicts with a type guard; verified live (all presence requests 200 after deploy).

## v1.0.34 — PVN-1018 stable speed column + chart units + daily renewal digest

- The Users table gains a dedicated Speed (↓/↑) column — always visible for online users (0 Kbps when idle instead of a chip appearing and disappearing), cyan download / amber upload, stacked on phones; the inline name chip was removed.
- Fixed an 8× unit error in the live charts: node rates are bytes/s while the recharts axes format bits/s, so the dashboard total could read ~300 Mbps while the chart plotted ~26. Both the dashboard area chart and the node sparklines now convert bytes→bits.
- Renewal Telegram alerts are now a single consolidated digest per 24 hours (all active expiry/traffic reminders in one message, timestamp persisted in monitor state) instead of separate messages.

## v1.0.33 — PVN-1017 split ↓/↑ per-user speeds + per-node sparklines

- Each online user now shows separate live download and upload speeds beside their name (↓ cyan / ↑ amber chips) instead of a combined figure: nodes report per-client rx and tx through an idempotent additive patch (combined totals untouched for quota accounting), and /users/presence returns down/up/total per uuid.
- Every dashboard node card gains a live recharts sparkline of that node's download history (rolling window, hover tooltip, per-node accent color) in the shared lazy chart chunk.
- The subscription-page renewal permission popup now appears at most once a week instead of daily.

## v1.0.32 — PVN-1016 live per-user speed + professional charts

- The Users table now shows each connected user's live traffic rate (⚡ x.x Mbps) right beside their username, updated every presence poll — computed on the panel from per-CN cumulative usage deltas across all nodes and exposed through /users/presence (rates_bps_by_uuid). Offline or idle users show no chip.
- The dashboard live traffic chart was rebuilt with recharts (gradient areas, live tooltip, formatted axis) in its own lazy chunk so the main bundle stays within budget; the previous SVG chart remains as the Suspense fallback.

## v1.0.31 — PVN-1015 Vengeance-style professional skin

- A new token-level skin gives the admin panel a professional Vengeance-inspired look: layered near-black surfaces, a single vibrant amber accent with glow, glass cards and modals (backdrop blur), hairline borders, gradient primary buttons with hover lift, dark input wells with accent focus rings, slim scrollbars and reduced-motion safety. Loaded after the core stylesheets so it only overrides visual tokens — every existing class keeps working and deleting the single skin file rolls the look back.
- Speed: nginx now gzips JavaScript/JSON/SVG/webmanifest responses (main bundle 982 KB → 297 KB, −70%) and serves hashed panel assets with a one-year immutable cache; BBR + fq were already active and persisted. Telegram monitor: the v1.0.30 hotfix stopped the live repeat loop.

## v1.0.30 — PVN-1014 renewal-alert repeat hotfix

- Fixes the live Telegram spam introduced in v1.0.28: renewal keys persisted in the monitor state were fed into the generic node-alert transition builder, which announced them as “Resolved” on every monitor tick and immediately re-added them — an endless message loop. Renewal keys are now excluded from the generic builder and keep their own silent-clear transitions; regression tests pin both the wiring and the exact spam path.

## v1.0.29 — PVN-1013 installable panel (PWA) + mobile users-table cards

- The admin panel is now installable (PWA web manifest with icons and standalone display): Add to Home Screen on Android/iOS or Install App in desktop browsers gives PVNetwork its own app window and icon.
- On phones (≤640px) the Users table transforms into stacked cards per user — no more horizontal scrolling — while keeping the full table on larger screens.

## v1.0.28 — PVN-202/203 renewal notifications (expiry + traffic)

- The Telegram monitor now sends renewal alerts for active users: expiry stages at 7, 3, 1 and 0 days remaining (nearest stage only, one message per stage) and traffic thresholds at 80/90/100 percent of the quota. Alerts fire once when the condition appears and clear silently when the user renews or the usage resets, reusing the existing transition-dedup state so nothing spams.
- Delivered through the existing monitoring toggle (same bot token/chat); no new settings, no OpenVPN/Node/Router changes.

## v1.0.27 — PVN-1001 firewall boot fix + PVN-540 2FA recovery codes

- Fixes the host firewall boot service that had failed on every boot since 2026-09-22: on Ubuntu 24.04 with socket-activated SSH, ssh.service is inactive at boot time until the first connection, so the required-service check always failed. The check now accepts ssh.socket/sshd.service as satisfying ssh.service (inventory-first rules and the built-in timed rollback are unchanged).
- Adds one-time 2FA recovery codes: enabling TOTP now generates eight codes (bcrypt-hashed at rest), shown exactly once in Security Settings with a copy-all button; if the authenticator is unavailable, any unused code substitutes for the 6-digit code on the login page and is consumed. Disabling TOTP clears the codes, and the settings page shows the remaining count. Migration g9a0b1c2d3e4 creates the table.

## v1.0.26 — PVN-1012 Router password viewable in the admin panel

- Router/MikroTik credentials now store a reversible Fernet ciphertext (keyed from the panel secret, same pattern as AnyConnect) so the password is viewable afterwards in the admin panel: the user Router/MikroTik dialog shows the current password under the username, with a hint to rotate once for credentials created before this release.
- The on-create one-time warning now states that the password also remains viewable in the admin panel (13 languages).
- Alembic migration adds the nullable password_ciphertext column; legacy rows stay one-time-only until rotated. No OpenVPN, Node or Router listener behavior changes.

## v1.0.25 — PVN-1011 Router readiness probe + actionable credential errors

- Root cause of the missing username/password report: Router/MikroTik capability was never enabled on any node (the capability table was empty), so every on-create credential request failed with a bare 409 and the results panel showed no credentials.
- The Add User Router checkbox now probes the live Router status of every selected node when ticked and shows the verdict inline: ready-node count, or a red enable instruction (Nodes → Router/MikroTik → Preflight → Enable) when none are ready — before anything is submitted.
- Credential failures in the results panel translate into actionable messages (capability not enabled, listener unhealthy, node needs upgrade) instead of raw 409 details; all strings are translated in the 13 shipped languages.

## v1.0.24 — PVN-1009 subscription runtime revived + MikroTik on-create panel fixed

- Root-caused and fixed the dead subscription-page runtime: the strict CSP shipped in v1.0.8 (script-src 'self' without unsafe-inline) silently blocked every inline script on the public /sub page — language/theme switching, the renewal countdown (stuck on "در حال محاسبه زمان باقی‌مانده..."), copy buttons and the QR overlay all never executed. The subscription page now serves a dedicated CSP allowing inline scripts on that path only; the admin panel keeps the strict policy. Migrating the template to nonces is registered as the follow-up.
- The vendored QR library is now served by the backend at /sub-assets/qr/ with a correct JavaScript MIME type; the nginx /sub-clients/ location overrides its types{} map and was handing the file out as application/octet-stream, which browsers refuse to execute under nosniff.
- Fixed the Router/MikroTik on-create panel: POST /users/ now returns {name, uuid} (the bare name made the results panel unreachable), the results panel shows each node's server address next to its credentials, gains a per-node Router-profile download button and a built-in MikroTik/RouterOS step-by-step tutorial; legacy backends fall back to a name-based uuid lookup.

## v1.0.23 — PVN-211 smart subscription page (QR + per-device guides)

- The public subscription page gains a page-level QR (open the subscription on another device) and a per-server QR button that renders that config's download URL for phone-camera scanning.
- QR codes are generated client-side by the vendored MIT `qrcode-generator` (Kazuhiko Arase), served same-origin from `/sub-clients/qr/` — no CDN and CSP-safe; attribution added to `NOTICE.md`.
- A per-device quick-connect guide (Windows, macOS, iPhone/iPad, Android, Linux, MikroTik/Router) was added to the subscription page in Persian and English, including the Router credential flow from v1.0.21.
- First item of the owner-approved five-release track recorded in `ROADMAP.md` (subscription QR → self-service portal → Telegram bot → import/export + groups → renewal notifications → WireGuard bridge).
- No API, authentication, OpenVPN, Node, Router listener or session changes.

## v1.0.22 — PVN-1008 reliable automatic node deployment

- Fixes the most common Add-Node auto-install failure: the "Panel public IP" field defaulted to the browser hostname, which is not an IP when the panel runs behind a domain/proxy — deployment aborted with a raw validation error, and a manually-typed wrong IP made the node firewall block the panel so verification failed after a full install. The field is now optional and, when empty or not a literal IP, the node derives the true panel source address from the SSH session itself (always the path the panel API will use), with the decision logged in the deployment terminal.
- Fixes an intermittent firewall-stage failure: allow rules were inserted at INPUT position 2, which errors on servers with fewer existing rules; rules are now inserted at position 1 with existence guards and the DROP rule appended at the end. IPv6 panel sources get a matching ip6tables allow branch instead of the previous blanket IPv6 drop that could lock out IPv6 panels.
- Verification failures after installation now produce an actionable message (node API unreachable — check the firewall between panel and node) instead of a bare timeout.
- Add-Node SSH field labels moved into the translation catalogs (13 languages); focused contract tests added for the auto-detect mode, firewall-rule shape, IPv6 branch, optional schema and modal behavior.

## v1.0.21 — PVN-1006 full language uniformity (values and raw strings)

- Fixes the remaining mixed-language UI: 28 catalog keys carried Persian values inside the English catalog and the other 11 non-Persian catalogs (backup/security/transfer/2FA labels showed Persian under every non-Persian language); the Backup/Restore panel, AnyConnect user modal, reseller-deletion dialogs and parts of the user/renewal forms were entirely hardcoded Persian with no translation calls at all.
- Every catalog now carries real translations for those keys, and ~100 previously hardcoded strings across 7 components now go through the translation system (563 used keys resolve in all 13 languages).
- The Backup panel direction now follows the active language (previously forced RTL) and its timestamps format in the active locale.
- Permanent CI gates extended: non-Persian catalogs must contain zero Arabic-script values, the Arabic catalog must contain zero Persian-only characters, and no component may contain raw Persian text outside translation calls.

## v1.0.20 — PVN-1005 uniform language switching

- Fixes mixed-language UI: 45 keys (reseller/unlimited-account labels, renewal modal, sort menu, action buttons, copy feedback, navigation labels and more) were missing from every language catalog and rendered their hardcoded Persian or English defaults regardless of the selected language. All keys now exist and are translated in all 13 shipped languages.
- The Router/MikroTik modal direction now follows the active language (`direction` key: RTL for Persian/Arabic, LTR otherwise) instead of being fixed RTL.
- Two remaining hardcoded English error messages (download-from-node flows) now go through the translation catalog.
- Adds a permanent catalog-parity gate: every `t()` key used anywhere in the frontend must resolve in every shipped language, blocking future regressions.
- No API, authentication, OpenVPN, Node, Router listener or session behavior changes.

## v1.0.19 — PVN-1003 white-screen regression fix, index no-cache and i18n completion

- Fixes the live white-screen introduced by the v1.0.18 frontend deployment: a locally built bundle embedded the wrong asset base path (`/panel/` instead of the deployed panel path), so the SPA shell loaded but its JS/CSS 404'd. The release build contract now documents that `URLPATH` (the variable Vite actually reads) must match the deployed panel path.
- The SPA `index.html` is now served with `Cache-Control: no-cache`, so an atomic asset/index switch can never again strand browsers on a cached old index whose hashed assets no longer exist.
- Completes 35 missing UI translation keys (Quick Edit, node selector, Router/MikroTik, username rename) in all 11 secondary languages; every shipped language file now covers the full 407-key catalog.
- Production database and login role renamed from the legacy pre-rebrand identifier to `pvnetwork_panel` with a verified backup-first migration (31 tables / 71 users / 4 nodes parity, Alembic head preserved, old database retained as rollback).
- No OpenVPN, Node, Router listener, profile or session behavior changes.

## v1.0.18 — PVN-1002 panel release-version badge

- The Dashboard header now shows the running panel release version (for example `v1.0.18`) directly next to the LIVE · REALTIME indicator.
- The version is read at runtime from the public `/healthz` endpoint, so the badge always reflects the actually deployed backend release without a rebuild assumption.
- Display-only: no API contract, authentication, OpenVPN, Node, Router listener, profile or session behavior changes.

## v1.0.17 — PVN-1000 debounced CPU threshold alerts

- CPU threshold alerts now require two consecutive at-threshold samples before firing and two consecutive recovered samples (with a 5-point recovery margin) before sending Resolved, eliminating transient CPU alert flapping.
- Threshold alert state and per-key consecutive-sample counters are persisted in the monitor state file, so a monitor restart cannot re-fire an already-active alert.
- Offline nodes no longer keep stale CPU threshold counters alive; counters for keys that are neither live nor active are dropped.
- RAM, disk, sync-availability and SSL alerts keep their existing transition semantics; no OpenVPN, Node, Router listener, profile or session behavior is changed.

## v1.0.16 — PVN-022 safe multi-node username rename

- Added durable job/lock orchestration for username rename with resumable staging, cutover, rollback and cleanup.
- Preserves user UUID/accounting/assignments plus UUID-bound AnyConnect and Router/MikroTik identities.
- Stages and verifies new per-node OpenVPN identities before cutover; old identities are disabled/disconnected then immediately revoked after commit with no grace period.
- Blocks conflicting user mutations while rename owns the durable lifecycle lock.
- Adds bilingual Rename Username UI, job recovery after refresh and dedicated worker/timer.
- Normal OpenVPN is never restarted by the rename workflow.

## v1.0.15 — PVN-376 / PVN-398 per-user OpenVPN lifecycle preservation

- Removes whole-service OpenVPN restarts from normal per-user Enable/Disable/Delete lifecycle.
- Disable/Delete disconnect only the target Common Name through the normal-listener management socket while preserving other active sessions.
- Existing Node capability upgrades now apply the user-lifecycle no-restart patch, closing the previous `--router-only` upgrade gap.
- Delete uses direct EasyRSA revoke + CRL generation/publication and removes only target-client PKI leaf artifacts after successful revocation; it no longer depends on an optional interactive installer.
- Adds idempotent Node patch and isolated behavior regression tests, including exact-CN matching and a no-`systemctl restart` contract.
- No database migration and no intended normal OpenVPN listener/configuration change.

## v1.0.14 — PVN-585 security regression

- Adds permanent regression coverage for authentication, API-token scopes, IDOR/identifier handling, CORS/CSRF posture, XSS, SQL interpolation, route protection, output redaction and sensitive-file permissions.
- Fixes the reproduced reverse-proxy IP inconsistency by sharing one trusted client-IP parser between middleware and Security Settings allowlist validation.
- Prevents API tokens from acting as interactive main administrators for Security, panel runtime settings or backup administration.
- Restricts database API-token fallback to supported `pvn_` / legacy `ovp_` prefixes and replaces substring scope classification with exact resource-prefix classification, including nested Operations/AnyConnect/Router-OpenVPN paths.
- Adds a credential-free, GET-only Production security probe plus a mocked-browser XSS regression and explicit GitHub Actions security gate.
- No SSO/RBAC/session architecture, OpenVPN listener, Node, firewall, routing or live VPN-session behavior is added by this patch.

## v1.0.13 — PVN-894 safe Production canary retirement

- Adds a fail-closed canary retirement guard that refuses retirement while the active Nginx site still points at canary port `19002` or does not point at canonical port `19001`.
- Requires an explicit active Nginx site, `nginx -t`, a successful Nginx reload, canonical local `/healthz` HTTP 200, and public `/healthz` HTTP 200 before an operator may retire the release canary.
- Emits machine-readable `CANARY_RETIRE_SAFE=YES/NO` evidence for release automation and manual rollout logs.
- This patch is a direct regression guard for the v1.0.12 rollout incident where the canary was stopped before Nginx had been cut back to canonical, briefly producing public HTTP 502.
- No OpenVPN, Router listener, Node, certificate, profile, routing, firewall or active VPN-session behavior is changed.

## v1.0.12 — PVN-032 runtime main-admin and panel-path settings

- Adds authenticated Security Settings controls for the main-admin username, password and panel URL path; every mutation re-verifies the current password and stores only the password hash.
- Main-admin JWTs are generation-bound so successful credential rotation invalidates older main-admin browser sessions while the initiating browser receives a guarded replacement-token handoff.
- Path changes build and verify a candidate panel on `127.0.0.1:19002`, switch atomically, and roll back the panel environment/frontend if canonical verification fails.
- The previous panel path returns HTTP 307 to the new path for exactly 300 seconds, preserving the suffix, then naturally returns 404.
- OpenVPN listeners, Router compatibility listeners, `ov-node.service`, VPN profiles, certificates, routing and active user tunnels are outside the mutation path and are never restarted by PVN-032.
- Release rollout hardens control-plane checks: Node health probes use the actual `GET /sync/status` JSON-body contract, and the panel smoke test reads only `PORT`/`URLPATH` instead of sourcing secret-bearing `.env` values and discovers nested FastAPI routes through the in-process schema.

## v1.0.11 — PVN-033 live online-count truth regression fix

- Treats a successful Node `/sync/usage` response with `data: null` as a fresh zero-client snapshot instead of a failed poll, preventing stale online clients from surviving the display grace window.
- Adds managed per-Node online counts to the shared presence snapshot so Dashboard Node cards and the global/User Management totals use the same current PVNetwork-user truth.
- Unknown/orphan OpenVPN Common Names remain excluded from managed-user totals and are reported separately as unmapped presence evidence; no profile, certificate or enforcement session is mutated by this patch.
- Device-limit acquire/heartbeat/release semantics, normal OpenVPN listeners and Node services remain unchanged.

## v1.0.10 — PVN-030 backward-compatible protocol alias migration

- New API tokens use the PVNetwork-owned `pvn_` prefix while existing `ovp_` tokens remain valid.
- Node integrations accept `X-PVNetwork-Node-Key` and the legacy `X-OV-Node-Key`; conflicting dual headers are rejected.
- PVNetwork-injected Node helper aliases migrate from `_ov_*` to `_pvnetwork_*` during Node upgrade without requiring existing Nodes to upgrade immediately.
- Upstream-owned `primeZdev/ov-node`, `/opt/ov-node` and `ov-node.service` identities are intentionally unchanged.
- Normal OpenVPN listeners, profiles and credentials are not modified by this patch.

## v1.0.9 — PVN-029 Router / MikroTik OpenVPN compatibility

- Adds an opt-in secondary OpenVPN listener per compatible Node; the normal certificate-only listener/profile remains unchanged.
- Adds certificate + password dual authentication for RouterOS/legacy clients, with per-user/per-node credentials and one-time plaintext password display only.
- Adds Node preflight, isolated enable/disable/rollback, profile generation, capability upgrade detection and raw secondary-listener observability.
- Merges secondary Common Names into display-only online presence without double counting and without synthesizing enforcement sessions.
- Adds bilingual Node/User Router flows and a RouterOS import command while keeping normal OpenVPN downloads credential-free.

## v1.0.8 — PVN-028 Production security hardening

- main-admin password hash migration with rollback-safe deployment
- Production health endpoint and docs/schema gating
- dedicated login throttling and security headers
- explicit SSH host-key fingerprint pinning; no first-seen auto-trust
- dependency/static security CI gates with zero known Python advisories
- reversible inventory-preserving firewall helper with timed rollback
- existing certificate-only OpenVPN listener/profile behavior unchanged

## 1.0.7 — 2026-09-19

PVN-031 online-presence synchronization hotfix.

- Added one process-wide short-lived display-presence snapshot to prevent near-simultaneous Dashboard and Users requests from repolling different node states.
- Added a lightweight role-scoped `/users/presence` endpoint.
- User Management now refreshes live presence every second without reloading the complete user list every second; full-list refresh remains slower and separate.
- No database migration and no writes to `active_sessions`; device-limit/session enforcement is unchanged.

## 1.0.6 — 2026-09-19

PVN-027 consistent online-user truth release.

### Online presence
- Added a shared display-only presence layer that merges fresh central sessions with direct node usage snapshots.
- Deduplicates current PVNetwork users across nodes and maps direct client names using the exact node-name suffix.
- Ignores unknown/orphan node clients in the global user total while preserving raw per-node metrics.
- Added short direct-node caching, bounded stale grace and fail-open central-state preservation for transient node polling failures.

### Enforcement safety
- Does not create/update `active_sessions`; device-limit and session acquire/heartbeat/release semantics are unchanged.
- No database migration and no node/tunnel/firewall/certificate changes.

### QA
- Added focused central/direct merge, dedup, hyphenated-name, unknown-client and failure-mode tests.
- Added Dashboard-vs-Users browser regression with intentionally divergent raw node totals in EN/FA mobile and desktop viewports.

## 1.0.5 — 2026-09-19

PVN-026 user-creation node-selection release.

### User creation
- Added a node selector to Add User with every available node selected by default.
- Offline, draining and maintenance nodes remain visible but cannot be selected.
- Added `node_ids` to the create-user contract; omitted `node_ids` preserves legacy all-available behavior.
- Node selection is validated before user creation or reseller-entitlement mutation, then persisted in the same transaction.
- Immediate node provisioning is limited to the stored assignment and remains fail-open for temporary node/API outages.

### Reconciliation safety
- Explicit `user_nodes` rows are authoritative and are never widened by the scheduled reconciler.
- Legacy users with no assignment rows retain all-available fallback behavior.
- Reconciliation skips nodes in drain/maintenance state while still repairing missing profiles on desired available nodes.

### Responsive / QA
- Added English/Persian browser smoke at 360, 390, 768 and 1440 px for default selections, unavailable-node disabling, POST payload and mobile touch/overflow behavior.
- Full existing responsive, Quick Edit and Subscription browser matrices remain regression gates.
- Added sanitized English/Persian desktop/mobile screenshots.

### Compatibility
- No database schema migration.
- Existing user UUIDs, certificates and assignments are not rewritten by this release.
- Firewall, routing, tunnels and unrelated services remain outside scope.

# Changelog

## v1.0.41 — Candidate / PVN-1025

- Verify immutable official release archives, SHA256, metadata and safe member types before executing the fresh installer.
- Pin private uv/Node/Python toolchains; use frozen project/frontend locks and signed OS repositories instead of piping remote setup scripts into a shell.
- Add supported-OS/architecture/resource/port/existing-install preflight, durable recovery, immutable staging and atomic panel pointer activation.
- Add truthful loopback Setup Mode, root-only credentials and public HTTPS gating on successful ACME/proxy validation.
- Initialize empty SQLite from the current constrained schema without altering existing databases or historical PostgreSQL migration files; use isolated atomic schema staging.
- Generalize the smoke helper's public path fallback. Existing Production remains on the separately verified 1.0.40 candidate until additional deployment approval.

## 1.0.4 — 2026-09-19

PVNetwork brand-purity and runtime-ownership release.

### Product ownership
- Removed every former upstream panel identifier from the tracked source tree and added a blocking CI regression guard.
- Canonicalized package, API, frontend and release metadata on PVNetwork Panel `1.0.4`.
- Preserved MIT copyright attribution without carrying the former product brand into PVNetwork source.

### Runtime naming
- Canonical runtime path is `/opt/pvnetwork-panel`; service is `pvnetwork-panel.service`.
- Renamed PVNetwork-owned backup/restore, push, monitoring, fleet and configuration paths.
- Installer/update logic now resolves releases from `DashSaman/OV-PvNetwork`.
- Existing SQLite deployments safely reuse a single discovered `.db` file when the canonical database file is not present.
- Language preference is now stored under `pvnetwork_language` while generically importing a valid predecessor `*_language` value once.

### Safety
- No schema migration. PostgreSQL data is unchanged.
- Production migration uses verified backup/rollback, parallel canary runtime and an atomic reverse-proxy switch; VPN nodes, tunnels, routes, firewall rules and certificates are outside scope.

## 1.0.3 — 2026-09-19

Inline user quick-edit and assignment-safety patch.

### User management
- Added expandable Quick Edit from each user row for traffic quota, expiry where policy permits, device limit, active state, assigned nodes and queued Reset Usage.
- Kept username read-only; safe multi-node rename is tracked separately as `PVN-022`.
- User list responses now expose effective `node_ids`, including backward-compatible legacy all-node assignments.

### Multi-node safety
- Added guarded assignment replacement: removals deactivate instead of deleting profiles/certificates.
- Re-adding a stale disabled profile attempts safe reuse before generating anything new.
- Newly assigned offline/draining/maintenance nodes are rejected before mutation.
- Normal user edits and status changes synchronize only assigned nodes.

### Responsive / QA
- Quick Edit reflows outside the wide management table on <=992px layouts and keeps primary actions at a 44px touch floor.
- Added focused Quick Edit browser smoke in English/Persian at phone/tablet/desktop widths.
- Corrected the browser-test language key to the real `pvnetwork_language`, so RTL/LTR checks now exercise the actual application language.
- Added sanitized English/Persian desktop/mobile Quick Edit screenshots.

### Compatibility
- No database migration.
- No intended firewall, routing, tunnel, certificate rotation or unrelated-service changes.


## 1.0.2 — 2026-09-19

Subscription-page mobile usability patch.

### Subscription UX
- Raised mobile notification, Linux-copy and AnyConnect-copy controls to the 44px touch floor.
- Kept long usernames, hostnames and credentials bounded within the viewport.
- Added automated FA/EN responsive checks at 360, 375, 390, 430, 768, 1024 and 1440 px.
- Added sanitized Persian/English desktop/mobile Subscription screenshots.

### Governance
- Aligned active roadmap/install/update/QA documentation with strict sequential `1.0.x` releases.
- Added explicit interruption-safe Agent checkpoint rules and one Production-visible PVN task per future patch.

### Compatibility
- No database migration.
- No routing, firewall, tunnel, node or user-lifecycle behavior change.

## 1.0.1 — 2026-09-19

Compatibility-preserving UI/UX, responsive and project-governance hardening release.

### Monitoring
- Added explicit Telegram node state transitions: `🔴 Node DOWN` on offline transition and `🟢 Node UP` on recovery.
- Added a Monitoring Settings toggle for node online/offline alerts; unchanged node states are not resent.

### Responsive and accessibility
- Added complete Main Admin mobile navigation with an accessible More menu for Admins, Operations, Security, Fleet, Monitoring and Bandwidth.
- Added shared 44×44 touch-target floor for primary action controls where practical.
- Added visible `:focus-visible` treatment and reduced-motion support.
- Bounded dialogs to the dynamic viewport with internal scrolling and safer short-screen footer/header behavior.
- Hardened Operations, Fleet, Monitoring and Bandwidth page families for narrow viewports.
- Added safer table scrolling, long-text wrapping and page-level horizontal-overflow guards.
- Improved row-actions dropdown with ARIA menu semantics, Escape handling, focus return and viewport-edge positioning.
- Added Persian RTL and English LTR browser responsive smoke coverage.
- ESLint now passes with zero errors and warnings; stale unused imports/dead dashboard code and service-worker lint defects were cleaned without changing intended behavior.

### Quality and release governance
- Added root `AGENTS.md` with a permanent rule that Production is live and under load and must be changed only through backup/check, narrow mutation, minimal restart, health verification and rollback readiness.
- Added stable `PVN-xxx` task IDs and a detailed numbered feature backlog.
- Added competitor-gap matrix for Marzban, 3X-UI, Hiddify Manager, Remnawave, OpenVPN Access Server and Pritunl capability families.
- Added PVNetwork design-system, UX audit and blocking release QA gate.
- Expanded CI with unit/governance tests, backend/Python compile checks, production frontend build, runtime dependency audit, bundle-size budget, JSON validation and public/private-material guard.
- Added Chromium responsive smoke matrix across all major Main Admin routes and representative mobile/tablet/desktop widths.

### Documentation
- Added Persian and English responsive/accessibility visual guides with sanitized screenshots and Mermaid workflow diagrams.
- Reorganized the roadmap around UX hardening, user lifecycle/observability, enterprise access and optional future universal-protocol work.
- Added `docs/RELEASE-NOTES-v1.0.1.md`.

### Compatibility
- Renewal behavior from v1.0.0 is unchanged.
- No database migration is required by the v1.0.1 UI/governance changes.
- No intended changes to Production firewall, default routes, tunnels or unrelated services.

## 1.0.0 — 2026-09-19

First stable public baseline of PVNetwork.

### User lifecycle
- Expired-user renewal without delete/recreate.
- Unlimited renewal with a fresh 30-day period.
- Finite renewal modes: preserve usage, reset usage or add traffic.
- Mirza renewal integration and regression tests.
- AnyConnect lifecycle kept on the same user identity.

### Operations
- Multi-node assignment, health and realtime traffic monitoring.
- Fleet maintenance, drain/resume and controlled upgrade/retry workflows.
- Bulk operations, transfer/rebalance and usage-history tooling.
- Emergency/canary bandwidth-policy controls.
- Verified manual backup and guarded restore workflow.

### Security and documentation
- Rate limiting, IP allowlist, TOTP 2FA and scoped API tokens.
- English and Persian README files.
- Sanitized screenshots for all major pages and core workflows.
- Full English/Persian visual UI guides.
- Public release source excludes production credentials, databases, profiles and private operational identifiers.
