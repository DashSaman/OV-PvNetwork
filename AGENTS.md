# AGENTS.md — PVNetwork Panel Execution Contract

> ## CRITICAL: PRODUCTION IS LIVE AND UNDER LOAD
>
> **Assume every PVNetwork service, VPN node, database, tunnel, route, firewall rule, reseller flow, user session and integration is actively used unless explicitly proven otherwise.**
>
> Agents must NEVER make broad convenience-driven changes to Production. Do not flush firewall rules, replace default routes, restart unrelated services, rewrite node configuration wholesale, drop/recreate databases, rotate working credentials/certificates without a task-specific reason, or delete/replace existing nodes merely to simplify development.
>
> Every Production mutation follows: **backup/check → isolated/narrow change → smallest necessary restart → health verification → rollback readiness**.

## Mandatory workflow for every agent

1. Read this file before changing the project.
2. Work by a stable `PVN-xxx` task ID. IDs are never renumbered or reused.
3. Prefer branch/worktree/disposable test environments; do not develop directly on the live tree.
4. Documentation/governance work must not restart Production.
5. User-visible work must be checked on desktop, tablet and mobile, Persian RTL and English LTR, mouse/touch/keyboard, dark/light where supported.
6. A task becomes `[x]` only after focused tests, relevant regression, build/compile, responsive/accessibility checks, public-data sanitization and applicable Production health verification pass.
7. Public GitHub content must never contain Production IPs/domains, credentials, API/JWT secrets, SSH material, private keys/certificates, databases, `.ovpn`, customer/user data or unsanitized screenshots.
8. Released tags/assets are immutable. New behavior ships in a new version.
9. Every Production-visible release updates `VERSION`, `CHANGELOG.md`, release notes, bilingual docs/screenshots and GitHub Release.
10. After each completed task, report the exact `PVN-xxx` number to the user.
11. If verification is incomplete, keep the task open and record the blocker. Never claim success from assumption.
12. Applicable competitor gaps discovered in Marzban, 3X-UI, Hiddify, Remnawave, OpenVPN Access Server, Pritunl or similar panels must be recorded in the numbered registry and `docs/COMPETITOR-GAP-MATRIX.md`.
13. Every release must put a concise bilingual “what changed vs previous release” summary near the top of both README files before the long feature tour.
14. Independent read-only analysis, tests and documentation may run in parallel to reduce elapsed time. Production mutations, migrations, restarts and rollback-sensitive steps must stay serialized.
15. **GitHub-only completion is forbidden for Production-visible work.** When the human owner has authorized deployment, the exact tested release must also be applied to the authorized live Production host before the task can become `[x]`.
16. Before every Production-visible deployment, perform read-only preflight/health checks and create a verified rollback point: application/runtime backup plus a database-native backup when a database is involved. Record the rollback path before mutation.
17. Deploy only the files/build required by the tested commit. Preserve runtime `.env`, database state, certificates, node credentials, routing, firewall and unrelated host state. Never replace the live tree wholesale for convenience.
18. Backend changes may restart only `pvnetwork-panel.service` when required. Frontend-only changes should use an atomic asset/index switch and should not restart the backend unless technically necessary. Never restart VPN nodes, tunnels or unrelated services for a panel UI/backend release.
19. After deployment, verify local and public health, the changed endpoint/workflow, database readability, service restart count/state, post-deploy 5xx/traceback errors and critical integrations. If a required check fails, rollback immediately to the recorded pre-deploy state before further experimentation.
20. Production evidence must be written back into the active task ledger: deployed version/commit, backup verification, health result, rollback readiness and any restart/outage observed. A task remains `[~]` until this evidence exists.
21. **PVNetwork brand purity is permanent:** the tracked tree must contain zero references to the former upstream panel identifier in dashed, underscored, spaced or concatenated forms. Runtime paths, service/unit names, package names, UI/storage keys, backup formats/commands and new documentation must use PVNetwork-owned naming. CI must block regressions.

## Production deployment contract — owner-authorized live server

For this project, the live panel checkout is expected at `/opt/pvnetwork-panel` on the authorized Production server/session provided by the human owner. Treat it as runtime state, not as a development checkout. Development and release preparation stay in an isolated Git worktree; only the verified artifact/required files move to `/opt/pvnetwork-panel`.

Required order for every approved Production-visible release:

`read-only preflight → verified app + DB backup → rollback path recorded → narrow deploy → smallest required restart/atomic frontend switch → local health → public health → changed-workflow regression → log/integration checks → ledger evidence`

If any post-deploy gate fails, restore the pre-deploy application state and database state when applicable, restart only the panel if necessary, verify health, and keep the task open. Do not continue stacking fixes on an unhealthy Production state.

## Definition of Done

A task is DONE only when all applicable gates pass: acceptance criteria; focused tests; regression tests; frontend production build/backend compile; responsive matrix; accessibility/touch/keyboard checks; RTL/LTR; light/dark; loading/empty/error states; **owner-authorized Production deployment for every Production-visible task**; verified backup and rollback readiness; local/public post-deploy health and changed-workflow verification; sanitized public repository; changelog/docs; final health check.

## Responsive acceptance matrix

Core UI must remain usable at **360, 375, 390, 430, 768, 1024, 1366, 1440 and 1920 px**, plus **100%, 125% and 150% browser zoom**. Required actions may not become unreachable because of fixed headers, overflow, dialog height, safe areas or dropdown positioning. Touch targets should be at least 44×44 px where practical.

## Stable task ranges

- `PVN-001..099` — released baseline, critical fixes, compatibility
- `PVN-100..199` — UI/UX, responsive design, accessibility, frontend quality
- `PVN-200..299` — users, subscriptions, devices, reseller lifecycle
- `PVN-300..399` — nodes, fleet, routing, capacity, network operations
- `PVN-400..499` — monitoring, analytics, logs, reports, notifications
- `PVN-500..599` — security, RBAC, enterprise identity, audit
- `PVN-600..699` — API, Mirza, bots, webhooks, billing, automation
- `PVN-700..799` — protocols, Xray/WireGuard/Sing-box, subscription formats
- `PVN-800..899` — install, update, backup, rollback, CI/CD, HA, DR
- `PVN-900..999` — migrations, ecosystem compatibility, approved experiments
- `PVN-1000..1099` — post-registry hotfixes: live-Production regression fixes and governance corrections for already-released capabilities (the permanent 001–999 registry is fully allocated; new IDs continue sequentially, never renumbered or reused)

## Sequential patch-release policy

`v1.0.0` is the immutable baseline. From now on, **each completed Production-visible `PVN-xxx` task gets exactly one new patch release** in strict order: `v1.0.1` → `v1.0.2` → `v1.0.3` → ... . Do not combine multiple new Production-visible tasks into one future release, do not skip a patch number, and do not jump to a minor/major version unless the human owner explicitly changes this rule. Documentation/governance-only corrections may ride with the active task only when they do not change Production behavior.

Before implementation, record the task and target release here **and commit/push that checkpoint before risky or long-running work whenever possible**. If a chat/session is interrupted, reconnect to the persistent maintenance session, read this file, resume the first `[~]` task from its latest checkpoint/evidence, then continue with the first `[ ]` queued task; never repeat `[x]` work. Mark `[x]` only after tests, sanitization, Production-safe deployment (when applicable), health verification, GitHub merge/tag/release and release-asset verification all pass.

### Active release ledger

- `v1.0.72` — [~] `PVN-1060` Report swap and checked online accounts, separate current sessions from historical counters, and restore the mobile More menu. Verify role visibility, touch navigation, data freshness and resource usage without changing billing or enforcement. The authorised panel runs v1.0.72. The public tag, release and default installer promotion remain open.
  - 2026-12-31 UTC · [18a066c](https://github.com/DashSaman/OV-PvNetwork/commit/18a066c9eb17f57e86ac49ab0d35313260877be1) passed the [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52886894345) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52886927814) checks. Verified 387 files, three links and a separate 33-table database restore before each switch. A browser check closed during a font request. Rolled back to v1.0.71, corrected the test, then redeployed the same code. Three panel restarts including rollback. Final health returned in 3.018 seconds. All four nodes responded, one lacked a session count. Four subscription choices remained visible. No 5xx in 158 observed responses after the final switch. Protected services, identities, assignments and usage continuity held. Private rollback is ready. [Deployment](docs/DEPLOYMENT-v1.0.72.md).

- `v1.0.71` — [~] `PVN-1059` Give the monitoring dashboard a lightweight, interactive traffic history and restore depth and contrast across both panel themes. Preserve real rates, visibility-aware refresh, keyboard access and owner filtering. Compare browser costs and isolate usage-sampler CPU and memory measurements from VPN latency. The authorised panel ran v1.0.71 until the v1.0.72 activation. The public tag, release and installer promotion remain open.
  - 2026-12-31 UTC · [f91a0d7](https://github.com/DashSaman/OV-PvNetwork/commit/f91a0d7034bd5db9f325408d29179fb7611095a0) passed the [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52873427499) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52873434031) checks. Verified 355 runtime files, three links and a separate PostgreSQL restore of 33 tables. A single panel restart reached health in 3.031 seconds. All four nodes reported status latency and subscription links remained available. No 5xx among 164 observed responses. Protected services, identities, assignments and usage continuity held. Rollback remains private and ready. [Deployment](docs/DEPLOYMENT-v1.0.71.md) · [Measurements](docs/PERFORMANCE-v1.0.71.md).

- `v1.0.70` — [~] `PVN-1058` Refresh the panel around the existing gold shield, three stars and orbit. Cover sign-in, all admin and reseller routes, dialogs, tables and navigation in both themes and directions. Keep decorative 3D isolated from authentication, provide a static fallback and honor reduced motion. Recheck browser accessibility, layouts and entry cost. The authorized main panel now runs the complete v1.0.70 build. Existing node services and public release pins remain unchanged.
  - 2026-12-31 UTC · [0501eb3](https://github.com/DashSaman/OV-PvNetwork/commit/0501eb3516b8dd8c12fea0851e250baf3fde259e) passed [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52863288592) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52863296277) checks. Rehearsed both runtime and PostgreSQL restores. All 33 table counts, account assignments and usage matched. The interface switched atomically without a restart. The approved panel restart returned health in 3.343 seconds. Both health endpoints reported 1.0.70. No 5xx among 92 observed proxy responses. Protected processes held, and the two independent rollback points remain private. [Deployment, tests and limits](docs/DEPLOYMENT-v1.0.70.md). Public promotion remains open.

- `v1.0.69` — [~] `PVN-1057` Reduce work per active native session on the v1.0.68 baseline. Record durable counters without aggregating the full history on every tick, move usage reads off the event loop, and batch authenticated heartbeats without relaxing device limits or changing legacy transports. Validate with synthetic load and an isolated read-only Go comparison before deciding whether to enable any native helper. No VPN restart, user migration or database schema change. The main panel and its local native agent passed live verification. Public release and installer promotion remain open. Later provisional review-queue versions must be rebased before promotion.
  - 2026-12-30 UTC · [9c798dc](https://github.com/DashSaman/OV-PvNetwork/commit/9c798dcbc60714851ede3be5b75175cba5b15561) passed [branch](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52850876488) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52850882395) validation. Verified private runtime, PostgreSQL and agent restores and separate rollback commands. Panel health returned in 3.618 seconds. The local agent passed a private TLS canary and authenticated batch and usage checks. The VPN and other protected processes stayed up. No 5xx among 72 observed proxy responses. [Deployment and local measurements](docs/DEPLOYMENT-v1.0.69.md).

- `v1.0.68` — [~] `PVN-1056` Panel efficiency and reliability from sign-in through live monitoring. Measure the initial bundle, overlapping refreshes and backup-list I/O on isolated fixtures. Preserve tenant boundaries, recovery access, verified backups and existing deployment pins. The panel deployment is verified. Public release and installer promotion remain open.
  - 2026-12-30 · Owner-authorized panel deployment of [629def7](https://github.com/DashSaman/OV-PvNetwork/commit/629def7fecc1c7ab2f918dce14df4b13580bbef2) over the v1.0.66 runtime with v1.0.67 styling. Both [push](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52774385190) and [PR](https://github.com/DashSaman/OV-PvNetwork/actions/runs/52774393194) checks passed. The native PostgreSQL snapshot was restored on a private socket. All 33 table counts, account and assignment fingerprints and usage counters matched. The program and runtime archive passed extraction checks. The old release, configuration and recorded reversal command remain private. No database migration. One panel restart took 3.294 seconds from switch to local health. No 5xx in the observed proxy window. Protected service PIDs stayed unchanged. Local and public health, assets and login, subscription links, read-only owner filtering and backup summary passed. [Evidence and limits](docs/DEPLOYMENT-v1.0.68.md).
  - Candidate checks on synthetic fixtures reduced entry JavaScript from 1,068,889 to 470,709 bytes and coalesced 12 simultaneous cold dashboard reads into one sample with independent owner filtering. Read-only backup summaries, verified download, second-factor recovery, paging, all 13 languages, hidden-tab polling and responsive quick edit have dedicated tests. The published installer remains pinned to v1.0.67. See [review notes](docs/RELEASE-NOTES-v1.0.68.md). CI, release and live evidence must be verified separately.
  - Local isolated Linux suite on 78bbc00 ran 805 tests with 88 environment skips and no failures. The 9-route responsive matrix and 108 quick-edit combinations passed. The first rendered scan found two mobile light-theme labels below 4.5:1. After darkening secondary text in those two areas, the same measurements rose from 4.28 to 5.85 and 4.05 to 5.54. PR #93 remains a review candidate.
  - Additional checks reproduced the initial selection race and verified eight English/Persian viewport cases including delayed node data. Form error contrast rose from 2.84 to 8.02 on the light theme. The node transaction fixture now isolates host port 443 and separately checks a real bound socket. [Desktop and phone guide](docs/UI-GUIDE.md#candidate-68) · [فارسی](docs/UI-GUIDE.fa.md#candidate-68).

- `v1.0.67` - [x] `PVN-1055` Scoped light-theme CSS deployed over the running v1.0.66 panel. [Exact UI source](https://github.com/DashSaman/OV-PvNetwork/pull/92) `2e18919b1583295fc49d02c5e4b2de30b590e49b`. Backup checksums and isolated restore of 33 tables verified. Atomic HTML switch preserved old assets and original JS. Roll back by restoring the original entry document. Public health, doctor, DB connection, panel and VPN service PIDs and tunnel-config fingerprint verified. Synthetic English/Persian LTR/RTL, touch and keyboard at 390, 768 and 1360 px, both themes. Rendered contrast: 272 states and 8,496 text observations, zero failures, 16 manual review items outside automated scope. 308 controls passed the focused contrast run. Both CI suites and six native installer jobs passed. [Images and notes](docs/RELEASE-NOTES-v1.0.67.md).
- `v1.0.66` — [x] VERIFIED_PUBLIC_INSTALL_QA — `PVN-1054`: fresh HTTPS installation without Python, HTTP-01 verification, exact-root redirects and three browser login checks. [Evidence](docs/VALIDATION-v1.0.66.md) · [Illustrated guide](docs/LAB-INSTALL.fa.md).

- `PVN-1053` — [x] DOCUMENTATION_ONLY — [Fresh public HTTPS verification](docs/LAB-INSTALL.fa.md#https). Verified the documented v1.0.65 one-liner in a new Ubuntu 24.04 guest. One installation, successful public HTTP-01 challenges, zero forbidden responses, no recovery, verified login, service and database checks. Historical recovery kept for interrupted deployments.

- `PVN-1052` — [x] DOCUMENTATION_ONLY — [Fresh HTTPS lab and first connection](docs/LAB-INSTALL.fa.md). Recorded ACME 403 recovery, successful certificate issuance and renewal rehearsal, login, signed subscription profile, external OpenVPN tunnel traffic and temporary user cleanup. Versioned archive stays at 1.0.65.

- `PVN-1051` — [x] DOCUMENTATION_ONLY — [Illustrated Persian setup and operator walkthrough](docs/START.fa.md). Pinned the candidate bootstrap across the English and Persian entry points. Verified the public archive checksum and preflight on Ubuntu 24.04, checked links and captured the login and Router screens with local fixtures. Application version stays at 1.0.65 in source.

- `v1.0.65` — [x] VERIFIED_SCOPED_HELPER_AND_PUBLIC_QA — `PVN-1050`: Router profile helper deployed on an optional TCP ingress. Actual RouterOS import, authentication and internet egress passed. Four ordinary profiles matched byte-for-byte. [Operational evidence](docs/PRODUCTION-v1.0.65.md).

- `v1.0.63` — [x] VERIFIED_PRODUCTION — `PVN-1048`: Bulk account handling, subscription eligibility and the logo are deployed. Exact public candidate, push/PR CI, six public installation checks, isolated restore of 33 PostgreSQL tables, local/public verification and process/profile comparisons passed. [Operational evidence](docs/PRODUCTION-v1.0.63.md).
- `v1.0.64` — [x] VERIFIED_PRODUCTION — `PVN-1049`: Scoped per-node OpenVPN controls are deployed. Exact public candidate, push/PR CI, six public installation checks, isolated restore of 33 PostgreSQL tables, and four outside-in connections passed. Applied and cleared each current default without changing the effective outbound. [Operational evidence](docs/PRODUCTION-v1.0.64.md).

- `v1.0.62` — [x] VERIFIED_SCOPED_HELPER_AND_PUBLIC_QA — `PVN-1047`: native scheduled backup retention/rehearsal recovery is fixed in immutable source `cd305783f4b0836bb0f1416a004ca55ddbe5b607` / archive SHA256 `f3605e6b9069be9dad698f3ce9cb950de1f1b6a65842ee08d2ac738e3a277223`. Exact push/PR CI8/8,13 focused Linux fixtures, actual empty PostgreSQL busy/session/idle control, anonymous full archive and all6 public x86/ARM fresh/repeat guests PASS. Fresh actual-restored33-table/five-checksum backup and checked two-module rollback preceded helper-only activation. Actual installed timer entrypoint and CLI each restored/verified a new33-table/five-checksum backup; first retention removed one eligible unreferenced checkpoint and repeat removed none, both warning-free. Customer identities/configuration and protected PIDs/restart counters preserved, local/public health PASS, zero backup-rehearsal orphans and zero service restarts. Application stays60; no61/62 full application rollout or Stable promotion. Earlier scoped cleanup reclaimed about7GB; a peer recovered about0.69GB through lossless closed-log compression with existing logrotate compatibility PASS. One other node remains SSH-unreachable from four paths and its owner currently lacks provider console; it was not inspected or changed. [Operational evidence](docs/PRODUCTION-v1.0.62.md), [validation/limits](docs/VALIDATION-v1.0.62.md). Private receipts/hosts/customer identifiers remain outside Git; never replay completed repair scripts.

- `v1.0.59` — [x] VERIFIED_SCOPED_RELEASE_AND_AUTHORIZED_PRODUCTION — `PVN-1044`: readable structured node errors, known translated field labels and excluded raw validation input/context. Frozen source `c7b06307633b4b95ca52b3d6ddfc60884c6693c6`; exact push/PR/tag CI, anonymous immutable assets and all six public x86/ARM fresh/repeat guests PASS. Owner-authorized activation follows actual backup restore, candidate canary and retained 58 rollback readiness. Four real deployed EN/FA schema-rejection cases PASS without SSH/install/customer mutation. Complete customer identities, environment/key/configuration, cached-profile identities and protected service PIDs are preserved. Initial protective rollback and the successful attempt's 136.78-second sampled panel maintenance are documented in `docs/PRODUCTION-v1.0.59.md`; full test evidence and remaining limits are in `docs/VALIDATION-v1.0.59.md`. Subsequent documentation CI is blocked by PVN-1046; runtime PVN-1044 verification remains scoped and complete. Supported Stable remains 37; private access, backups and live images stay outside Git.

- `v1.0.60` — [~] IN_PROGRESS / OWNER_AUTHORIZED_PRODUCTION — `PVN-1046`: update the aiohttp dependency boundary and lock, preserve guarded Web Push transport, prove the original audit fails then the corrected frozen export passes, and run full exact-source CI/public native tests. The owner authorized both fixes and sequential backed-up deployments while preserving active services/customer data. Security ships first so a new subscription release is not deployed with the known vulnerable dependency. Require fresh recoverable backup, candidate canary, retained59 rollback and actual post-deployment dependency/runtime checks. Public59 remains immutable; live59/Stable37 remain until activation evidence exists.

- `v1.0.61` — [~] IN_PROGRESS / OWNER_AUTHORIZED_PRODUCTION — `PVN-1045`: inherited subscription-route TemplateResponse API mismatch. Three pre-59 requests on58 produced500 at sub.py:300; locked Starlette1.6.0 expects request first. Reproduce through the actual synthetic ASGI route, pass explicit request/name/context, and cover valid/missing/unavailable-node/denied-node states. Then exact-source CI/public native tests, fresh recoverable backup, canary, retained60 rollback and read-only real-route validation. Unpublished target moved from60 to61 to ship the security dependency first; task IDs and published tags/assets are unchanged.

  - 2026-10-20 checkpoint: security60 frozen `d83be2182222261a479733bbab8fbca3fc08adac`, SHA256 `6573c3da36bf056e853eae97397e3062750722913b51d282be00ec771a594e6f`: all12 source/tag checks, anonymous full archive and six public x86/ARM fresh/repeat guests PASS; PR82 merged with identical tested tree. Subscription61 frozen `58722e71dd0ccec9d900d6da2157ac32bca92bf6`, SHA256 `b2572d9888fd166b8aabb5b2c4521ee39ed8a57251365c6a8413c5d542ce7710`: all12 source/tag checks, anonymous full archive and six public x86/ARM fresh/repeat guests PASS, including six real ASGI-route regressions; PR83 merged with identical tested tree. Its public-artifact gates are recorded in `docs/VALIDATION-v1.0.61.md`. No customer DB used for reproduction.

  - OWNER CONCURRENCY HOLD: the owner explicitly confirmed other server work is still ongoing. No final60/61 backup, restore rehearsal, canary, activation or restart may begin until a direct owner completion message. A transient unit expiring is insufficient. Prior deployment permission remains valid; then repeat fresh preflight and distinct backup/actual-restore/rollback/activation/postchecks for60 before61. Live remains59, supported Stable37; both tasks stay `[~]` until actual Production evidence is recorded.

- `PVN-1046` — [~] VERIFIED_PUBLIC_QA / PRODUCTION_PENDING — aiohttp3.14.3 advisory entries are remediated in immutable QA60 by patched3.14.4 and an explicit lower bound. Original audit FAIL; corrected frozen panel/node and fresh-cache audits, stale-lock challenge, guarded Web Push, exact CI and public native fixtures PASS. Existing live58/59 would retain the old package; do not rewrite their tags/assets or bypass audits. The owner-confirmed concurrent-work hold blocks fresh backed-up activation. See `docs/incidents/2026-10-19-dependency-audit-aiohttp.md` and `docs/VALIDATION-v1.0.60.md`.

- `PVN-1043` — [x] VERIFIED_PRODUCTION_OPERATION — recover an owner-requested node address change after its panel entry was deleted. Previously trusted SSH key material and the existing API/PKI identity confirmed continuity. A verified native backup with a real restore rehearsal preceded narrow registration through the panel API; exact previous memberships and authoritative live usage baselines were restored atomically. Two subsequent API/public-health samples passed, known-host reconnect succeeded, and protected target/panel service PIDs, restart counts and configuration hashes were preserved. An initial nullable-usage verification error triggered a verified owned-row rollback before the corrected attempt. No reinstallation, credential rotation, VPN restart or external VPN-client validation. Private recovery evidence remains outside Git. See `docs/incidents/2026-10-18-node-address-change.md`.

- `v1.0.58` — [~] VERIFIED_QA_AND_AUTHORIZED_PRODUCTION / MANUAL_INFRASTRUCTURE_PENDING — `PVN-1042`: continue the manual accessibility gates from immutable QA57. Inspect actual rendered text/control contrast, gradient focus, forced colors and browser accessibility semantics in isolated synthetic previews. Reproduced low-contrast light sidebar branding/navigation, dashboard text/chart labels, node-health content, mixed-theme admin metadata and unfocused input boundaries; the original axe incomplete entries remain intact. Any fixes require rendered-browser regressions, responsive/RTL/theme checks, exact-source CI and new immutable release evidence. Preserve every active service; full assistive-technology certification is not claimed.
  - Owner authorization on2026-10-18: deploy immutable public QA58 to the existing authorized panel with a verified recoverable backup and rollback readiness, then inspect the in-panel node installation flow while preserving active services and all customer state. Resume from tested source2c6ee6e / archive SHA256cff93a239dac5f2b147a1397eb019af6473b68a26dc43d99cb6cc67f0b1d3a60. Read-only preflight, current backup/restore rehearsal, isolated candidate verification and rollback record must precede activation. Busy nodes remain protected; no fresh installation or adoption on them is implied. Current live version remains55 until post-deploy evidence is recorded; supported Stable remains37. Private operational evidence and access details stay outside Git.
  - Authorized Production checkpoint2026-10-18: immutable source2c6ee6e / SHA256cff93a239dac5f2b147a1397eb019af6473b68a26dc43d99cb6cc67f0b1d3a60 is active as1.0.58. Native backup/actual PostgreSQL restore rehearsal verified33 tables,7 runtime files and5 checksums; candidate clone/canary, retained55 schema-compatible rollback readiness and installed rollback help PASS. Local/public health/UI/assets/API, cached-profile CA/certificate/key continuity and complete identity snapshots PASS; protected VPN/foreign PIDs, environment, encryption key and proxy configuration preserved. Observed panel maintenance span129.07seconds. Live UI4 EN/FA/theme/desktop-tablet-mobile cases reject SSH port0 with real422 before jobs and preserve dialog/focus/secret clearing. Two subsequent public/API/node samples plus stored-host SSH confirm restored assignments and protected node state. Inherited structured-error text is queued under PVN-1044; no full fresh-node/external-client/manual-hardware claim. Supported Stable37 remains. Private backup paths, hashes and reports stay outside Git. See `docs/PRODUCTION-v1.0.58.md`; this supersedes earlier live55/activation-pending checkpoints below without erasing history.
  - Candidate checkpoint: named native deployment console, log/progress/error semantics, exact keyboard return, credential clearing after HTTP rejection and associated SSH trust help. Real browser normal12/forced-color12/native400%-text-spacing4 cases PASS; existing assistive8 forced/36 zoom and subscription8 cases PASS. Expanded rendered272-state scroll/populated-table run reduced60 failures to one light bandwidth helper; its final selector correction passes a focused6-state repeat. Final full CI remains required. Eight gradient fill bounds/focus samples and ten positive/negative measurement fixtures are retained. Build, quiet lint,20 portable tests, both frozen offline locks, bilingual illustrated docs132 links/two synthetic PNGs and changed-file privacy checks PASS. Windows POSIX-contract imports are not reported as passing. No release/tag or live UI activation yet.
  - Final local rendered272 states /8690 text /830 boundaries /8 gradient focus /8 gradient text bounds PASS. Full local228 axe/136 dialogs/144 outlines PASS,357 incomplete groups retained. First e703c91 push/PR CI passed all6 native guests and unit733/80 skips plus root/security/router/audits/build, then exposed a control-contrast helper assumption that valid solid heading backgrounds must be gradients. The test-only correction preserves thresholds/alpha bounds;4 positive/negative fixtures and308 measurements PASS. Exact corrected-head CI/publication remain pending; private e703c91 archive is superseded for release. Fresh live-node verification again confirmed public/local200, exact restored memberships, authenticated API/known-host SSH and protected state. A transient panel-to-node SSH timeout cleared during bounded packet capture; Fail2ban did not ban the panel, and no firewall or SSH setting was changed.
  - Final file-control-aware local review:272 states /8494 painted-text observations /830 boundaries /48 opaque filename-button color pairs /8 gradient focus /8 gradient text bounds /12 measurement fixtures PASS. Retain16 manual classifications (8 gradients with conservative bounds,8 native file-control paintings); no OS certification. The ec2c3fa CI passed unit/native/audits/build/control-contrast/228 axe, then exposed two Linux empty native-file raster false samples. Separate pseudo-control color checks, explicit theme colors and an early12-state file gate address this without dropping native painting limits. Full native control-color108/8316 and deployment108 nine-width/100-125-150% local matrices PASS. New exact-source CI/archive/publication remain required; ec2c3fa private archive is superseded. Live UI55/Stable37 preserved.

  - Final immutable/public checkpoint: source2c6ee6e9b8894125659d87a4bfd99817870a0440 / SHA256cff93a239dac5f2b147a1397eb019af6473b68a26dc43d99cb6cc67f0b1d3a60. Exact push39143625883/PR39143629123 all8 jobs PASS, including733/80 skips plus root/security/router/real isolated VPN/audits/build,272 rendered states/8502 text/840 boundaries/48 file pairs and all assistive/deployment gates. Anonymous archive89828636 bytes and checksum verified. Official public x8639145943181 and real ARM39145949018 all6 fresh/repeat guests PASS on that exact artifact. Eight actual Windows native-file captures were visually reviewed; manual OS/assistive limits remain. These later results supersede earlier pending checkpoints above without erasing their failure history. Bilingual guides/current install/update commands now pin public QA58. Frozen tag/assets unchanged; live55/Stable37 preserved. See `docs/VALIDATION-v1.0.58.md`; task stays open for remaining manual/infrastructure/authorized activation gates.

PVN-1041 release gate correction: expanded228 local scans reproduced one definite2.60:1 light-theme Delete-label contrast failure. Darker semantic red plus explicit normal/hover text-contrast checks now pass the focused EN/FA mobile/desktop30-scan matrix (16 dialogs/22 measured focus checks). Full expanded run and exact final CI must pass on the corrected source before publishing; privatef0ded82 candidate is superseded, never promoted or deployed. No existing public release assets or Production service changed.

PVN-1041 additional accessibility closure: actual tests reproduced a2.25:1 light focus outline,2.09:1 active More label and the portaled action menu outside landmarks. Corrected theme outline/active text and added a named menu region; focused mobile8 scans PASS, EN full-dialog27 scans PASS, EN/FA mobile/desktop/native100-125-150% repeat48 openings/68 measured focus checks PASS. The expanded final gate includes both open menus plus explicit3:1 focus/4.5:1 active text checks. Four independent browser measurement fixtures validate opaque/alpha colors and retain unresolved gradients as manual. Prior216-scan full matrix and108/54 keyboard matrices remain scoped evidence; final expanded exact-source CI/228-scan totals are pending. New source supersedes the private4e2c169 candidate before publication; no existing public tag/assets or live service changed.

PVN-1041 final local accessibility evidence: actual admin/login80 views +136 dialogs/216 axe scans PASS, one failing negative control,341 incomplete groups retained (205 contrast,128 symbolic close names,8 empty tables). Subscription8 cases/16 scans PASS with16 contrast incomplete groups. Keyboard108 combinations/nine widths/native100-125-150% zoom with432 openings PASS; repeat all54 final light-theme combinations/216 openings PASS after correcting helper/label/surface colors. Quiet lint/build/npm runtime audit,39 portable tests, both frozen uv locks, docs113 links, privacy guard and four refreshed images PASS. Immutable public ARM harness accepts explicitly supplied full source/archive/version identities, validates them before download and preserves the older56 push fallback; YAML/two Python scripts and six input-guard cases PASS, actual57 ARM execution pending publication. Exact source CI/publication/bootstrap remain gates; no Production mutation or Stable promotion.

PVN-1041 implementation checkpoint:39 local portable tests, quiet lint/build/runtime npm audit, both frozen uv locks and bilingual docs113 local links PASS. Actual route assertions replace the withdrawn source56 local72/1044 action-name count; public PR76/release56 descriptions corrected without tag/asset changes. Native dialog/labels/menu/skip/alert/motion/theme/QR regressions reproduce concrete failures. Focused final light-theme EN27/FA12 axe scans pass; full final axe/zoom matrix and exact Linux CI remain pending. Four synthetic focus images refreshed. Read-only Production health2026-10-17T15:57:45Z PASS with protected PIDs/restarts/DB/revision/env/VPN hashes unchanged, no recent5xx/traceback; live stays55. No Production mutation authorized or performed. Keep task open pending remaining applicable gates.

- `v1.0.57` — [~] VERIFIED_QA / MANUAL_AND_INFRASTRUCTURE_PENDING — `PVN-1041`: immutableebdde26 / SHA256b4302c2c3bdfbca046a2cdfdba622d9cbc55f8222d19127c587eeca0266a8d86; exact push39049357518/PR39049361781 all8 jobs PASS,228 axe scans/136 dialogs/144 outline measurements, negative control and strict exact-invoker136 PASS. Retain357 incomplete groups/4 gradient focus cases with manual interpretation. Official public x8639050586411 and real ARM39050590638 all6 guests PASS on exact artifact; anonymous assets verified. Bilingual illustrated guides/current install/update commands published. Source45 scan stays sealed/partial. No Production mutation; live55/Stable37. Assistive/manual contrast/public ACME/external VPS and any separately authorized activation remain open. Final continuation-head checks are required before merge; published tags/assets never change.

- Security closure continuation — [x] VERIFIED LIMITED SCOPE — `PVN-1030` / `PVN-1034`, governance continuation of `PVN-1040`: native source45 scan563334e9-7b5a-42ba-a9a6-e3ae7c41d2cb completed/sealed2026-10-17T14:56:22Z, five indexed findings (one High/four Medium), read-only canonical contract validation PASS. Coverage remains partial, including legacy duplicate deferred metadata; no new source audit or independent certificate claimed. Existing fixes are in46/50 and retained in immutable56; fresh local portable tests6 and browser QR24 PASS. Linux CI39043212196 at695cc223 passes unit/governance, root, security, router/real VPN, audits/build and all three native fresh/repeat jobs; final whole-workflow checks are required before merge. Windows fcntl/import errors are not passes. Read-only Production health2026-10-17T15:02:30Z: local/public200, protected service PIDs/restart counts/DB counts/revision/env/VPN hashes unchanged, no recent traceback/5xx. No runtime/version/tag/asset or Production mutation. See docs/SECURITY-SCAN-CLOSURE.md.

- `v1.0.56` — [~] VERIFIED_QA / INFRASTRUCTURE_PENDING — `PVN-1040`: fixed automatic certificate activation for newly issued installer-managed lineages; invalid Nginx syntax prevents graceful reload. Exact490af88 / SHA256de35e0f198c05a608097137f08977f1474e09f457a5618e26c0f6f0c49c49e65, push39040481367/PR39040484922 all4 PASS;733 tests/80 explicit skips, root/security/router/real VPN/browser/privacy gates PASS. QA56 tag/assets anonymously verified; PR74 mergeda7d6ef2 with identical tree. Public x86 bootstrap39041339822 and real ARM39041345019 pass all6 distribution guests and all4 TLS fixtures per guest, including actual new served certificate with same private Nginx PID. No live certificate/service/DB/node/firewall mutation; live remains55 with fresh read-only health PASS. Existing lineages are not retrofitted. Public ACME/external-VPS gates remain explicit; source45 security workbench is completed/sealed with partial coverage, as recorded in docs/SECURITY-SCAN-CLOSURE.md. See docs/VALIDATION-v1.0.56.md.

- Stable validation continuation — [x] VERIFIED LIMITED SCOPE — `PVN-1039`: real ARM64 public-bootstrap/fresh/repeat tests PASS on Ubuntu22.04/24.04 and Debian12 in run39039639113 (jobs117416307586/734/767), exact immutable40bbc08 / archive33034623 above. Runner aarch64 and guest arm64 both verified; pinned official ARM guest bases substituted only in the test harness, never in the release. systemd/proxy/UI/SQLite/private permissions/installed CLI and repeat DB/env/PID preservation PASS. Initial run39039514029 correctly rejected amd64-only guest pins before installation; no false emulation PASS. No runtime/version/tag/asset or Production change. Public ACME, external-VPS networking and the partial security workbench remain separate gates.

- `v1.0.55` — [x] VERIFIED LIMITED SCOPE — `PVN-1039` active diagnostic-log isolation in native snapshots and bilingual illustrated documentation. Exact40bbc0899ff54633f24bb42e25fbd4ae1b6918a2 / SHA25633034623f2b4f2d97a6f965e58b7eba7a6d1d02e44bc8bf1af8b0f9e4be1d83d passed push/PR/tag CI and official public bootstrap39036984460 on all 3 supported distributions. QA55 public tag/assets anonymously checksum-verified; PR71 merged1afdac9 with an identical tree. Native PostgreSQL backup/restore32tables,5runtimefiles/checksums and exact canary PASS; final quiesced rollback backup20261017-134222 retained privately. Owner-authorized limited update activated1.0.55; durable transaction complete/receiptVERIFIED. Local/publichealth/UI/API/cached-profiledownload and EN/FA installedCLI6read-only checks PASS;74users/1admin/4nodes/285assignments, env/key/VPNconfigs and all running co-hosted MainPIDs preserved. Sampled panel maintenance267.99seconds, not zero downtime; no new node/VPN/firewall operation. Both READMEs and EN/FA step-by-step UI/install/node/CLI/update guides with80synthetic images are public. See docs/VALIDATION-v1.0.55.md. Broader ACME/external-VPS/security-workbench gates stay explicit; ARM follow-up is verified above; QA is not overall FINAL/stable promotion.

- `v1.0.54` — [~] IN_PROGRESS — `PVN-1038` default profile-download node selection. Actual Chromium on the unchanged v1.0.53 frontend showed node 1 selected but sent zero profile requests and displayed "Selected node not found." The initial state stores an address while option values and lookup require an ID. Keep the initial/changed selection consistently as node IDs, preserve assigned-node authorization and actual download behavior, and add an EN/FA browser regression for untouched default, explicit selection and empty/failed node lists. No Production mutation is authorized. v1.0.53 public bootstrap passed all three supported distributions but stays QA pending this core workflow correction.

- `v1.0.53` — [~] IN_PROGRESS — `PVN-1037` verified existing credential-key alias in native backup/restore. Real read-only Production metadata showed the canonical AnyConnect key path is an existing root-owned link to the older PVNetwork state directory; target is a regular root-owned 0600 file in a root-owned 0700 directory. Native v1.0.52 backup correctly refused the unsupported link before deployment. Add only this fixed legacy alias policy with strict owner/mode/ancestor/target validation, archive regular key bytes, and preserve the link/target on same-host restore. Reject arbitrary/custom or unsafe links. No key rotation, active configuration, service or DB mutation authorized by this checkpoint.

- `v1.0.52` — [~] IN_PROGRESS — `PVN-1036` portable executable release archives. Exact v1.0.51 private Git archive failed a real fresh Ubuntu 24.04 install before any product mutation: Bash rejected CRLF after `pipefail`. Git blobs are LF; Windows `core.autocrlf=true` changed archive exports. Add a repository LF export policy for executable source and a real Git-archive regression under that configuration; preserve binary bytes and executable modes. Repackage from a clean exact commit and repeat native fresh/install/lifecycle gates. Real Git regressions reproduced the failure; LF attributes fixed export conversion while preserving binary hashes and executable bits. All four actual Git/Bash regressions plus twelve related Linux contracts PASS; Windows three applicable cases PASS/one explicit Bash skip. First exact corrected archive at `91fa091e96d22b3f8ae6d6936579535ccc7935f0` passed real native 1.0.45 → 1.0.52 → 1.0.45 update/rollback with existing rows/env/health preserved. Fresh Ubuntu passed shell startup but the local host storage failure made the guest read-only: NOT TESTED to completion. Exact commit `d2e81af190e915446ac294f67e5cfa1912b99147` CI `38967940159` PASS: main validation and all three pinned-distribution native fresh/repeat/installed-CLI jobs against source SHA256 `097fd6bb0b56159c19974a4a82b8d0729350788596e133ed10f7297aa959e5e8`; reproduced byte-identically on Windows. Production-native backup preparation exposed an existing credential alias, addressed separately under PVN-1037. Publication/Production remain gates. No global host repair/restart, live mutation or published-tag changes.

- `v1.0.51` — [~] IN_PROGRESS — `PVN-1035` readable theme-aware form values. Current Demo review found dark input wells combined with light-theme dark foreground text. First measure computed contrast in an owned browser, then correct the common form color pair with existing theme tokens; preserve dimensions, brand, behavior and dark-mode usability. Verify core EN/FA controls, themes, widths and native zoom; refresh affected Demo captures. Rendered old build failed at contrast 1.13–2.16; corrected 108-case EN/FA/theme/nine-width/native-zoom matrix passed with 7,128 form observations and 4.5:1 floor. Focused 20 Linux tests and lint/build passed. The adjacent 108-case quick-edit interaction matrix also PASS. Current 48 synthetic Demo captures refreshed. Exact CI/artifact and publication/Production remain gates. No live mutation.

- `v1.0.45` — [~] IN_PROGRESS — `PVN-1029` bilingual operational CLI and scoped management bridges.
  - Exactly 25 EN/FA menu entries, automation/help/exit codes, explicit mutation confirmation and dry-run. Doctor remains read-only; repairs target one owned service/timer or one registered node. Native backup/update/restore/rollback/recovery remain the lifecycle engines.
  - Hidden or bounded stdin-only credentials, fixed loopback API authentication without redirects/proxies, bounded subprocess output, recursive redaction and private allowlisted support bundles. Managed certificate renewal selects one cert-name and never forces renewal or restarts VPN.
  - Node reconciliation preserves explicit assignments and drain/maintenance flags; queued API/Web jobs discard child output. Internal panel-port changes stage env/frontend, verify canary, retain exact proxy/env/build rollback and expose interrupted recovery through the common native operation lock.
  - Candidate verification and installation checks are recorded in the CLI guide. Exact final CI, real systemd/PTY/API integration, full mission, public release and authorized Production remain open; do not mark complete prematurely.

- `v1.0.46` — [~] IN_PROGRESS — `PVN-1030` tenant-scoped live responses, read-only diagnostics and guarded Web Push delivery. Exact commit `50eb1f5038e07a8ebc3897b85f31503a05a64fb8` CI `38947574882` passed all frozen audits, PostgreSQL/unit/root fixtures, real VPN handshake and browser/public guards. Publication/Production gates remain open. Quick-edit overflow found in the expanded sweep is handled under PVN-1031.
- `v1.0.47` — [~] IN_PROGRESS — `PVN-1031` stable responsive quick edit, accessible unclipped header actions and bundled admin logos. Exact commit `d8547b5379144870875793d34d1a05259b5674a6` CI `38950399712` PASS, including frozen audits, PostgreSQL/unit/root fixtures, real VPN handshake, production build/bundle and browser/public guards. Local native Chromium 108-case zoom/draft/keyboard matrix and adjacent workflows passed; four sanitized Demo captures retained. Whole-project/publication/Production gates remain open.
- `v1.0.48` — [~] IN_PROGRESS — `PVN-1032` restore DNS domain ingestion on supported SQLite installations. Reproduced the real route failure (`no such column: uq_domain_activity_user_node_domain`) before the fix. Five real SQLite cases passed, including concurrent DELETE/WAL writers, maximum payload and atomic rollback; full Linux 709 tests / 703 passes / six PG skips, followed by all six real PostgreSQL cases PASS. Existing schema/IDs and node/assignment/privacy guards retained. Exact commit `4d427a1c4b63d8bcb4c540d7c1d82eb9b10f648c` CI `38953171713` PASS. Whole-project/publication/Production gates remain open; no live mutation by this task.
- `v1.0.49` — [~] IN_PROGRESS — `PVN-1033` downloaded profile endpoint normalization. Actual handler regression reproduced duplicate old/current remote/proto directives; corrected two double-escaped regex literals. Two focused tests and full Linux 711 tests (705 passes/six PG-only skips) passed; inline identity, private response headers and retry retained. Exact commit `6f0e81fb04d982b88e92700f06c529671a9cc5a8` CI `38961011811` PASS. Actual isolated native 1.0.45 → 1.0.49 → 1.0.45 update/rollback passed with existing rows, environment and health preserved. Publication/Production gates remain open. No live node mutation by this task.
- `v1.0.50` — [~] IN_PROGRESS — `PVN-1034` subscription node QR JavaScript context. A synthetic hostile node label executes a harmless browser marker through HTML-decoded inline handlers; parser regression also fails on the existing template. Move dynamic values into inert data attributes and bind fixed click/keyboard listeners, retaining QR contents and navigation suppression. Checkpoint pushed after connectivity recovered. Fixed data attributes/listeners; eight focused QR tests and 24 real browser cases passed, including mouse/Enter/Space, real QR SVG and native zoom. Full Linux 712 tests / 706 passes / six PostgreSQL skips; lint/build and 108-case quick-edit passed. 13-language 6,318-view layout evidence and current synthetic Demo captures retained. Exact commit `693fd8a52fb768c60bbe97360133e97dd355dfa6` CI `38964051393` / job `117185994924` PASS. Final immutable artifact, publication and scoped Production gates remain open. No live exploit or credential use.

- `v1.0.44` — [~] IN_PROGRESS — `PVN-1028` private node archive workflow from Web management.
  - Main-admin and exact-node identity authorization precede storage/SSH. Root-private bounded stream transfer verifies SHA256; SSH password/key/passphrase stay request-local. Uploaded restore uses a generated root inbox identity, checked native source and existing PKI/counter/operation guards.
  - One-hour controller archive access, guarded cleanup every five minutes, 60 MiB Web upload and 240 MiB native transfer limits; private capacity reservations prevent unbounded staging. Explicit offline/downtime/start confirmation is required for PKI recovery.
  - EN/FA browser controls passed all nine widths (18 cases), including actual upload/download events, payloads, secret clearing, RTL/LTR and keyboard closure. Owned real pinned SSH backup/download/upload/compatible restore preserved VPN PID/config/env/TLS secrets and monotonic usage. An existing TCP client retained its PID and transferred 4320000 download / 2860000 upload bytes through TUN after restore. Full final source, broader mission, publication and authorized Production gates remain open.
  - See `docs/NODE-ARCHIVES-CANDIDATE.md` and its Persian counterpart. Public stable 1.0.37 / Production 1.0.40 remain unchanged.
  - Archive milestone local regression: 628 tests / 624 passed / four PostgreSQL skips; EN/FA nine-width archive browser matrix passed. Quiet lint/build, root/node lock checks and runtime npm audit passed (zero vulnerabilities); milestone largest JS 983390 bytes under 990000. Focused Bandit reported no medium/high findings.
  - Archive milestone `a12ba97` exact CI `38914685950` PASS. Subsequent P0 edit fix preserves a stored credential when omitted/blank/null, keeps it out of lists, and supplies both tunnel aliases. Focused 32 backend/config/i18n checks and 18 EN/FA edit browser cases PASS; current build largest JS 984550 / quiet lint / focused Bandit PASS. Full 631 run had one synthetic cryptographic fixture error; isolated retake blocked by WSL startup/I/O failures. No crypto bypass; the edit fix requires its new exact CI before advancing.
  - Edit commit `93a81da` remote CI `38929538924` passed unit631 (70 ownership skips), root72, security/real handshake/build/audit; failed only a new edit-harness immediate field read at one width. The crypto fixture error did not reproduce remotely. Harness now waits for the exact preserved endpoint after React initialization, retaining all assertions; new exact CI pending.
  - Readiness commit `7375e74` exact CI `38930757788` PASS. A subsequent reproduced name/CN integrity guard refuses renaming customer-referenced nodes before remote/SQL mutation, while empty-node rename remains available. Three real-SQLite tests with frozen dependencies and 18 production-preview EN/FA browser cases PASS; build largest JS 986266, quiet lint and focused Bandit PASS. Exact CI for the new guard remains required.

- `v1.0.43` — [~] IN_PROGRESS — `PVN-1027` independent native node package, pinned transport and explicit adoption.
  - Timeout partial output is saved privately without argv disclosure. Node tool extraction is staged/atomic with bounded members, traversal/duplicate/parent-link guards and protected existing destinations; official Node22.23.3/npm10.9.9 ran under owned Ubuntu22 systemPython3.10.12. Health origin guards and expanded installer/lifecycle static checks pass; narrow reviewed suppressions are documented. Local509 tests (506 passes/three PG-only skips); focused regressions PASS. New exact CI/backports, minimalbootstrap/native settings/offlineDR/fullWeb/CLI/matrix/publication/Production gates stay open.
  - Compatible live auxiliary/accounting repair and durable data recovery now have real adopted/TCP-node evidence, injected post-health rollback and actual SIGKILL recovery at switching/switched/healthy. Current counters/protected VPN/CA/secret hashes and active TUN traffic survived;154 continuous adopted-client samples/no reconnect. Only declared auxiliary files and native DELETE-journal accounting are repaired; changed PKI/identity/secrets or general offline/WAL DR remain refused/open. Root restore fixtures, operator/rollback-snapshot preservation, staged ownership, disk checks and pending-data gate are tested. Exact adc89ab CI38481772836/38481767760 SUCCESS predates this tranche; all final source/Web/DR/UI/CLI/release/Production gates stay open.
  - Backup mode/UID/GID/inventory consistency and private accounting merge are tested, including trigger/schema/identity rejection. Real adopted51-file and fresh TCP49-file private backups/extractions and post-backup traffic merges passed without active VPN changes. Fresh native hook recognition and compatibility with older protected journals were reproduced/fixed. Local493 tests (490 passes/three PG-only skips) and native static checks passed. Exact6dfa9d1 CI38478996167/38478991854 SUCCESS predates this tranche; new-head CI, live restore/DR and all remaining release/Production gates stay open.
  - Unverified legacy fleet latest-download/destructive rollback paths are removed. Legacy fleet operations require explicit verified adoption before any remote command or administrative-flag mutation; native flags are preserved and canaries cannot expand the requested scope. Five focused fleet cases and a real demo HTTP/native TLS no-op job passed. Local full suite: 486 tests (483 passes/three PG-only skips). CI at `c8b0008` failed only root-owned fixture execution under a non-root runner; strict ownership checks remain, with a dedicated disposable root fixture gate plus non-root rejection tests. Ten adoption/ownership cases and the non-root matrix passed locally. Exact new-head CI and all remaining gates are open.
  - Compatible legacy hook/collector handover now has private checked backups, original modes/ownership, actual VPN-group credentials/spool, seeded accounting and post-registration service finalization. An owned Ubuntu 24.04 legacy-contract fixture passed real HTTP/SSH/TLS adoption, injected registration failure/remote rollback and retry. A connected client passed 131 continuous TUN requests without reconnect; protected OpenVPN PID/config/CA/client certificate/key and controller identity/assignment/quota/device records were preserved. The legacy collector was an ownership fixture, not historical DNS validation. Seven handover cases pass; the preceding full suite ran 476 tests (473 passes/three PostgreSQL-only skips). Final source CI, live restore/fleet/UI/CLI/release/Production gates remain open.
  - Preserve current node API, PKI/CCD/user identity, accounting, session proxy, Router/OpenVPN and domain history. MIT upstream provenance and notices remain intact.
  - Verified source bundle replaces controller-local node asset dependencies and unverified remote setup execution. Preflight separates fresh/adopt and rejects listener/runtime conflicts before mutation.
  - Native node service/paths use PVNetwork names, HTTPS trust arrives over pinned SSH, and legacy nodes remain compatible until explicitly adopted. Existing OpenVPN must not restart merely for node branding/migration.
  - Local/CI proof and actual SSH/TUN/traffic tests are required before new Production authorization or release. No new live-node migration has been performed.
  - Local corrected demo evidence: real HTTP job/pinned SSH/HTTPS registration, integer usage reaching quotas, two real TUN clients (4,320,000 download / 2,860,000 upload bytes each), target-only disable with stable OpenVPN PID, duplicate-device rejection and direct verified Internet HTTPS via tun0. See bilingual NODE-CANDIDATE documents; exact final source, adoption/fleet, UI/CLI and publication remain open.
  - Later fresh TCP registration/client traffic passed without manual runtime repair. Prospective agent code fixtures passed upgrade/code rollback and three injected failures plus three real SIGKILL recoveries with protected VPN/CA/secret digests and active client traffic preserved. Local 458-test regression (three PG-only skips), targeted privacy/transport tests, lint/build/npm audit, pinned node vulnerability audit and medium/high static audits passed. Final source CI, node backup/adoption, full matrix and release/Production gates remain open.
  - First frozen-backend CI failed on PyJWT 2.14.0/multidict 6.9.0 advisories; targeted lock upgrades to 2.15.1/6.9.1, a fresh clean vulnerability audit and ten frozen-environment auth/CORS tests passed. HTTP 422 SSH-input disclosure was reproduced and fixed in a real authenticated demo request. Later preflight/package/firewall regressions and real isolated iptables persistence passed; exact-head CI, fresh boot/traffic and older-lock backports remain open. See candidate documents; no new Production mutation.
  - Updated local regression: 466 tests passed with three PostgreSQL-only skips. CI's backend/native frozen audits, compile, tests/security/real Router handshake, frontend build/audit and browser matrix passed on an intermediate head; the tracked-source privacy guard was corrected to avoid scanning dependency environments and print only filenames. A real 48-file private node PKI/accounting backup and actual isolated restore rehearsal passed before an agent fixture upgrade; active OpenVPN/traffic survived. Live node restore remains open. Debian 12 completed/repeated the earlier `184ab762...` source after package-download recovery; final exact-source matrix remains open.

- `v1.0.42` — [~] IN_PROGRESS — `PVN-1026` transactional lifecycle and verified native backup/restore.
  - Forward release compatibility: the checked archive parser identifies the controller root independently of a nested native-agent VERSION, requires matching agent metadata, and refuses code rollback to plaintext-only transport while live managed HTTPS nodes exist. Eleven lifecycle integrity/data-preservation tests and fifteen installer/configuration tests passed in isolated Linux. This does not authorize new Production changes or complete schema-changing migrations.
  - Preserve 1.0.41 installer improvements. Replace active-tree deletion with staged builds, validated backups/clones, explicit schema compatibility, canary, atomic pointer and durable rollback/recovery.
  - Share the installer operation lock; preserve runtime environment/data and protected services. Verify real SQLite and PostgreSQL restores and inject interruption/failure in disposable hosts before any new Production approval.
  - Local implementation checkpoint: native row/file checksums and actual restores, atomic compatible-schema update/rollback, rooted adoption, v1 upload compatibility and durable data/update journals. Schema-changing updates remain explicitly refused pending a validated migration path.
  - Real systemd Ubuntu 24.04 update/restore/rollback and actual SIGKILL update/restore recovery passed with demo row/quota/UUID/device, environment, owned crypto file and unrelated PID preservation. Full current PostgreSQL 16 schema backup/actual clone restore matched all 27 table digests. Fresh PostgreSQL atomic rollback tests passed against a dedicated lab service.
  - Exact candidate CI, final fresh-installer snapshot, UI restore, authorized Production and publication remain separate open gates. No new live-server mutation, release tag or stable claim has been made.
  - Subsequent exact-head CI `38421105385` PASS at `5e624ffd5b9f3354a5ccdcfc58f47bc292cdbe71`. Real native-lab HTTP login, reseller backup denial, no-store download, multipart restore upload and actual systemd restore job passed, preserving demo UUID/quota/usage/device, environment, crypto key and file bytes. Tested update source archive SHA256 `3526259313a181a4d0090af1eaecd48e1a774009bb690650ecbab204f217beb0`.

- `v1.0.41` — [~] IN_PROGRESS — `PVN-1025` verified fresh installer, secure setup and generic public defaults.
  - Resume from verified 1.0.40; no repeat of the three deployed fixes. Implementation plan: `docs/superpowers/plans/2026-10-13-final-completion.md`.
  - First gates: verified official archive/checksum/version, safe extraction, pinned private toolchain, resource/port/existing-install preflight, loopback setup or verified public TLS, idempotent recovery and executable failure regressions.
  - All coding and disposable testing is local/isolated. No new Production mutation is authorized by this checkpoint. Real boot/TLS/external-client coverage must be explicitly distinguished from fixtures.
  - Exact installer head `1daecccad3f1cf62d46df9cec43a42fee2af0d10` CI `38421095348` PASS, including three real PostgreSQL tests: schema/head/constraints, transactional creation rollback, and owned commit-before-journal recovery with existing-row preservation. Fresh native-lab Ubuntu 24.04 source snapshot `86d971a87b806ee8fd6fecc4191af96194fe2b7a6eeb03e93580b07c45c6d9f4` passed real systemd/proxy/assets/SQLite/credential-permission and repeat DB/env/PID checks; that snapshot predates test-fixture/comment-only corrections. Final release-snapshot matrix remains open.
  - Local checkpoint: 405 Linux tests PASS, including 18 new installer/fresh-schema cases. Three initial bootstrap failures and the real PostgreSQL-only SQLite migration failure were reproduced before correction. Existing textual wrapper contracts were updated to follow the Python implementation; their eight initial failures are retained privately.
  - Disposable x86_64 Ubuntu 22.04/24.04 and Debian 12 systemd containers completed real package/tool/build/database/proxy/service installation. API/UI checks and a repeat preserving DB/env hashes and service PIDs PASS for those snapshots. Later atomic-schema/config-hardening changes require final integration regression before release. Public ACME, ARM64, new Production deployment, lifecycle and final publication remain open.

Operational URL/path examples in historical evidence below are generalized for public privacy; the recorded health outcomes are unchanged. Original identifiers remain in the owner's private audit.

- `v1.0.40` — [~] VERIFIED_PRODUCTION / PUBLICATION_PENDING — `PVN-1024` bounded and configuration-aware self-healing.
  - Reproduce missing-node configuration/key/unit restarts and unbounded force-kill fallback in an isolated executable shell fixture.
  - Preserve existing authenticated GET-with-JSON health probes; repair only installed/running panel or node services, record cooldowns, and stop after a failed bounded restart.
  - The owner subsequently authorized this limited Production deployment after green CI, a fresh verified backup and rollback preparation. No OpenVPN restart, unrelated service repair or network/firewall change was authorized.
  - Evidence: eight failures reproduced against the original script; 11 executable regressions pass after the fix, plus three existing rollout guard tests and Bash syntax/compilation checks.
  - A focused independent review found a stopped-unit race and loss of 4xx status on a failed curl transfer. Both were reproduced and fixed: systemd `try-restart` preserves stopped units, and received client-error statuses are retained even on a truncated response.
  - Deployed commit `7592fff59fa6f826a75ea400ae4b9ade89965af9`; exact-commit CI run `38386166653` PASS. Application/native database backup and actual temporary-database restore PASS before rollout. Canary, public/local health/UI/authenticated read-only APIs and official smoke PASS; existing timer invoked the new helper successfully without a repair. One panel restart loaded release metadata; protected service PIDs/configuration and environment were unchanged. See `docs/HARDENING-CHECKPOINT-2026-10-13.md` for sanitized evidence and open release gates.

- `v1.0.39` — [~] VERIFIED_PRODUCTION / PUBLICATION_PENDING — `PVN-1022` migration revision parsing in the Production smoke gate; follows the dependency-security prerequisite reserved for `v1.0.38` / `PVN-1023`.
  - Reproduced: the database and Alembic agree on an alphanumeric head, but the smoke script's hexadecimal-only filter discards it and exits 31 with `ALEMBIC_HEAD_COUNT_INVALID=0`.
  - Scope: revision parsing plus executable regression tests. No migration, panel/API behavior, node, VPN, routing or firewall change.
  - Public release remains pending merge/tag/release and artifact verification. The owner-authorized limited deployment passed the required rollout gates; no overall completion claimed.
  - Local evidence: six executable Bash-stage regressions pass after four expected failures against the unchanged hexadecimal filter; Bash syntax and backend/test compilation pass.
  - Earlier Windows suite: 299 tests, 3 failures and 66 errors (missing PyJWT, POSIX-only APIs, executable/permission differences and consequent import errors); complete diagnostics retained privately. The original Linux checkpoint failed the Axios audit. After the dependency prerequisite, final candidate CI run `38386150273` PASS for deployed commit `d569bdcee9d8bedf13ddb2605760ddddde98e124`.
  - Production evidence: fresh application/native database backup and actual temporary-database restore PASS; canary/local/public health, UI and authenticated read-only APIs PASS. The installed smoke helper and its systemd oneshot PASS against the existing migration head. One panel restart loaded release metadata; protected service PIDs/configuration and environment were unchanged. No migration ran.

- `v1.0.38` — [~] VERIFIED_PRODUCTION / PUBLICATION_PENDING — `PVN-1023` frontend dependency security update.
  - Fresh baseline CI fails the production dependency audit on the locked Axios version; existing backend tests, lint and frontend build pass.
  - Scope: Axios `1.19.0 → 1.20.0`, development dependencies brace-expansion `1.1.18 → 1.1.21` and source-map-js `1.2.1 → 1.2.2`; compatible lock updates only. Isolate Axios into an HTTP-client build chunk to preserve the existing 990000-byte gate.
  - Local evidence: clean `npm ci`, production/full `npm audit`, ESLint and Vite build PASS. Largest chunk 940185 bytes. Existing responsive matrix PASS (2 languages × 9 widths × 9 routes), security, quick edit, user/node selector, online truth, Router, panel settings and subscription browser smoke PASS. Initial Quick Edit invocation used its different default port; explicit CI base URL corrected the harness without product changes.
  - This release is a prerequisite for `PVN-1022` smoke-gate correction reserved for `v1.0.39`. Public release remains pending merge/tag/release and artifact verification.
  - Deployed commit `256589921cde80caed819623f046f5fca0d76d0b`; exact-commit CI run `38386074970` PASS. Fresh application/native database backup and actual temporary-database restore PASS. Canary/local/public health, hashed frontend assets and authenticated read-only APIs PASS; one panel restart loaded release metadata. Protected service PIDs/configuration and environment were unchanged. The pre-existing migration-filter smoke defect was retained for the next isolated patch and subsequently fixed by v1.0.39.

- `v1.0.0` — RELEASED — sanitized public baseline.
- `v1.0.1` — RELEASED — responsive/mobile hardening batch + Telegram Node DOWN/UP transition alerts + bilingual screenshots.
- `v1.0.2` — RELEASED — `PVN-111` Responsive Subscription page; CI/Production/asset verification passed.
- `v1.0.3` — RELEASED — `PVN-205` User profile/details + inline quick-edit row.
  - Requested UX shipped: expand a user row for fast edit of traffic limit, expiry, max devices, active state, node assignment, Reset Usage, Apply and Cancel.
  - Username remains intentionally read-only in this patch: safe multi-node rename is tracked separately as `PVN-022`.
  - TDD evidence: 8/8 inline-edit contract tests PASS; 3/3 safe assignment behavior tests PASS; full suite 37/37 PASS.
  - Assignment removal deactivates instead of deleting profiles; stale disabled profiles are re-used when possible; unavailable new nodes are rejected before mutation.
  - Browser evidence: focused Quick Edit smoke PASS in EN/FA at 360/390/768/1440; full responsive matrix PASS for 2 languages × 9 widths × 9 routes; Subscription responsive smoke remains PASS.
  - Sanitized FA/EN desktop/mobile Quick Edit screenshots and bilingual release/UI documentation published.
  - Main release commit `15073b80fe741b418ea7062351bbe1078e4b11ed`; GitHub CI run `35412943040` PASS including browser matrix, secret guard and production build.
  - Production evidence: verified application + native PostgreSQL backup; narrow backend/frontend deploy; local/public health 200; 0 post-deploy HTTP 5xx; Mirza integration traffic continued successfully.
  - GitHub Release `v1.0.3` published with verified artifact SHA256 `82fd4b95f2941ca8aebe323355393ce617f199b470f41930e40244a16ccb12b4`.

- `v1.0.4` — RELEASED — `PVN-025` PVNetwork brand-purity + runtime naming migration.
  - TDD RED recorded: permanent tracked-tree brand guard found legacy source/runtime identifiers before implementation.
  - Source GREEN: zero forbidden tracked-tree identifiers; metadata consistency guard; SQLite upgrade reuse; node tunnel fallback; PVNetwork-owned runtime-path tests.
  - Final local gate: 50/50 unit/governance tests PASS; Python compile, shell/JSON syntax, uv lock, ESLint, production npm audit=0 and Vite production build PASS.
  - Canonical runtime contract: `/opt/pvnetwork-panel`, `pvnetwork-panel.service`, CLI `pvnetwork`, PVNetwork-owned background jobs/timers and PVNetwork-owned backup/restore/smoke/monitor/notifier/healthcheck/config identifiers.
  - Production evidence: verified application + native PostgreSQL backup; parallel canary passed against the live database; atomic nginx cutover completed; previous live app/service retired into the rollback set; local/public health 200; 0 post-cutover HTTP 5xx; 0 Traceback/CRITICAL/FATAL; Mirza integration 2xx continued; canonical service restart count remained 0 after final cutover.
  - Main release commit `56a90462b40500096344fdf105c2c426ba0ac4cb`; GitHub CI run `35417072048` PASS including browser matrix, private-material guard and lifecycle checks.
  - GitHub Release `v1.0.4` published with verified artifact SHA256 `523ba892f33584eaec787a9e4001abe699ba3b2f6c2569a271a900b1e9fa9956`; downloaded asset checksum and tag target re-verified.

- `v1.0.5` — RELEASED — `PVN-026` user-creation node selector.
  - UX contract: Add User exposes all currently available nodes, selected by default; unavailable/draining/maintenance nodes are visible but not selectable.
  - Backend contract: explicit `node_ids` are validated before any user/quota mutation; only desired nodes are persisted and provisioned. Requests that omit `node_ids` keep backward-compatible all-available behavior.
  - Reconciliation contract: explicit assignments remain authoritative; periodic reconciliation and automatic new-node deployment may repair/provision legacy fallback users but must never widen an explicitly selected node set.
  - TDD evidence: test-only commit `9d6c9183d39a7e2bc0d191e4f1e23024272350c9` reproduced the missing contract with 5 failures + 2 errors; implementation commit `dbd4d887fba16e44371f64df407892535a3e00d3` turned the focused contract green. A second RED caught automatic new-node assignment widening; fix commit `3caf9f4c7140e0460f7534781af1304b4ae758b9` preserves explicit assignments and provisions only legacy users without assignment rows.
  - Verification: full Python unit/governance 59/59 PASS; focused Production-source assignment tests 12/12 PASS; compile/shell/JSON/uv-lock, ESLint, Vite production build and runtime npm audit PASS; largest JS 733926 bytes within budget. Browser node-selector smoke PASS in EN/FA at 360/390/768/1440; full 2-language × 9-width × 9-route matrix, Quick Edit and Subscription regressions PASS.
  - Exact-head GitHub CI run `35426637297` PASS, including browser matrix, private-material guard and lifecycle checks.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.5-pvn026-20260919-063026`; application archive and native PostgreSQL dump both passed integrity verification before mutation.
  - Production deployment: exact commit `3caf9f4c7140e0460f7534781af1304b4ae758b9` passed PostgreSQL/API/UI/Push/OpenAPI canary gates on port 19002, then Nginx was switched atomically while only `pvnetwork-panel.service` was restarted on the canonical 19001 runtime.
  - Post-deploy evidence: local/public API and UI 200, JS/CSS assets 200, Push 200, CreateUser OpenAPI exposes `node_ids`, DB remained 68 users / 4 nodes / 264 assignments, changed tracked files were hash-identical to the tested commit, `REAL_ERRORS=0`, `HTTP_5XX=0`, Mirza continued with 2xx traffic, and the canary was retired after cutback to 19001.
  - Documentation checkpoint: sanitized EN/FA desktop/mobile node-selector screenshots and bilingual README/UI-guide/release-note updates prepared; no live customer/infrastructure data is used.
  - Release completion: PR #24 merged as main commit `e8ac5c531bf84fe3552c302ebc9ed8bbbb3d2cbd`; main CI run `35427077332` PASS including browser matrix and private-material guard; annotated tag `v1.0.5` resolves to the same merge commit.
  - GitHub Release `v1.0.5` published with `pvnetwork-panel-v1.0.5.tar.gz` and checksum asset. Post-publish download verification PASS: artifact SHA256 `85f9634911af9998a35d01c37565c08bf865d24c7f3bf196238973b95f2af301`, VERSION `1.0.5`, zero forbidden private-file extensions and no real `.env`.

- `v1.0.6` — RELEASED — `PVN-027` consistent online-user truth across Dashboard and Users.
  - Production discrepancy: User Management counted fresh central `active_sessions`, while Dashboard summed direct Node online counts. Read-only Production diagnosis showed central unique users=6 while a shared central+direct snapshot resolved 8 current PVNetwork users; two additional direct USA profiles were unmapped/orphan clients and are intentionally excluded from the global user count. One Node direct usage poll was unavailable.
  - Safety contract: shared presence is display/observability only. It never creates/updates `active_sessions`, does not loosen device limits, and does not change acquire/heartbeat/release enforcement. Raw per-node online/session metrics remain available on Node cards.
  - TDD RED commit `f81f9005aced1234c79b20bd7660eac59b54a00e` reproduced the missing shared-truth module/contract. Implementation checkpoint `22420052ad7467a5b312ea3754dafac3433bac00` added the shared display presence service, direct-node fallback/cache, Users wiring and Dashboard shared summary.
  - Merge semantics: fresh central session counts remain authoritative detail; direct node presence fills missing users and is deduplicated by current PVNetwork user UUID. Exact node-name suffix parsing preserves hyphenated usernames/node names; unknown/orphan clients do not inflate the global total. Transient node failures preserve central truth and may use a bounded 30-second stale direct snapshot.
  - Local verification: 67/67 Python unit/governance tests PASS; focused online/assignment/Quick Edit regression 28/28 PASS; compile/shell/JSON/uv-lock, ESLint, production build and runtime npm audit PASS; largest JS 734101 bytes within the 768000 budget.
  - Browser verification: dedicated online-truth smoke PASS in EN/FA at 390/1440 with raw Node counts intentionally summing to 5 while Dashboard and Users both must show shared unique total 3; full responsive matrix PASS for 2 languages × 9 widths × 9 routes; Quick Edit PASS; Add User Node Selector PASS; Subscription responsive smoke PASS.
  - Sanitized bilingual release notes and mock-only EN/FA desktop/mobile screenshots prepared under `docs/images/v1.0.6`; ROADMAP/README/CHANGELOG and release metadata are aligned on v1.0.6.
  - Exact-head PR #26 CI run `35428670099` PASS on commit `2f9caa4c2f721c4bb5477dfc6fb6bc14b7ca5698`, including the dedicated online-truth browser smoke, full responsive matrix, private-material guard and lifecycle checks.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.6-pvn027-20260919-071519`; app archive and native PostgreSQL dump passed tar/`pg_restore -l` integrity verification before mutation.
  - Production deployment: exact commit `2f9caa4c2f721c4bb5477dfc6fb6bc14b7ca5698` passed API/UI/PostgreSQL/shared-presence canary gates on 19002. Nginx was atomically switched to the canary while only `pvnetwork-panel.service` was restarted on canonical 19001, then traffic was returned to 19001 and the canary retired.
  - Post-deploy evidence: Users and Dashboard both reported the same current unique online-user total (9 at verification time) while central hooks accounted for 7 and direct fallback supplied 2; `active_sessions` row count was unchanged by presence reads. DB remained 68 users / 4 nodes / 264 assignments; key runtime source parity 9/9 and built `frontend/dist` parity were exact; public UI/assets 200; unauthenticated protected API 401; 11/11 sampled Mirza requests were 2xx; `HTTP_5XX=0`; `REAL_ERRORS=0`; canonical service `NRestarts=0` after cutback.
  - Runtime housekeeping discovered during the authorized security review: stale Nginx `/sub-clients/` alias still referenced the removed predecessor app path. It was backed up, migrated to `/opt/pvnetwork-panel/frontend/sub_clients/`, validated with `nginx -t`, reloaded without panel restart, and the referenced asset returned HTTP 200.
  - Release completion: PR #26 merged as main commit `cc1cc9df3e6b5a23d6c63f64496bdcdbd7a0ae6c`; main CI run `35429229023` PASS including browser matrix, private-material guard and lifecycle checks; annotated tag `v1.0.6` resolves to the same merge commit.
  - GitHub Release `v1.0.6` published with source artifact + checksum. Post-publish download verification PASS: SHA256 `c4e98371c0b1ebc3279c5a8f6016b8492bb35e39453caee4cfcebc5e0b04a80e`, VERSION `1.0.6`, zero forbidden private-file extensions, and tag target re-verified.

- `v1.0.7` — RELEASED — `PVN-031` online-presence snapshot synchronization hotfix.
  - Production follow-up to `PVN-027`: Dashboard and User Management already share the same presence algorithm, but independent polling can still land on adjacent live samples.
  - Contract: one process-wide short-lived presence snapshot, a lightweight role-scoped `/users/presence` endpoint, and 1-second User Management presence refresh; no writes to `active_sessions` and no device-limit/enforcement changes.
  - TDD RED reproduced both defects: repeated presence calls repolled nodes and User Management lacked a lightweight presence endpoint. GREEN adds snapshot reuse plus a lightweight presence poll while the full user list refreshes separately at a slower cadence.
  - `PVN-028` security-hardening WIP is preserved separately and deferred to v1.0.8 so this hotfix remains the only Production-visible task in v1.0.7.
  - Verification: exact behavior commit `3b2145e5df9254f0416db88200f176cb007859f1` passed GitHub CI run `35430485225`, including unit/governance, production build, runtime audit, full browser matrix and private-material guards.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.7-pvn031-20260919-075424`; app archive and native PostgreSQL dump passed integrity verification before mutation.
  - Production deployment: exact tested stage passed API/UI/DB/shared-snapshot canary gates on 19002. Nginx was switched atomically to canary while only `pvnetwork-panel.service` restarted on canonical 19001, then traffic returned to 19001 and canary was retired.
  - Production consistency proof: eight consecutive authenticated checks on canonical 19001 reported identical `presence`, Users-row and Dashboard unique-user totals with matching shared `sample_time` on every iteration (9/9/9 at verification time).
  - Post-cutover: relevant runtime source/dist hashes match the tested stage, local/public health 200, `REAL_ERRORS=0`, `HTTP_5XX=0`, sampled Mirza requests remain 2xx and canonical service `NRestarts=0`.
  - Release completion: PR #27 merged the behavior; PR #28 merged sanitized bilingual release evidence. Final main commit `f731a8e8c6fc0e69034e256df4bb2e875ec3a460`; final main CI run `35431060445` PASS including full browser matrix and private-material guard.
  - GitHub Release `v1.0.7` published at `https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.7`; tag resolves exactly to final main commit. Downloaded source asset SHA256 verified as `b7834159dfb0a1189f5ae331fd8985d61236576cbff08f68b90ca147e1e15ef5`, VERSION `1.0.7`, with no forbidden private-file extensions.

- `v1.0.8` — RELEASED — `PVN-028` Production security hardening from the authorized 2026-09-19 review.
  - Scope: dependency remediation + CI `pip-audit`/`bandit`; main-admin one-way password hash migration; SSH host-key pinning/verification; Production OpenAPI/Redoc reduction; security headers; login-specific throttle; AnyConnect secret-file permissions; inventory-first reversible firewall policy.
  - Safety boundary: no firewall apply, SSH lockout risk, VPN/tunnel/Xray mutation or credential cutover occurs until rollback and alternative access are proven. Existing security WIP was preserved before the v1.0.7 hotfix and resumed in isolated `release/v1.0.8`.
  - Local implementation gate: 84/84 Python unit/governance tests PASS; admin-password migration and SSH pinning have dedicated behavior tests; Python dependency audit reports zero known vulnerabilities; Bandit Medium/High gate PASS; shell/JSON/compile/uv-lock, ESLint/build and runtime npm audit PASS; largest JS 735270 bytes under the 768000 budget.
  - Browser gate: online-truth, full EN/FA responsive matrix (2 languages × 9 widths × 9 routes), Inline Quick Edit, Add User Node Selector and Subscription smoke tests all PASS. Sanitized EN/FA SSH-pinning screenshots were generated from mock-only data.
  - Host-filter design was corrected after Production inventory: existing tunnel/NFQUEUE/source-specific INPUT rules remain ahead of the final PVNetwork allow/drop chain; WireGuard/OpenVPN/Xray/tunnel configuration itself is not modified. Applying the chain requires an explicit allowlist, verified rules snapshot and timed automatic rollback until health is confirmed.
  - Final exact-head CI: commit `f9f2f39f6b80483e09f0678dc16bb47d8c82c81e`, GitHub Actions run `35433520555`, PASS including dependency/static security audits, unit/governance, frontend build/runtime audit, full browser matrix, secret/private-material guard and lifecycle checks.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.8-pvn028-20260919-084536`; application archive, native PostgreSQL dump, Nginx configuration and IPv4/IPv6 firewall snapshots were captured before mutation; tar and `pg_restore -l` verification PASS.
  - Production deployment: exact tested v1.0.8 stage was validated on canary 19002, then public Nginx traffic was switched to canary while canonical 19001 was upgraded. Only `pvnetwork-panel.service` restarted; VPN/Node/Xray/tunnel services were not restarted. Public traffic returned to 19001 after health passed and the canary was retired.
  - Production security evidence: main-admin plaintext env key removed and bcrypt hash retained with `.env` mode 0600; `/openapi.json` and `/redoc` return 404; `/healthz` and public UI return 200; HSTS/CSP/nosniff/frame/referrer/permissions headers are present; public Chromium render has zero console/page errors. DB remained 68 users / 4 nodes / 264 assignments; 372/372 tracked Production files match exact release head.
  - Firewall rollout: inventory-derived allowlists were applied behind a timed rollback gate, preserving OpenVPN/Xray/X-UI/Hedioum/listeners. A confirm-parser defect was caught during live verification, rollback was safely cancelled only after health passed, TDD reproduced RED and fixed GREEN, and the final `pvnetwork-firewall-boot` apply→health→confirm path passed end-to-end. `pvnetwork-firewall-hardening.service` is enabled/persistent; no rollback timer remains; OpenVPN retained 3 live sessions; `REAL_ERRORS=0`, `HTTP_5XX=0`, and sampled Mirza traffic remained successful.
  - Frontend lifecycle regression guard: Production blank-page root cause was a build-time base-path mismatch (`/panel/` vs live `URLPATH`). The live frontend was rebuilt atomically without a service restart, public Chromium rendered with zero errors, and installer/update builds now pass the live URLPATH explicitly plus smoke-test asset-base verification.
  - Release completion: PR #30 merged as main commit `fd9afb4cf37ee862027a794a252a30a86f85fb78`; main CI run `35434082025` PASS including security audits and full browser matrix; annotated tag `v1.0.8` resolves exactly to that merge commit. GitHub Release `v1.0.8` published with source artifact + checksum; post-publish download verification PASS, SHA256 `d98fbdda5c3efd23c9b6fe47ca157ff2185231b710a3e7e441b950d3c73d0880`, VERSION `1.0.8`, zero forbidden private-file extensions.

- `v1.0.9` — RELEASED — `PVN-029` opt-in Router/OpenVPN compatibility on an isolated listener/profile; normal certificate-only OpenVPN remains the default and is not modified.
  - Release scope: per-Node opt-in Router/legacy listener on a separate port/subnet; certificate + password dual authentication; per-user/per-node verifier-only credentials; dedicated Router profile generation; capability upgrade detection; Router health/presence visibility with cross-listener Common Name deduplication.
  - Verification: exact-head branch CI run `35458976053` PASS and PR #32 CI run `35459640868` PASS; final behavior merged as main commit `6aa55f20b33a3a8ebc2633254e1ab19ea2248c1f`, with main CI run `35459813811` PASS including 123 unit/governance tests, Router safety contracts, real dual-auth OpenVPN handshake, frontend build/audit/bundle budget and full browser smoke matrix.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.9-pvn029-20260919-180252`; application archive and native PostgreSQL dump passed tar/`pg_restore -l` verification before mutation; Nginx and firewall snapshots were also captured.
  - Production deployment: additive Alembic migration `d3e4f5a6b7c8` applied successfully; exact main tree deployed with 399/399 tracked-file parity and zero frontend-dist differences. Public traffic was cut to the validated 19002 canary while canonical 19001 was updated, then returned to 19001. Only `pvnetwork-panel.service` restarted; normal OpenVPN PID `1022714` and `server.conf` hash remained unchanged.
  - Production Router safety: the temporary canary secondary listener had zero Router sessions and was disabled after validation; `openvpn-server@pvnetwork-router.service` is inactive and port 1195 is closed by default. Node capability remains detectable, while central Router config/credential tables are empty until an administrator explicitly opts in.
  - Post-deploy evidence: local/public `/healthz` reports `1.0.9`; public UI and assets return 200; public Router API is present and protected (401 unauthenticated); public Chromium render returns HTTP 200 with zero console/page errors; DB remains 68 users / 4 nodes / 264 assignments; `REAL_ERRORS=0`, `HTTP_5XX=0`, panel `NRestarts=0` and normal OpenVPN remains active.


- `v1.0.10` — RELEASED — `PVN-030` backward-compatible migration of PVNetwork-owned protocol/token aliases.
  - Release scope: newly issued API tokens use `pvn_` while existing `ovp_` tokens remain accepted; Node integrations accept both `X-PVNetwork-Node-Key` and legacy `X-OV-Node-Key`; mismatched dual headers are rejected with HTTP 400; PVNetwork-injected Node helper aliases migrate from `_ov_*` to `_pvnetwork_*` during Node upgrade.
  - Upstream compatibility boundary: `primeZdev/ov-node`, `/opt/ov-node` and `ov-node.service` remain unchanged; existing Nodes do not require immediate upgrade and normal certificate-only OpenVPN remains untouched.
  - Verification: focused TDD compatibility tests plus 127/127 Python tests passed locally; dependency/static security audits, frontend lint/build/runtime audit, bundle budget and the complete browser matrix passed. PR #34 exact-head CI run `35492644546` PASS; behavior merged as main commit `84d6b1e8bcafad6b815aafe7d093396a86a5be39`; exact main CI run `35492790042` PASS.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.10-pvn030-20260920-055659`; application archive, native PostgreSQL dump/restore test, Nginx and IPv4/IPv6 firewall snapshots and SHA256 integrity checks passed before mutation.
  - Production canary: exact main tree was built with the live URL path and validated on 19002. Legacy header 200, new header 200, equal dual headers 200 and conflicting dual headers 400. Public Nginx traffic was switched to the validated canary while canonical 19001 was updated, then returned to 19001 and the canary was retired.
  - Production deployment: exact release tree deployed with 403/403 tracked-file parity and zero frontend-dist mismatches. Only `pvnetwork-panel.service` restarted; normal OpenVPN PID `1022714` and `server.conf` SHA256 `4fe892bb014b2ce656c22dd65551f7946056ae2d23d0eed1b6b834a31653d708` remained unchanged, and the Node service was not restarted by this rollout.
  - Post-deploy evidence: local/public `/healthz` reports `1.0.10`; public UI and built asset return 200; deployed header compatibility matrix is 200/200/200/400; DB remains 68 users / 4 nodes / 264 assignments; `REAL_ERRORS=0`, `HTTP_5XX=0`, panel `NRestarts=0` and normal OpenVPN remains active.
  - Next Production priority is a fresh online-count regression task because the owner still observes an incorrect online total on the live server despite the earlier `PVN-027`/`PVN-031` work; that historical work remains closed and is not silently reopened.

- `v1.0.11` — RELEASED — `PVN-033` live online-user truth correction.
  - Root cause: a successful Node `/sync/usage` sample with zero clients returned `data=null`, which the display fallback misclassified as a failed poll and could preserve stale online state for the stale-grace window. A second mismatch came from raw Node client totals including orphan/unknown Common Names that no longer map to a managed panel user.
  - Fix: successful zero-client samples are now treated as fresh empty snapshots; global/user counts remain unique managed PVNetwork users; per-Node Dashboard counts use `managed_online_by_node`; orphan clients are exposed only as diagnostics and do not inflate panel-user totals. Device-limit/session enforcement remains unchanged.
  - Verification: exact main CI run `35498094722` PASS; focused online-truth tests PASS; Production canary on 19002 returned `1.0.11`, UI/assets 200, zero-client Nodes reported 0, and the orphan USA client was excluded from managed-user counts.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.11-pvn033-20260920-084307`; application archive plus native PostgreSQL dump/restore-list verification and Nginx/firewall snapshots passed before mutation.
  - Production deployment: Nginx was temporarily switched to the validated 19002 canary while canonical 19001 was updated, then returned to 19001 and canary retired. Exact release tree parity is 409/409. Only `pvnetwork-panel.service` restarted; normal OpenVPN PID/config and Node PID were unchanged during rollout.
  - Post-deploy evidence: local/public `/healthz` reports `1.0.11`; public UI/assets return 200; DB remains 68 users / 4 nodes / 264 assignments; Production presence sampled 7 managed online users with 1 unmapped/orphan client excluded and no failed Nodes.

- `v1.0.12` — RELEASED — `PVN-032` guarded runtime main-admin/panel-path settings.
  - Implementation: current-password re-authentication; hash-only password persistence; generation-bound main-admin JWT rotation; TOTP-preserving username migration; five-minute old-path 307; detached candidate build/canary on 19002; atomic switch and automatic rollback.
  - Isolation: the worker restart allowlist contains only `pvnetwork-panel.service`; OpenVPN, Router compatibility listeners, `ov-node.service`, Nginx, profiles/certificates/routing and active VPN tunnels are outside the mutation path.
  - Verification: 181/181 Python tests PASS after rollout-guard regressions; exact-head PR CI and merged-main CI both PASS, including dependency/static security audits, real Router OpenVPN dual-auth handshake, frontend build/budget, browser matrix and secret/private-material guard.
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.12-pvn032-20260920-213040`; source/config snapshots, firewall/Nginx evidence and native PostgreSQL dump were checksum/list verified before final rollout validation.
  - Production evidence: canonical `/healthz` reports `1.0.12`; local/public UI and assets return 200; authenticated Security and Panel Settings APIs return 200; DB remains 68 users / 4 nodes / 3 admins. The live path itself was not changed because no new owner-selected Production target path was supplied; the feature is available from authenticated Security Settings.
  - VPN isolation evidence: normal OpenVPN PID remained `1022714`; `/etc/openvpn/server/server.conf` SHA256 remained `4fe892bb014b2ce656c22dd65551f7946056ae2d23d0eed1b6b834a31653d708`; Router compatibility config SHA256 remained `17c4229f8ec8c81adc21c71706dd037768e06318c9411ca870391a42034034ad`.
  - Rollout guard: a pre-existing healthcheck used POST against the Node's GET-with-JSON `/sync/status` contract and caused false `ov-node.service` restarts. It now uses GET; the installed helper, an explicit healthcheck, and the next real timer run all returned success with Node PID stable at `1306704` and OpenVPN PID unchanged. The smoke checker also stopped sourcing secret-bearing `.env` and now validates 98 effective FastAPI routes via the in-process schema.
  - Release completion: annotated tag `v1.0.12` resolves to final main `56119fc2301f960156b4b2b4f2d047bc53b62cda`; GitHub Release `392590682` published with source artifact + SHA256. Public re-download verification PASS; artifact SHA256 `f8bfc02b74ff1784dd18a81c7e3adf9d0e7bbb2ee255f4a36e36dbc916ef1465`, 524 archive entries.
  - Rollout incident: after validation, the canary was stopped while Nginx still referenced `19002`, causing a brief public HTTP 502. Root cause was ordering in the manual release cutback, not panel/OpenVPN failure. Nginx was restored to canonical `19001` with `nginx -t` + reload and public `/healthz`, panel root and `/users` all returned 200; no panel/Node/OpenVPN restart was required for the 502 repair. This is the direct regression input for `PVN-894` / v1.0.13.

- `v1.0.13` — RELEASED — `PVN-894` fail-closed Production canary retirement.
  - Guard contract: refuse canary retirement while active Nginx site still references `19002`, canonical `19001` is missing, `nginx -t` fails, the validated site cannot be reloaded into Nginx, local canonical health is not 200, or public health is not 200.
  - TDD/review: proxy parser, health, CLI, installer, explicit-site and Nginx-reload ordering were driven RED→GREEN. Final focused guard suite 13/13 PASS; full local Python/governance suite 195/195 PASS; exact PR CI and exact merged-main CI both PASS including security audit, real dual-auth OpenVPN handshake and browser matrix.
  - Pre-merge live verification: Production returned `CANARY_RETIRE_SAFE=YES`; a copied Nginx site rewritten to 19002 returned `CANARY_RETIRE_SAFE=NO` with exit 1. Self-review then strengthened the guard so it requires an explicit site, validates canonical/no-canary state, performs the Nginx reload itself, and only then checks local/public health.
  - Rollback point: `/var/backups/pvnetwork-panel/20260920-223158` passed source/DB/env SHA256 verification, native PostgreSQL restore-test and `pg_restore -l`; rollout evidence is under `/root/pvnetwork-deploy-backups/v1.0.13-pvn894-20260920-223158`.
  - Production rollout: exact merged main `7923b88854afcae80cc68edae53081c095949f5f` was built and verified as a 19002 canary (`1.0.13`, UI/users/assets 200), public traffic was moved to that canary, canonical 19001 was updated and only `pvnetwork-panel.service` restarted.
  - Canary retirement: Nginx site was returned to 19001; installed guard itself validated syntax/site, reloaded Nginx and returned `CANARY_RETIRE_SAFE=YES`, canonical/public HTTP 200. Only then was the exact canary PID stopped. After retirement, public `/healthz`, `/panel-example` and `/panel-example/users` all remained 200 with health version `1.0.13`.
  - Isolation evidence: Node PID stayed `1306704`, normal OpenVPN PID stayed `1022714`; normal config SHA256 remained `4fe892bb014b2ce656c22dd65551f7946056ae2d23d0eed1b6b834a31653d708` and Router compatibility config SHA256 remained `17c4229f8ec8c81adc21c71706dd037768e06318c9411ca870391a42034034ad`. Final Production smoke PASS with 98 routes, DB/Alembic/timers PASS and 68 users / 4 nodes / 3 admins. Immutable tag/artifact publication + public re-download SHA verification remain the final gate.
  - Safety boundary: guard may reload Nginx after validating the canonical site, but never stops the canary itself and does not restart panel/OpenVPN/Node. Canary termination remains an explicit operator action only after PASS.
  - Release completion: final main `ca6935881bae6262b3944c1fad5b3fc1897f3859`; GitHub Release `392603827`; public re-download verification PASS with SHA256 `56dd6ac517d2ae63009615e3571b24ae0442ab5b01d22e8d5ddc5a837f8d7106`, VERSION `1.0.13`, 528 entries and zero forbidden private-file extensions.

- `v1.0.14` — RELEASED — `PVN-585` security regression.
  - Reproduced/fixed: canonical loopback-proxy client-IP parsing for allowlist self-lockout; API-token rejection from interactive main-admin security operations; API-token prefix allowlist (`pvn_` / `ovp_` only); exact API-prefix scope classification replacing substring matching.
  - Verified-safe controls: JWT tamper/expiry/main-admin generation, disabled delegated-admin stale sessions, identifier/ownership boundaries, panel status-token replay, SQL parameterization guard, protected-route inventory, secret redaction, exact-origin CORS, bearer-only CSRF posture, React XSS escaping and sensitive-file modes.
  - Permanent gates: focused Python security suite, mocked Chromium XSS smoke, credential-free GET-only Production security probe, existing dependency/Bandit/OpenVPN/browser/secret gates preserved. PR #43 exact-head CI run `35545727525` PASS; merged runtime main `d3a4e9d6f7c0714e1dcfc33c880f336fb538a846` main CI run `35546049186` PASS.
  - Production rollback/canary: verified backup `20260920-235940` passed checksum and PostgreSQL restore-list validation. Exact merged-main canary on 19002 reported v1.0.14 and public UI/API 200; canonical 19001 was upgraded, `pvnetwork-canary-retire-guard` returned `CANARY_RETIRE_SAFE=YES`, then canary retirement left public health/panel/users at 200 with zero observed 502 recurrence.
  - Production security evidence: credential-free read-only probe PASS (health 200, docs/OpenAPI 404, protected routes 401, headers/CORS/file-mode checks); full panel smoke PASS with 98 effective routes, Alembic/DB/timers PASS; synthetic loopback login throttle reached 429 at configured limit 10 with `Retry-After: 60`. Node service identity stayed unchanged and both normal/Router OpenVPN config hashes stayed unchanged.
  - Operational observation: during the rollout window, the pre-existing periodic usage/limit lifecycle independently disabled an eligible user and the Node's existing status-change handler restarted the normal OpenVPN service. Timeline and code-path evidence attribute this to `enforce_user_limits -> /sync/user -> restart_openvpn_service`, not to the v1.0.14 deployment; no OpenVPN config mutation occurred and no later restart was observed. Removing whole-service restarts from user lifecycle is deferred to the existing service-preservation/network-regression stream (`PVN-376` / `PVN-398`) rather than expanding PVN-585.
  - Release completion: final main `d75a871f3d792e58c9266fb4f574431d25865a16`; final main CI `35547142749` PASS; GitHub Release `392623305`; public re-download SHA256 `1f67a1b11bb33391f86ec1bf3da574af40ea99812d3005955c6098de8f4802b9` PASS; VERSION `1.0.14`, 540 entries, forbidden private files 0.

- `v1.0.15` — [x] RELEASE CANDIDATE VERIFIED — `PVN-376` / `PVN-398` per-user OpenVPN lifecycle service preservation.
  - Reproduced Production defect: legacy Node `change_user_status()` restarted `openvpn-server@server` for a single user, and the live Delete path depended on a missing interactive installer.
  - Implemented contract: Enable/Disable/Delete contain no whole-service OpenVPN restart; Disable/Delete disconnect only the exact target CN through the management socket; Delete uses EasyRSA directly, regenerates/publishes CRL atomically, cleans only target leaf artifacts, and retries safely after a prior revoke/CRL-publish interruption.
  - Compatibility hardening: the injected legacy-Node lifecycle block is self-contained, idempotent and does not depend on a pre-existing `_safe_name` helper. PR #45 and legacy hotfix PR #46 both passed exact-head CI before merge; merged-main CI also passed before the Production retry.
  - Production verification: rollback source/DB/env checks passed; canonical panel reports `1.0.15`; the final lifecycle patch compiled and the Node service restarted without restarting normal OpenVPN; a unique synthetic CN completed Activate -> Disable -> Delete, CRL remained OpenSSL-valid, normal OpenVPN PID/config hash remained unchanged, and public panel health/root/users stayed HTTP 200 after canary retirement.

- `v1.0.16` — RELEASED — `PVN-022` safe multi-node username rename.
  - Code contract: durable per-user job/lock, all-node staging, pre-commit rollback, atomic central name cutover, immediate old-CN revoke/delete, retryable `cleanup_pending`, and no normal OpenVPN restart.
  - Identity contract: UUID/accounting/node assignments and UUID-bound AnyConnect + Router/MikroTik credentials remain stable; Quick Edit username remains read-only and Rename is a dedicated workflow.
  - Hotfixes during candidate hardening: legacy Node upgrade with rename identity route and legacy Node import without trailing comma (both CI-verified before merge).
  - Tag `v1.0.16` points at merge `ac8db0cead35241d653d6b58eb995f9b92ca84ca`. Release artifact `pvnetwork-panel-v1.0.16.tar.gz` published with SHA256 checksum asset.
  - Production deployment was authorized by the owner together with v1.0.17 (single narrow rollout of main `v1.0.17` containing both patches); deployment evidence is recorded under v1.0.17. Owner follow-up: a real-traffic synthetic rename remains recommended before relying on the workflow operationally.

- `v1.0.37` — RELEASED — `PVN-1021` renewal spam root fix + stable table columns.
  - The true every-few-minutes spam root: renewal keys were stripped from `old_node_alerts` but still present in the `current` side passed to the generic transition builder, so each monitor tick re-fired every renewal alert as "new". Both sides now exclude `renew:` keys (`node_alerts_only`); the 24h digest is the only renewal channel.
  - Table stability: attempted `table-layout:fixed` broke the Quick-Edit smoke (CI caught it twice); final approach is fixed min-widths on volatile cells (speed 150px, per-direction 64px tabular-nums) with nowrap — digits changing can no longer move other columns.
  - Deployment note: additive asset copies left stale NodeSparkline chunks; the live index references `NodeSparkline-DS2XUaTN.js` (contains the up series) and stale chunks were removed after verification. Live digest age at check: ~90 minutes (no re-fire).
  - Release completion: CI PASS on `dc9eed4`; tag `v1.0.37`; GitHub Release `396830733` with artifact + SHA256; production at `1.0.37` with 0 errors.

- `v1.0.36` — RELEASED — `PVN-1020` realtime rolling-window rates + backup retention.
  - Accuracy fix: OpenVPN status counters refresh every 10s, so 1–2s deltas oscillated between zero and spikes; rates now use a rolling window (newest vs oldest sample ≥10s old, ≤35s cap, 48-sample deque) → stable genuine realtime averages.
  - Sparklines: upload plotted alongside download (dashed amber over the filled download area); speed cells fixed at 148px with 62px min per direction so the users table never resizes.
  - Backup retention: `security_settings.backup_retention_days` (default 10, 0 disables), migration `h0a1b2c3d4e5`, exposed through the security settings API, editable from the Backup panel (save on blur/Enter), enforced by `_apply_retention` after manual creation and on the list endpoint (scheduled path).
  - Release completion: three CI iterations caught stale assertions (window guard string, JS-style chr replace in a python test) — fixed; final CI PASS on `b1fa754`; tag `v1.0.36`; GitHub Release `396805525` with artifact + SHA256.
  - Production deployment: DB backup (64 tables) → 24-file delta + migration (retention=10 confirmed in live table) → frontend switch → panel restart; `/healthz` 200 `1.0.36`; live rate test after ~25s of window build shows realistic split rates for 9 users (e.g. 322 Kbps↓ / 958 Kbps↑); server backups older than 10 days already purged (0 found — existing set was within 10 days, 17 remain); 0 errors.

- `v1.0.35` — RELEASED — `PVN-1019` presence rate-dict hotfix.
  - Live defect: /users/presence returned 500 from the moment v1.0.33 shipped split-rate dicts (endpoint still did float(rate)) — this is why live speeds never showed in the panel UI. Fixed with dict passthrough + isinstance guard; production verified all presence requests 200 after deploy.
  - Release completion: CI PASS on `3f4d7b2`; tag `v1.0.35`; GitHub Release `396787155` (the tar asset landed in a partial `starter` state and was deleted/re-uploaded before verification); public re-download SHA256 PASS (`7f9d773f66911db8ee1ab980fb08dbdffed63cce53fb0ce8161d5c742c98512a`).
  - Production: hot-deployed before tagging (single file); `/healthz` 200; presence 500s stopped immediately; unrelated services untouched.

- `v1.0.34` — RELEASED — `PVN-1018` stable speed column + chart units + daily renewal digest.
  - Users table: dedicated Speed (↓/↑) column (always visible online, 0 Kbps idle, cyan/amber, phone-stacked); inline name chip removed; colSpans updated.
  - Charts: node rates are bytes/s — dashboard area chart and node sparklines now ×8 so the bits/s axis matches the hero total (fixes 300 Mbps total vs ~26 chart).
  - Renewals: single consolidated Telegram digest per 24h (renewal_digest_at persisted in monitor state); per-tick burst sender removed.

- `v1.0.33` — RELEASED — `PVN-1017` split per-user speeds + node sparklines.
  - Node side (owner-authorized): idempotent additive patch `PVNETWORK_USERS_RX_TX_SPLIT_V1` applied on USA/Germany/Turkey2 via SSH (each backed up `*.pvn1017.bak`, py_compile verified, ov-node restarted — OpenVPN untouched, all nodes active; Turkey2 needed an indentation repair caught by py_compile before restart). Finland node (co-hosted) already upgraded in a later deploy.
  - Panel: user_live_rates now computes down/up/total per uuid from users_rx/users_tx deltas; presence exposes the dict; Users table renders separate ↓/↑ chips (cyan/amber, idle hidden).
  - Dashboard: per-node rolling history feeds a lazy recharts sparkline in every node card (per-node accent, shared chunk with the area chart).
  - Subscription renewal permission popup: daily → weekly dismissal.
  - Release completion: first CI run caught a mangled weekly-dismissal comparison — fixed; final CI PASS on `37fa18a`; tag `v1.0.33`; GitHub Release `396756579`; public re-download SHA256 PASS (`d02ff15f1188a90c25623cef623d8a42e94f29f000f0e181e6777575e6686976`).
  - Production deployment: panel v1.0.33 + dist; live split-rate verification through the panel venv returned real per-user down/up (e.g. 641 Kbps↓ / 12.7 Mbps↑); Finland (co-hosted node) patched last so all 4 nodes report rx/tx; `/healthz` 200 `1.0.33`; 0 errors; unrelated services untouched.

- `v1.0.32` — RELEASED — `PVN-1016` live per-user speed + professional charts.
  - Backend: `backend/operations/user_live_rates.py` samples `/sync/usage` per-CN cumulative bytes on every enabled node (parallel executor fetches, 1.6s shared cache), computes per-username B/s deltas with elapsed guards (0.4–30s), maps usernames to uuids and returns bits/s; `/users/presence` exposes `rates_bps_by_uuid` next to the existing presence counts.
  - Frontend: Users table renders a ⚡ rate chip beside each online username (updates every presence poll, idle <1Kbps hidden); dashboard LiveChart replaced by a recharts gradient AreaChart (lazy chunk 355KB, main bundle 982,952 < 990,000; old SVG kept as Suspense fallback).
  - Release completion: first CI run caught a missing `liveSpeedTitle` catalog key (parity gate) and a stray probe script — fixed; final CI PASS on `ab81501`; tag `v1.0.32`; GitHub Release `396715156`; public re-download SHA256 PASS (`1ddaf9a3a46d7351f4e2baf07b95fc0d62d81070f26678324e7719476942ff4c`).
  - Production deployment: backend delta + frontend dist; one panel restart; `/healthz` 200 `1.0.32`; LiveAreaChart chunk deployed; 0 errors; unrelated services untouched.

- `v1.0.31` — RELEASED — `PVN-1015` Vengeance-style skin + speed.
  - Skin: `frontend/src/vengeance-skin.css` loaded last in main.jsx — token overrides only (no position/display/z-index rules), glass surfaces, single amber accent, focus rings, reduced-motion honored; rollback = remove one import.
  - Speed (owner-authorized, host level): nginx gzip_types enabled (JS/JSON/SVG/webmanifest) and a hashed-asset location with `Cache-Control: public, max-age=31536000, immutable`; main bundle measured 981827 → 297078 bytes gzipped; config backed up at `/root/pvnetwork-deploy-backups/nginx-20260925-135947`, `nginx -t` + graceful reload; BBR+fq confirmed already active and persisted in sysctl.
  - CPU note: the reported pinning was the v1.0.28→v1.0.30 Telegram repeat loop (monitor + telegram sends); post-hotfix top shows panel ≈2%, paqet/x-ui unchanged.
  - Release completion: CI PASS on `8dfe2bd`; tag `v1.0.31`; GitHub Release `396662894` with artifact + SHA256 (public re-download verified); Production deployed (backend metadata + frontend dist; served CSS confirmed to contain the skin tokens; live login page screenshot verified). A partial asset cleanup during verification was caught and fully restored from the same verified tar before final checks; `/healthz` 200 `1.0.31`, 0 errors, unrelated services untouched.

- `v1.0.30` — RELEASED — `PVN-1014` renewal-alert repeat hotfix.
  - Live defect (introduced in v1.0.28): renewal keys persisted in monitor state were passed into `build_transition_messages` via `old`, announced as “Resolved” every tick and re-added — endless Telegram loop. Fix: renewal keys excluded from the generic builder (`old_node_alerts`), delivered only through `build_renewal_transition_messages` (silent clear); regression tests pin the wiring and the spam path.

- `v1.0.29` — RELEASED — `PVN-1013` installable panel (PWA) + mobile users-table cards.
  - Contract: web manifest + icon + standalone display served through the assets mount (the first attempt at dist root was shadowed by the SPA catch-all and was fixed in-commit before tagging); Users table becomes stacked cards ≤640px while desktop keeps the table.
  - Release completion: CI PASS on `e49486e` and `996a41f` (assets-mount fix); tag `v1.0.29`; GitHub Release `396626135`; public re-download SHA256 PASS (`6282cf803fa9b99f4521e0bd7cc5a2cff934515b86464da370ab4b2be15534b9`); production redeployed with the fixed build (panel reports 1.0.28 until the next backend metadata delta — the deployed bundle/manifest are the v1.0.29 frontend).
  - Post-deploy: public `/panel-example/assets/manifest.webmanifest` and icon 200; index links the manifest; 0 errors; unrelated services untouched.

- `v1.0.28` — RELEASED — `PVN-202/203` renewal notifications.
  - Contract: expiry stages 7/3/1/0 (nearest stage per run; the final day carries its own key so the today-alert always fires) and traffic thresholds 80/90/100% of quota for active users; delivered through the existing Telegram monitor and transition-dedup state, clearing silently on renewal/reset.
  - Release completion: CI caught the final-day dedup-key collision and it was fixed (final CI PASS on `e0df3f6`); tag `v1.0.28`; GitHub Release `396614547`; public re-download SHA256 PASS (`80bc49ae09ee548a11afeacaa8c7493a68e1539d83f4fa11046d686b9dd44d35`).
  - Production deployment: 20-file delta, panel restart, monitor one-shot re-run PASS; `/healthz` 200 `1.0.28`; renewal keys present in the persisted monitor state; 0 errors; unrelated services untouched.

- `v1.0.27` — RELEASED — `PVN-1001` firewall boot fix + `PVN-540` 2FA recovery codes (owner-directed security batch).
  - Context: the owner approved the full security batch; SSH password authentication was also disabled on the Production host with an owner key (see infrastructure note below).
  - PVN-1001: boot gate accepts socket-activated `ssh.socket`/`sshd.service`; Production re-run passed — `PVNETWORK_FIREWALL_BOOT=PASS` with confirm, allowlist covers every co-hosted listener (mail tunnel, x-ui, xray, OpenVPN), all services active afterwards (panel/nginx/ssh/openvpn/x-ui/ov-node), public panel 200, pre-existing WWCAP NFQUEUE tunnel rules preserved ahead of the allowlist chain.
  - PVN-540: eight bcrypt-hashed one-time recovery codes at TOTP enable (shown once, copy-all), consumable in place of the 6-digit login code, remaining count surfaced, disable clears; migration `g9a0b1c2d3e4`.
  - Release completion: CI PASS on `2c2cc6c`; tag `v1.0.27`; GitHub Release `396601508`; public re-download SHA256 PASS (`781da547e47331217a27e66b6bbeb520e2f30ddcd74422fde31435a0ebcfbe9e`).
  - Production deployment: DB backup (62 tables) → 24-file delta + migration + frontend switch → panel restart → `/healthz` 200 `1.0.27`, 0 errors; `paqet`/`x-ui`/xray PIDs unchanged.
  - Infrastructure (owner-authorized, outside the repo): SSH hardened to key-only root login (`PasswordAuthentication no` + `prohibit-password`) with a 40-minute auto-revert fail-safe that was cancelled only after key login and password rejection were both verified; owner keypair saved locally for handoff, automation key installed for maintenance.

- `v1.0.26` — RELEASED — `PVN-1012` Router password viewable in the admin panel.
  - Contract: `password_ciphertext` (nullable Fernet ciphertext via `encrypt_secret`, keyed from the panel secret — same pattern as AnyConnect) is persisted on generate/rotate; the user Router status endpoint reveals the decrypted password; the admin modal displays it with a legacy-rotate hint; the on-create warning no longer claims the password is shown only once.
  - Migration `f8a9b0c1d2e3` adds the column; legacy rows remain one-time until rotated. Display is limited to authenticated admin/reseller routes.
  - Release completion: three CI iterations — the first correctly caught the model column missing from the Router class and legacy hash-only contracts in three tests, which were updated to the ciphertext contract (encrypted-not-plaintext, decrypt round-trip, admin reveal); final exact-head CI PASS on `47fa85d`; immutable tag `v1.0.26`; GitHub Release `395959229` with artifact + SHA256; public re-download verification PASS (`5f2cbce68672981ff927219f2fe05bebb5ba98695de31f8e8849cb758fde31de`).
  - Production deployment (owner-authorized): fresh PostgreSQL backup (62 tables) at `/root/pvnetwork-deploy-backups/v1.0.26-pvn1012-*`; Alembic upgraded `e7f8a9b0c1d2 → f8a9b0c1d2e3` and `password_ciphertext` confirmed in the live table; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.26`; live bundle contains the stored-password UI; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched.

- `v1.0.25` — RELEASED — `PVN-1011` Router readiness probe + actionable credential errors.
  - Diagnosis of the owner report: `node_router_openvpn` was empty — Router capability never enabled on any node — so every on-create credential request failed 409 and no username/password appeared.
  - Fix: checkbox-tick live probe of selected nodes with inline ready-count or red enable instructions; 409 details translated to actionable messages; 13-language strings; `tests/test_router_readiness_probe.py`; operator enable steps documented in the release notes.
  - Release completion: exact-head CI PASS on `70e08ea`; immutable tag `v1.0.25` pushed; GitHub Release `395927850` published with artifact + SHA256; public re-download verification PASS (`cb3f06eada20cb78bc17fd94c7ee8e10573091c22a3c2b480edd99a4c8e795a6`).
  - Production deployment (owner-authorized): 19-file metadata delta + admin frontend dist (atomic switch); one `pvnetwork-panel.service` restart (template refresh only). Post-deploy: `/healthz` 200 `1.0.25`; live bundle `index-Cmj7K8qW.js` contains the probe/error-translation code; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched. Remaining owner action: enable Router capability on at least one node (Nodes → Router/MikroTik → Preflight → Enable) to see real credentials.

- `v1.0.24` — RELEASED — `PVN-1009` subscription runtime revived + MikroTik on-create panel fixed.
  - Defect 1: since v1.0.8 the strict CSP blocked every inline script on /sub (renewal countdown stuck, no language/theme, dead QR overlay); nginx served the QR library as octet-stream (types{} override), making it unexecutable under nosniff.
  - Fix 1: path-scoped `SUBSCRIPTION_INLINE_CSP` adds 'unsafe-inline' for scripts on /sub only (BASE_CSP unchanged elsewhere); QR library now backend-served at /sub-assets/qr/ with a proper MIME; nonce migration registered as PVN-1010.
  - Defect 2: POST /users/ returned only the name, so the Router on-create results panel was unreachable.
  - Fix 2: response is {name, uuid} (single consumer; legacy fallback by name lookup); results panel shows node server address, per-node Router profile download and a built-in MikroTik/RouterOS tutorial in 13 languages (plain-text render — the raw-HTML-sink security gate rejected the initial dangerouslySetInnerHTML implementation and it was rewritten as pre-line text).
  - Release completion: two CI iterations caught by the gates (stale vendored-path assertion in the v1.0.23 QR test; the raw-HTML-sink security test) were fixed; final exact-head CI PASS on `53f522b`; immutable tag `v1.0.24` pushed; GitHub Release `395909055` published with artifact + SHA256; public re-download verification PASS (`29d34494bc07d92150eae0743593138ec78a33671b4310bf6b197a4c1d77aca6`).
  - Production deployment (owner-authorized): 24-file backend/template delta + admin frontend dist; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.24`; QR asset publicly served by the backend with `Content-Type: text/javascript` (nginx untouched); 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched.
  - Live browser verification (the same reproduction that found the defect): the renewal countdown now computes (shows the correct per-user state instead of the eternal placeholder), `window.qrcode` and `PNQR` execute, and clicking the page-QR button renders the QR SVG overlay with the correct subscription URL caption.

- `v1.0.23` — RELEASED — `PVN-211` smart subscription page (QR + per-device guides).
  - Owner approved the five-release priority track recorded in `ROADMAP.md` (subscription QR → self-service portal → Telegram bot → import/export + groups → renewal notifications → WireGuard bridge), with explicit non-goals.
  - Contract: the public subscription page gains a QR for the subscription URL and per-server config-download URLs (rendered client-side by a vendored MIT `qrcode-generator` served same-origin from `/sub-clients/`, CSP-safe, no CDN), and per-device quick-connect steps (Windows/macOS/iOS/Android/Linux/Router) in the page's existing fa/en catalog.
  - Scope: template + one static asset only; no API, auth, OpenVPN, Node or session changes; deployment restarts only `pvnetwork-panel.service`.
  - Release completion: two intermediate CI failures were caught and fixed by the gates themselves (quote-style assertion in the new test; the 44px touch floor for the new QR buttons; vendored library excluded from ESLint); final exact-head CI PASS on `fb65666`; immutable tag `v1.0.23` pushed; GitHub Release `395885453` published with artifact + SHA256; public re-download verification PASS (`b54dc816a8efbd2cbca7ffd5343f7925616a53a27d5b953e2299b06791e256e8`).
  - Production deployment (owner-authorized): 20-file template/metadata delta plus the vendored `sub_clients/qr/qrcode.js` installed with 0644; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.23`; QR asset publicly served (HTTP 200 through nginx, no nginx reload needed); a real user subscription page renders HTTP 200 with the QR overlay, page-QR button, device-grid and `PNQR` runtime present; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched.

- `v1.0.22` — RELEASED — `PVN-1008` reliable automatic node deployment.
  - Defect 1: the Add-Node form prefilled `panel_ip` with `window.location.hostname`; behind a proxied domain this is not an IP, so strict `ipaddress()` validation aborted the deployment with a raw error, and a wrong manual IP completed the install but firewall-blocked the panel so `_verify_node_from_panel` failed at the end.
  - Fix 1: `panel_ip` is optional end-to-end; empty/hostname values fall back to node-side auto-detection from the SSH session (`$SSH_CLIENT`/`$SSH_CONNECTION` — `PVNETWORK_PANEL_SOURCE_AUTODETECT_V1`) which is guaranteed to be the panel's real source address; the explicit/auto decision is logged and an unresolvable source fails fast with `PANEL_SOURCE_IP_UNRESOLVED`.
  - Defect 2: firewall allow rules inserted at `INPUT` position 2 fail on servers with empty INPUT chains; the blanket IPv6 DROP could lock out IPv6-reachable panels.
  - Fix 2: existence-guarded position-1 inserts with trailing DROP append; IPv6 sources get a matching `ip6tables` allow branch.
  - Also: post-install verification failures wrap into an actionable message; Add-Node SSH field labels translated in all 13 languages; focused contract tests in `tests/test_node_deploy_fixes.py`.
  - Release completion: first CI run on `14b5720` correctly failed two of the new test assertions (missing default, two-line comment substring) and was fixed on `93f6b94` (CI PASS); immutable tag `v1.0.22` pushed; GitHub Release `395660747` published with artifact + SHA256; public re-download verification PASS (`cbe0f44136ded9b83e186792847fccff5bdc35de6d385db0258e36daa40379b4`).
  - Production deployment (owner-authorized): 21-file backend/metadata delta plus frontend dist through the additive-assets/atomic-index procedure; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.22`; `py_compile` PASS with `PVNETWORK_PANEL_SOURCE_AUTODETECT_V1` present; public `/panel-example/` 200 serving `index-D9RrGbob.js` containing the new Add-Node keys; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched; stale chunks removed.

- `v1.0.21` — RELEASED — `PVN-1006` full language uniformity + `PVN-1007` Router credentials at user creation (owner-directed combined patch; the owner requested both changes together in a single instruction).
  - PVN-1006 defect: 28 catalog keys carried Persian values inside `en.json` and the other 11 non-Persian catalogs (backup/security save labels, transfer dialogs, 2FA prompts, quota labels); the Backup/Restore panel, AnyConnect user modal, reseller-deletion dialogs and several form hints were entirely hardcoded Persian with no `t()` calls.
  - PVN-1006 fix: real translations for the 28 keys in all 12 non-Persian catalogs; ~100 previously hardcoded strings across 7 components now use translation keys; Backup panel direction/timestamp locale follow the active language; 563 used keys resolve in all 13 languages.
  - PVN-1006 permanent gates: zero Arabic-script values in non-Persian catalogs (native language-name keys exempt), zero Persian-only characters in the Arabic catalog, and zero raw Persian text outside translation calls in any component.
  - PVN-1007 contract: the Add User dialog gains a Router / MikroTik checkbox; after successful creation the client calls `POST /router-openvpn/users/{uuid}/nodes/{nodeId}/credential` for each selected node, then displays a one-time results panel with per-node username/password (or per-node failure detail) before closing. The normal certificate-only OpenVPN profile and the existing post-creation Router modal are unchanged; focused source-contract test `tests/test_create_user_router_credentials.py`.
  - Bundle: fully translated catalogs grow the main chunk to 942.4 kB; CI budget raised to 950000 bytes (`PVN-1004` lazy language loading remains the registered shrink path).
  - Release completion: exact-head CI PASS on `5443854`; immutable tag `v1.0.21` pushed; GitHub Release `395640629` published with artifact + SHA256; public re-download verification PASS (`e63512d2ff360510809ee69c80a9ce2b6374bfcee06dc63d9d184e1f0e7b07e6`).
  - Production deployment (owner-authorized): 20-file backend/metadata delta plus full frontend dist through the additive-assets/atomic-index procedure; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.21`; public `/panel-example/` 200 serving `index-BHSCpt3Y.js` with the new `backup.*`/`createUserRouter*` keys present in the bundle; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched; stale hashed chunks removed after the switch.

- `v1.0.20` — RELEASED — `PVN-1005` uniform language switching.
  - Defect: 45 keys used via `t()` existed in no language catalog, so i18next rendered their hardcoded inline defaults — Persian defaults under English and English defaults under the other 12 languages; the Router/MikroTik modal was fixed RTL everywhere through `t('direction','rtl')`.
  - Fix: full 463-key usage surface now resolves in all 13 catalogs (45 keys added × 13 languages); per-language `direction` values (`rtl` only for fa/ar); the last two hardcoded download-flow error strings cataloged (`downloadUsernameRequired`, `downloadNodesFailed`).
  - Permanent gate: `tests/test_i18n_catalog_parity.py` — every used `t('key')` must resolve (flat or nested) in every shipped language, plus direction-value verification; regressions fail CI instead of shipping mixed languages.
  - Release completion: exact-head CI PASS on `4323112` (bundle budget 860000, largest chunk 850.6 kB); immutable tag `v1.0.20` pushed; GitHub Release `395610335` published with artifact + SHA256; public re-download verification PASS (`b0b9d43c9ff737753a57ac7f646e76669ea9768a729e5c7f79f79db1d51272aa`; a first asset upload landed in a partial state and was deleted/re-uploaded before verification).
  - Production deployment (owner-authorized): 19-file backend/metadata delta plus full frontend dist through the additive-assets/atomic-index procedure; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.20`; public `/panel-example/` 200 serving `index-DssRqTk6.js`; SPA index still `cache-control: no-cache`; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched.

- `v1.0.19` — RELEASED — `PVN-1003` white-screen regression fix, index no-cache, i18n completion and Production database rebrand.
  - Incident and repair: the v1.0.18 Production frontend bundle embedded asset base `/panel/` because the local build set only `VITE_URLPATH` while Vite reads `URLPATH` (CI sets both). Live impact: SPA shell loaded but JS/CSS 404'd (blank page). Production was restored within minutes with a correctly built bundle plus restoration of the pre-incident hashed assets so cached old indexes kept working.
  - Hardening: the SPA index is served with `Cache-Control: no-cache` (`PVNETWORK_INDEX_NO_CACHE_V1`), so future atomic asset/index switches cannot strand cached browsers; focused contract test `tests/test_index_cache_control.py`.
  - Completion: 35 missing UI keys (Quick Edit, node selector, Router/MikroTik, rename) translated in all 11 secondary languages — every shipped language now covers the full 407-key catalog.
  - Production database rebrand: legacy database/login role migrated to `pvnetwork_panel` backup-first (fresh verified dump 62 tables; parity 31/31 tables, 71/71 users, 4/4 nodes, Alembic head `e7f8a9b0c1d2` preserved); table/schema/database ownership transferred to the application role; `.env` updated atomically; legacy database retained untouched as rollback at `/root/pvnetwork-deploy-backups/v1.0.19-pvn1003-20260924-110015` (also holds `env-pre-rename` and the pre-rename dump).
  - Known impact window: ~90 seconds of dashboard-live HTTP 500s between the `.env` switch and the ownership grant during the database rename; closed immediately and verified 0 errors/0 5xx afterwards. Owner notification: rotate the panel database password if desired — it was machine-generated during the migration.
  - Release completion: exact-head CI PASS on `61b25df0d485ba3a70cbda67f92d11aa01a9d21e2` (a first CI run on `372edf0` correctly failed the bundle-budget gate at 775000 before the documented raise to 820000); immutable tag `v1.0.19` pushed; GitHub Release published with `pvnetwork-panel-v1.0.19.tar.gz` + `.sha256`; public re-download SHA256 verification PASS (`ac4fa246aa6fc97ba629c3a49a4df5838eb4246030a7427d522d935af8e9a992`).
  - Production deployment: 20-file backend delta (hash-verified) + full frontend dist with the corrected `URLPATH` build applied through the additive-assets/atomic-index procedure; one `pvnetwork-panel.service` restart. Post-deploy: `/healthz` 200 `1.0.19`; public `/panel-example/` 200 serving `index-D8qO8uRa.js`; SPA index carries `cache-control: no-cache` + ETag locally and publicly; unauthenticated API still 401; 0 Traceback/CRITICAL; `paqet`/`x-ui`/nginx untouched; new database serves 71 users.

- `v1.0.18` — RELEASED — `PVN-1002` panel release-version badge.
  - UX contract: the Dashboard (Server Stats) header renders the running release version (e.g. `v1.0.18`) directly beside the `LIVE · REALTIME` badge, styled consistently with the theme toggle, dark/light, LTR/RTL.
  - Data contract: version is read at runtime from the public `/healthz` JSON (`version` field) with `no-store`; empty/failed lookup silently omits the badge; no authenticated API or new endpoint is introduced.
  - Display-only: no API contract, authentication, OpenVPN, Node, Router listener, profile or session behavior changes.
  - Verification evidence: exact-head CI PASS on `1e59f941be05237ba3bb9e0e9c1527dac6472082`; focused source-contract test `tests/test_panel_version_badge.py` added; immutable tag `v1.0.18` pushed; GitHub Release published with `pvnetwork-panel-v1.0.18.tar.gz` + `.sha256`; public re-download SHA256 verification PASS (`ec5b05a74c83c356e74b98332311f9f6043e0ec489a0fd106a1eb05e6243e4b2`). CI bundle budget raised 768000 → 775000 bytes (v1.0.17 largest chunk 767.8 kB left no headroom; v1.0.18 largest chunk 768.5 kB).
  - Production rollback point: existing v1.0.17 backup directory plus `frontend-dist-pre-v1.0.18.tar.gz` captured immediately before the frontend switch.
  - Production deployment (owner-authorized): 24-file backend/metadata delta staged and md5-verified against git blobs (`backend/version.py` `1385c76e…`, `VERSION` `83dbc59c…`); frontend applied as additive asset upload with the atomic `index.html` rename switch; stale hashed chunks removed after the switch; `pvnetwork-panel.service` restarted once (active/running).
  - Post-deploy evidence: `/healthz` `{"status":"ok","version":"1.0.18"}`; panel `/panel-example/` 200 and public `https://panel.example.invalid/panel-example/` 200 serving the new `index-A-bhxjmD.js` bundle containing the badge code; new asset 200 locally and publicly; unauthenticated `/api/users/` 401; 0 Traceback/CRITICAL since restart; unrelated services untouched (`paqet` PID 827, `x-ui` PID 872, nginx active without restart).

- `v1.0.17` — RELEASED — `PVN-1000` debounced CPU threshold alerts.
  - Defect: live-Production CPU threshold alerts flapped on transient spikes (single-sample fire/clear), producing Telegram alert/resolve storms and monitoring churn exactly while other services were busy.
  - Fix contract: High CPU requires 2 consecutive at-threshold samples; Resolved requires 2 consecutive below-threshold samples with a strict 5.0-point recovery margin; active alert text is reused from persisted state; `alerts` + `threshold_counters` persist across monitor restarts; offline-node CPU counters are dropped when neither live nor active.
  - RAM/disk/sync/SSL and Node DOWN/UP transition semantics unchanged; no OpenVPN/Node/Router listener/profile/session mutation; only `pvnetwork-panel.service` is restarted by the deployment.
  - Governance correction riding with this release: registers `PVN-1000` and the `PVN-1000..1099` post-registry hotfix range (the permanent 001–999 registry is fully allocated), repoints README/installer pins to the current release, and closes stale v1.0.0-era planning issues (#4–#12).
  - Verification evidence: exact-head CI PASS on `0fc6e28bd5f6e82316837ad8c2058a43d866b3f5` (v1.0.16 tag head `ac8db0cead35241d653d6b58eb995f9b92ca84ca` also CI-verified); immutable tags `v1.0.16`/`v1.0.17` pushed; both GitHub Releases published with `pvnetwork-panel-v*.tar.gz` + `.sha256` assets; public re-download SHA256 verification PASS (`4d215d1c09672ebf1da02479e9aa633a31201d30f6f4d08486c92d546a53c956` for v1.0.17).
  - Production rollback point: `/root/pvnetwork-deploy-backups/v1.0.17-pvn1000-20260924-101225` — application archive (gzip-verified, 9555 paths, includes runtime `.env`/`data/`) plus native PostgreSQL dump (58.8 MB, 62 tables listed by `pg_restore -l`); restore = untar over `/opt/pvnetwork-panel` + `pg_restore`.
  - Production deployment (owner-authorized, single narrow rollout of `v1.0.17` covering both v1.0.16 and v1.0.17): preflight confirmed live tree hash-matched `ac8db0c` and Alembic already at head `e7f8a9b0c1d2`; 20-file delta staged and md5-verified against git blobs before apply; `py_compile` PASS; only `pvnetwork-panel.service` restarted (active/running, MainPID 99352).
  - Post-deploy evidence: local `/healthz` 200 `{"status":"ok","version":"1.0.17"}`; panel `/panel-example/` 200; public `https://panel.example.invalid/healthz` 200 and `/panel-example/` 200; unauthenticated `/api/users/` 401; 0 Traceback/CRITICAL/ERROR in panel journal since restart; official `pvnetwork-panel-smoke-test` **PASS** (all stages incl. RENAME_WORKER/TIMERS); monitor one-shot PASS with `threshold_counters` persisted for all 4 nodes and no spurious alert transitions; DB counts unchanged (71 users / 4 nodes / sessions intact); no migration required.
  - Unrelated services untouched: `paqet` PID 827, `x-ui` PID 872, `xray` PID 3910173 (started 06:29, pre-deployment), nginx active without restart; frontend dist intentionally not replaced (v1.0.17 changes no frontend source).
  - Known pre-existing condition (not changed by this release, recorded for a future PVN): `pvnetwork-panel-firewall-hardening.service` fails at boot with `required service is not active: ssh.service` (this host's SSH unit name differs) and correctly rolls back; host firewall state is left as-is.

## Current release baseline

- PVN-001 [x] Stable public `v1.0.0` release.
- PVN-002 [x] Expired-user renewal without delete/recreate.
- PVN-003 [x] Unlimited Reset Usage starts a new 30-day period.
- PVN-004 [x] Finite renewal preserve/reset/add-traffic modes.
- PVN-005 [x] Mirza renewal endpoint.
- PVN-006 [x] Renewal regression tests.
- PVN-007 [x] Sanitized public source release.
- PVN-008 [x] Illustrated Persian documentation baseline.
- PVN-009 [x] Illustrated English documentation baseline.
- PVN-010 [x] Release artifact + SHA256.
- PVN-011 [x] Telegram node DOWN/UP transition alerts with UI toggle and anti-spam state tracking. Released in v1.0.1.
- PVN-012 [x] Persist the non-negotiable live-Production safety contract in `AGENTS.md`.
- PVN-013 [x] Persist strict sequential patch releases from `v1.0.0` onward.
- PVN-014 [x] Persist interruption-safe Agent checkpoint/resume rules; no repeating `[x]` work.
- PVN-015 [x] Enforce one Production-visible `PVN-xxx` task per future patch release.
- PVN-016 [x] Require relevant sanitized illustrated Persian + English docs/screenshots for every visible release.
- PVN-017 [x] Require public-data/secret/forbidden-file scans before every public release.
- PVN-018 [x] Require release artifact + SHA256 upload and post-publish verification.
- PVN-019 [x] Align active Roadmap/release policy with the sequential `1.0.x` release model.
- PVN-020 [x] Every release README starts with a clear “what changed vs previous release” block in English and Persian.
- PVN-021 [x] Parallelize independent research/tests/docs when safe; never run concurrent Production mutations or restarts.
- PVN-022 [x] Safe multi-node username rename with profile migration, rollback and no silent certificate breakage. Released in v1.0.16.
- PVN-023 [ ] Remove duplicate Push test route / duplicate OpenAPI Operation ID warning.
- PVN-024 [x] Enforce owner-authorized live Production deployment after verification; forbid GitHub-only completion for Production-visible work.
- PVN-025 [x] Remove every former upstream panel identifier from tracked source and migrate runtime naming to PVNetwork-owned paths/services. Release: v1.0.4.
- PVN-026 [x] User creation node selector with all available nodes selected by default; create only on selected nodes. Release: v1.0.5.
- PVN-027 [x] Unify Dashboard and Users online-user truth with a node-direct fallback when a node is not reporting central session hooks; count unique users consistently without changing device-limit enforcement. Release: v1.0.6.
- PVN-028 [x] Production security hardening from the authorized 2026-09-19 review: dependency remediation, SSH host-key pinning, main-admin credential hardening, Production API/docs/header hardening, login-specific throttling, and an inventory-preserving host-firewall policy with zero VPN/tunnel interruption. Release: v1.0.8.
- PVN-029 [x] Router/OpenVPN compatibility for RouterOS and other username/password-oriented clients using an isolated compatibility listener/profile; certificate+password dual auth remains isolated and opt-in, and existing OpenVPN certificates/listener are not disturbed. Release: v1.0.9.
- PVN-030 [x] Migrate remaining legacy internal protocol/token aliases to PVNetwork-owned names with dual-read/backward-compatible rollout so existing Nodes/integrations are never cut off during the rename. Release: v1.0.10.
- PVN-031 [x] Synchronize Dashboard and User Management on one short-lived presence snapshot and lightweight live-presence polling so adjacent views do not race between samples. Release: v1.0.7.
- PVN-032 [x] Allow the main administrator to change the panel URL path and main-admin username/password from the authenticated UI; password changes store only a strong hash, path changes build/canary/switch atomically with rollback, and the active admin session uses a guarded replacement-token handoff. Release: v1.0.12.
- PVN-033 [x] Reproduce and fix the remaining Production online-user count mismatch on the owner server using live-source evidence, preserving device-limit enforcement and the shared presence snapshot contract. Release: v1.0.11.

## UI/UX task ledger

- PVN-100 [x] Mobile navigation redesign. Release: v1.0.1.
- PVN-101 [x] Responsive Users page. Release: v1.0.1.
- PVN-102 [x] Responsive Nodes page. Release: v1.0.1.
- PVN-103 [x] Responsive Admins page. Release: v1.0.1.
- PVN-104 [x] Responsive Operations page. Release: v1.0.1.
- PVN-105 [x] Responsive Security page. Release: v1.0.1.
- PVN-106 [x] Responsive Fleet page. Release: v1.0.1.
- PVN-107 [x] Responsive Monitoring page. Release: v1.0.1.
- PVN-108 [x] Responsive Bandwidth page. Release: v1.0.1.
- PVN-109 [x] Responsive Dashboard. Release: v1.0.1.
- PVN-110 [x] Responsive Login page. Release: v1.0.1.
- PVN-111 [x] Responsive Subscription page. Release: v1.0.2.
- PVN-112 [x] Mobile-friendly action menus. Release: v1.0.1.
- PVN-113 [x] 44×44 touch target audit. Release: v1.0.1.
- PVN-114 [x] No page-level horizontal overflow. Release: v1.0.1.
- PVN-115 [x] Persian RTL full audit. Release: v1.0.1.
- PVN-116 [x] English LTR full audit. Release: v1.0.1.
- PVN-117 [ ] Keyboard-only navigation audit.
- PVN-118 [x] Visible focus states. Release: v1.0.1.
- PVN-119 [ ] Accessible icon-only controls.
- PVN-120 [ ] WCAG contrast audit.
- PVN-121 [x] Reduced-motion support. Release: v1.0.1.
- PVN-122 [x] Modal viewport containment and internal scrolling. Release: v1.0.1.
- PVN-123 [ ] Mobile table/card strategy for management screens.
- PVN-124 [x] Responsive pagination/search/sort controls. Release: v1.0.1.
- PVN-125 [ ] Loading, empty, error and retry states.
- PVN-126 [ ] Duplicate-submit prevention and mutation feedback.
- PVN-127 [x] Responsive Renew modal. Release: v1.0.1.
- PVN-128 [x] Responsive AnyConnect modal. Release: v1.0.1.
- PVN-129 [x] Responsive Add/Edit User flows. Release: v1.0.1.
- PVN-130 [x] Responsive Add/Edit Node flows. Release: v1.0.1.
- PVN-131 [x] Responsive Add/Edit Admin flows. Release: v1.0.1.
- PVN-132 [ ] Responsive Backup/Restore panel.
- PVN-133 [ ] Responsive Domain History/Download dialogs.
- PVN-134 [x] Playwright responsive smoke baseline. Release: v1.0.1.
- PVN-135 [ ] Accessibility smoke baseline.
- PVN-136 [ ] Desktop/mobile visual-regression baseline.
- PVN-137 [ ] Frontend bundle-size budget.
- PVN-138 [ ] Long-translation/clipped-text stress test.
- PVN-139 [ ] Persian/English typography rendering audit.

## Active user-lifecycle task ledger

- PVN-205 [x] User profile/details + inline quick-edit row. Release: v1.0.3.

## High-priority capability backlog index

The detailed numbered registry is maintained in `docs/FEATURE-BACKLOG.md` and must be read together with this file. It explicitly includes: periodic traffic reset; scheduled renewal; multi-stage notifications; device inventory/revoke/HWID; self-service portal; QR and multi-format subscriptions; user/reseller analytics; Prometheus/Grafana/logs; granular RBAC; OIDC/Passkey/LDAP/RADIUS/SAML; node capacity/admission/failover; route/split-tunnel/GeoIP/GeoSite policies; background jobs/retry queues; generic signed webhooks; Telegram management bot; migration/import/export; WireGuard/Xray/VLESS/VMess/Trojan/Shadowsocks/REALITY/Hysteria2/TUIC/Sing-box; Base64/Xray/Sing-box/Clash/Mihomo subscriptions; WARP/outbound pools/chaining/load balancing/failover; installer/update/backup/rollback/HA/DR hardening; and client compatibility tests.

No applicable gap may exist only in prose: it must receive a stable `PVN-xxx` ID in `docs/FEATURE-BACKLOG.md` and a mapping in `docs/COMPETITOR-GAP-MATRIX.md`.

## Required companion documents

- `ROADMAP.md` — public release-level summary.
- `docs/FEATURE-BACKLOG.md` — complete numbered product backlog.
- `docs/COMPETITOR-GAP-MATRIX.md` — competitor capability → PVNetwork state → `PVN-xxx`.
- `docs/UX-AUDIT.md` — page/modal/workflow UX status.
- `docs/QA-RELEASE-GATE.md` — blocking release checks.
- `design-system/pvnetwork/MASTER.md` — design/interaction source of truth.
- `docs/superpowers/specs/2026-09-19-agent-roadmap-ux-design.md` — approved governance design.
- `docs/superpowers/plans/2026-09-19-governance-and-ux-hardening.md` — implementation plan.

## Completion evidence format

```text
PVN-127 [x] Responsive Renew modal
Release: v1.0.N
Commit: <sha>
Tests: <exact commands/results>
Docs: <paths>
Production: HEALTH=PASS or N/A
```

## Release rule

Follow the **Sequential patch-release policy** above. Released tags/assets are immutable; every new production-visible batch advances exactly one patch version.

## Complete mirrored task registry

This section intentionally mirrors the complete permanent task registry so an agent reading only `AGENTS.md` cannot miss a capability gap. `docs/FEATURE-BACKLOG.md` remains the human-readable grouped view. IDs must stay identical in both files.

## PVN-100..199 — UI/UX, responsive, accessibility

- PVN-100 Mobile navigation redesign
- PVN-101 Responsive Users page
- PVN-102 Responsive Nodes page
- PVN-103 Responsive Admins/Resellers page
- PVN-104 Responsive Operations Center
- PVN-105 Responsive Security page
- PVN-106 Responsive Fleet page
- PVN-107 Responsive Monitoring page
- PVN-108 Responsive Bandwidth page
- PVN-109 Responsive Dashboard
- PVN-110 Responsive Login
- PVN-111 Responsive Subscription page
- PVN-112 Mobile-safe row/action menus
- PVN-113 44×44 touch-target audit
- PVN-114 No page-level horizontal overflow
- PVN-115 Persian RTL full audit
- PVN-116 English LTR full audit
- PVN-117 Keyboard-only navigation
- PVN-118 Visible focus states
- PVN-119 Accessible names for icon-only controls
- PVN-120 WCAG contrast audit
- PVN-121 Reduced-motion support
- PVN-122 Viewport-bounded/scrollable modals
- PVN-123 Mobile table/card/details strategy
- PVN-124 Responsive search/sort/pagination
- PVN-125 Loading/empty/error/retry states
- PVN-126 Duplicate-submit prevention
- PVN-127 Responsive Renew modal
- PVN-128 Responsive AnyConnect modal
- PVN-129 Responsive Add/Edit User flows
- PVN-130 Responsive Add/Edit Node flows
- PVN-131 Responsive Add/Edit Admin flows
- PVN-132 Responsive Backup/Restore panel
- PVN-133 Responsive Domain History/Download dialogs
- PVN-134 Automated responsive smoke baseline
- PVN-135 Accessibility smoke baseline
- PVN-136 Desktop/mobile visual regression baseline
- PVN-137 Frontend bundle-size budget
- PVN-138 Long-translation/clipped-text stress test
- PVN-139 Persian/English typography rendering audit
- PVN-140 Mobile safe-area handling
- PVN-141 Dropdown viewport-edge positioning
- PVN-142 Dropdown Escape/focus return
- PVN-143 Dialog focus trap where applicable
- PVN-144 Dialog focus return
- PVN-145 Accessible async status/live regions
- PVN-146 Color-independent status cues
- PVN-147 Responsive charts
- PVN-148 Accessible chart legends/tooltips
- PVN-149 Layout-shift prevention
- PVN-150 Lazy loading for heavy docs imagery
- PVN-151 Image alt-text audit
- PVN-152 No hover-only critical action
- PVN-153 Destructive-action touch spacing
- PVN-154 Accessible copy-to-clipboard feedback
- PVN-155 Route-level error boundary
- PVN-156 Unsaved-form navigation warning where needed
- PVN-157 360px full-flow audit
- PVN-158 375px full-flow audit
- PVN-159 390px full-flow audit
- PVN-160 430px full-flow audit
- PVN-161 768px tablet audit
- PVN-162 1024px small-desktop audit
- PVN-163 1366px laptop audit
- PVN-164 1440px desktop audit
- PVN-165 1920px full-HD audit
- PVN-166 125% browser zoom audit
- PVN-167 150% browser zoom audit
- PVN-168 Mobile navigation overflow/More destination
- PVN-169 Header action density on small screens
- PVN-170 Sticky action behavior on short screens
- PVN-171 Form inline validation consistency
- PVN-172 Form helper/error text consistency
- PVN-173 Required-field semantics
- PVN-174 Mobile numeric-input ergonomics
- PVN-175 RTL/LTR directional-icon audit
- PVN-176 Consistent SVG/icon system
- PVN-177 Shared spacing tokens
- PVN-178 Shared typography tokens
- PVN-179 Shared semantic color tokens
- PVN-180 Dark-mode contrast audit
- PVN-181 Light-mode contrast audit
- PVN-182 Mobile Backup table strategy
- PVN-183 Subscription client cards mobile layout
- PVN-184 Subscription server cards mobile layout
- PVN-185 Subscription credentials copy UX
- PVN-186 Client-download card accessibility
- PVN-187 Long username/domain/token wrapping
- PVN-188 Touch-friendly pagination
- PVN-189 Touch-friendly sort controls
- PVN-190 Touch-friendly filter controls
- PVN-191 Mobile destructive confirmation UX
- PVN-192 Dialog short-height landscape audit
- PVN-193 Tablet landscape audit
- PVN-194 High-DPI icon rendering audit
- PVN-195 Screen-reader label audit
- PVN-196 Skip/reliable navigation landmark audit
- PVN-197 Semantic heading hierarchy audit
- PVN-198 Reduced-motion regression test
- PVN-199 UI/UX release sign-off

## PVN-200..299 — user, subscription, device and reseller lifecycle

- PVN-200 Periodic traffic-reset schedules
- PVN-201 Scheduled renewal rules
- PVN-202 Multi-stage expiry notifications
- PVN-203 Configurable traffic-threshold notifications
- PVN-204 Improved self-service user portal
- PVN-205 User profile/details page + inline quick-edit row
- PVN-206 Per-user device inventory
- PVN-207 Revoke device/session
- PVN-208 HWID/device-limit mode
- PVN-209 Session history
- PVN-210 Manual session termination
- PVN-211 QR connection outputs
- PVN-212 Subscription usage summary
- PVN-213 Subscription renewal CTA
- PVN-214 User CSV export
- PVN-215 User Excel export
- PVN-216 Bulk user import
- PVN-217 Bulk expiry edit
- PVN-218 Bulk traffic-quota edit
- PVN-219 Bulk node assignment
- PVN-220 User notes/tags
- PVN-221 User groups
- PVN-222 Group-level policies
- PVN-223 Reseller traffic-ledger UI
- PVN-224 Reseller unlimited-slot ledger UI
- PVN-225 Reseller quota alerts
- PVN-226 Reseller user transfer
- PVN-227 Reseller-scoped node visibility
- PVN-228 Reseller-scoped reports
- PVN-229 User lifecycle audit timeline
- PVN-230 User archive/restore
- PVN-231 Soft-delete option
- PVN-232 Grace period after expiry
- PVN-233 Traffic carry-over option
- PVN-234 Custom billing-cycle anchor
- PVN-235 Plan templates
- PVN-236 Plan catalog
- PVN-237 Plan clone
- PVN-238 Per-plan default node set
- PVN-239 Per-plan notification policy
- PVN-240 User timezone preference
- PVN-241 Localized subscription page
- PVN-242 Per-reseller subscription branding
- PVN-243 Subscription custom-domain support
- PVN-244 User/self-service API token
- PVN-245 Download history
- PVN-246 Connection history summary
- PVN-247 Last-seen details
- PVN-248 Multi-protocol identity model
- PVN-249 User migration wizard
- PVN-250 Scheduled suspension/reactivation
- PVN-251 Bulk renew
- PVN-252 Renewal preview/dry-run
- PVN-253 Renewal history
- PVN-254 Quota top-up history
- PVN-255 Per-user notification opt-in policy
- PVN-256 Subscription link rotation
- PVN-257 Subscription link revoke
- PVN-258 User ownership-transfer audit
- PVN-259 Reseller child-admin model
- PVN-260 Reseller permission templates
- PVN-261 Reseller API tokens
- PVN-262 Reseller webhook scope
- PVN-263 User labels as automation selectors
- PVN-264 Group bulk actions
- PVN-265 Group node assignment
- PVN-266 Group bandwidth policy
- PVN-267 Group route policy
- PVN-268 Group notification policy
- PVN-269 User import validation report
- PVN-270 Import duplicate-resolution policy
- PVN-271 Export sanitized support view
- PVN-272 Account clone with new identity
- PVN-273 Plan-change workflow
- PVN-274 Prorated plan-change metadata
- PVN-275 Future-start account date
- PVN-276 Fixed end-date plan
- PVN-277 Manual expiry override with audit
- PVN-278 Per-user node preference
- PVN-279 Per-user failover preference
- PVN-280 Per-user connection notes
- PVN-281 User search by owner/node/tag/status
- PVN-282 Saved user filters
- PVN-283 User list column preferences
- PVN-284 User-list mobile detail drawer
- PVN-285 User batch-progress UI
- PVN-286 User operation partial-failure report
- PVN-287 Subscription client-detection rules
- PVN-288 Subscription client guide by platform
- PVN-289 One-click/deep-link connection where supported
- PVN-290 Subscription download telemetry (privacy-safe)
- PVN-291 Renewal push notification sync
- PVN-292 Expiry push notification sync
- PVN-293 Traffic-threshold push notification sync
- PVN-294 Per-user notification history
- PVN-295 User webhook event history
- PVN-296 Reseller dashboard KPIs
- PVN-297 Reseller daily/monthly usage summary
- PVN-298 Reseller export bundle
- PVN-299 User lifecycle release sign-off

## PVN-300..399 — nodes, fleet, routing and network operations

- PVN-300 Node capacity thresholds
- PVN-301 Admission control
- PVN-302 Node cost metadata
- PVN-303 Node traffic-cost metadata
- PVN-304 Maintenance scheduling
- PVN-305 Drain scheduling
- PVN-306 Automatic failover on unhealthy node
- PVN-307 Weighted assignment policies
- PVN-308 Geographic assignment policy
- PVN-309 Latency-aware assignment
- PVN-310 Node labels/tags
- PVN-311 Node groups
- PVN-312 Host abstraction
- PVN-313 Reusable config profiles
- PVN-314 Node capability negotiation
- PVN-315 Node agent/version inventory
- PVN-316 Upgrade rings/canary groups
- PVN-317 Node version rollback
- PVN-318 Config-drift detection
- PVN-319 Config reconciliation
- PVN-320 Node API-key/certificate rotation
- PVN-321 Ephemeral SSH credential handling
- PVN-322 Node install dry-run
- PVN-323 Node install preflight report
- PVN-324 Node uninstall workflow
- PVN-325 Node decommission workflow
- PVN-326 Node pre-upgrade backup
- PVN-327 Node diagnostic bundle
- PVN-328 Node journal/log snapshot
- PVN-329 Node connectivity test matrix
- PVN-330 OpenVPN port reachability test
- PVN-331 Node API reachability test
- PVN-332 Node DNS test
- PVN-333 Public-IP change detection
- PVN-334 Disk-pressure alert
- PVN-335 Bandwidth-saturation alert
- PVN-336 Connection-limit alert
- PVN-337 Reboot-required indicator
- PVN-338 Kernel/network-tuning report
- PVN-339 Split-tunnel route-policy editor
- PVN-340 Per-user/group destination policy
- PVN-341 GeoIP policy management
- PVN-342 GeoSite policy management
- PVN-343 Custom route import/export
- PVN-344 Routing-rule validation
- PVN-345 Routing-policy preview/dry run
- PVN-346 Routing-policy canary apply
- PVN-347 Routing-policy rollback
- PVN-348 Outbound-pool abstraction
- PVN-349 Load-balancer rules
- PVN-350 Failover rules
- PVN-351 Proxy chaining
- PVN-352 WARP outbound integration
- PVN-353 Custom SOCKS/HTTP outbound
- PVN-354 Traffic-steering analytics
- PVN-355 Node user/session capacity forecast
- PVN-356 Node health-history timeline
- PVN-357 Node incident timeline
- PVN-358 Node maintenance notes
- PVN-359 Node quarantine mode
- PVN-360 Automatic quarantine trigger
- PVN-361 Safe node resume verification
- PVN-362 Fleet operation approval gate
- PVN-363 Fleet job cancel
- PVN-364 Fleet job progress streaming
- PVN-365 Fleet partial-failure rollback
- PVN-366 Fleet upgrade compatibility check
- PVN-367 Fleet DB migration compatibility check
- PVN-368 Node clock-drift check
- PVN-369 MTU diagnostic
- PVN-370 MSS diagnostic
- PVN-371 Routing-table diagnostic
- PVN-372 Firewall-rule diagnostic
- PVN-373 No-flush firewall reconciler
- PVN-374 Route-change safety guard
- PVN-375 Tunnel/interface preservation test
- PVN-376 Existing-service preservation test
- PVN-377 Node PostgreSQL/x-ui coexistence check
- PVN-378 Node CPU saturation policy
- PVN-379 Node RAM saturation policy
- PVN-380 Node disk saturation policy
- PVN-381 Node health-score explanation UI
- PVN-382 Node assignment reason UI
- PVN-383 Rebalance explanation UI
- PVN-384 Rebalance preview
- PVN-385 Rebalance exclusion rules
- PVN-386 Manual pin/no-rebalance user flag
- PVN-387 Maintenance-aware subscriptions
- PVN-388 Drain-aware smart recommendation
- PVN-389 Node geographic metadata
- PVN-390 Node provider metadata
- PVN-391 Node cost center metadata
- PVN-392 Node bandwidth cap metadata
- PVN-393 Node owner/team metadata
- PVN-394 Node capacity dashboard
- PVN-395 Route-policy audit history
- PVN-396 Outbound-policy audit history
- PVN-397 Fleet compatibility matrix
- PVN-398 Network-operation regression suite
- PVN-399 Node/fleet release sign-off

## PVN-400..499 — monitoring, analytics, logs, reports and notifications

- PVN-400 Prometheus metrics endpoint
- PVN-401 Official Grafana dashboard
- PVN-402 Long-term node traffic history
- PVN-403 Long-term per-user traffic history
- PVN-404 Configurable metric retention
- PVN-405 Top users analytics
- PVN-406 Top nodes analytics
- PVN-407 Peak bandwidth analytics
- PVN-408 Concurrent-session analytics
- PVN-409 Node-health trend charts
- PVN-410 Alert history
- PVN-411 Central log viewer
- PVN-412 Structured audit-log viewer
- PVN-413 Searchable operations log
- PVN-414 Sanitized support/diagnostic bundle
- PVN-415 Scheduled email reports
- PVN-416 Scheduled Telegram reports
- PVN-417 CSV reports
- PVN-418 Excel reports
- PVN-419 PDF reports
- PVN-420 Per-reseller reports
- PVN-421 Per-node reports
- PVN-422 Per-user reports
- PVN-423 Traffic anomaly detection
- PVN-424 Sudden session-spike detection
- PVN-425 Disk-usage forecasting
- PVN-426 Bandwidth forecasting
- PVN-427 Notification-provider abstraction
- PVN-428 Email notifications
- PVN-429 Telegram management notifications
- PVN-430 Generic webhook notifications
- PVN-431 Slack/Discord-compatible webhooks
- PVN-432 Notification templates
- PVN-433 Per-event notification routing
- PVN-434 Notification retry queue
- PVN-435 Notification delivery history
- PVN-436 Maintenance notification suppression
- PVN-437 Metrics health self-test
- PVN-438 Synthetic node probe
- PVN-439 Status endpoint
- PVN-440 Optional public status page
- PVN-441 SLO/SLA dashboard
- PVN-442 API latency histogram
- PVN-443 Database latency metrics
- PVN-444 Queue-depth metrics
- PVN-445 Job-duration metrics
- PVN-446 Error-rate dashboard
- PVN-447 HTTP status-code analytics
- PVN-448 Slow endpoint report
- PVN-449 Node API latency percentiles
- PVN-450 Subscription endpoint latency
- PVN-451 Backup duration/history
- PVN-452 Restore duration/history
- PVN-453 Upgrade duration/history
- PVN-454 Per-node session timeline
- PVN-455 Per-user concurrency timeline
- PVN-456 Data export retention policy
- PVN-457 Log retention policy
- PVN-458 Audit retention policy
- PVN-459 Metrics storage sizing guide
- PVN-460 Alert deduplication
- PVN-461 Alert grouping
- PVN-462 Alert acknowledgement
- PVN-463 Alert escalation
- PVN-464 Maintenance windows
- PVN-465 Notification quiet hours
- PVN-466 Reseller notification scoping
- PVN-467 Per-node alert thresholds
- PVN-468 Per-group alert thresholds
- PVN-469 User threshold override
- PVN-470 Monitoring backup/export
- PVN-471 Grafana provisioning bundle
- PVN-472 Prometheus scrape-auth option
- PVN-473 External SIEM webhook
- PVN-474 Health endpoint dependency detail
- PVN-475 Readiness/liveness separation
- PVN-476 DB pool metrics
- PVN-477 Background-job metrics
- PVN-478 Node sync metrics
- PVN-479 Mirza integration metrics
- PVN-480 AnyConnect auth metrics
- PVN-481 Domain-activity metrics privacy controls
- PVN-482 Dashboard date-range controls
- PVN-483 Dashboard saved views
- PVN-484 Report scheduler UI
- PVN-485 Report download center
- PVN-486 Report permission model
- PVN-487 Report redaction mode
- PVN-488 Report watermarking optional
- PVN-489 Monitoring mobile layout
- PVN-490 Monitoring accessibility audit
- PVN-491 Chart colorblind-safe palettes
- PVN-492 Data freshness indicator
- PVN-493 Stale-data warning
- PVN-494 Partial-node-data warning
- PVN-495 Monitoring regression suite
- PVN-496 Notification integration tests
- PVN-497 Metrics cardinality guard
- PVN-498 Observability performance budget
- PVN-499 Observability release sign-off

## PVN-500..599 — security, RBAC, enterprise identity and audit

- PVN-500 Granular RBAC permissions
- PVN-501 Custom roles
- PVN-502 Role templates
- PVN-503 OAuth2/OIDC admin authentication
- PVN-504 Passkey/WebAuthn
- PVN-505 LDAP authentication
- PVN-506 RADIUS authentication/accounting
- PVN-507 SAML SSO
- PVN-508 Admin session management
- PVN-509 Admin session revoke
- PVN-510 Admin device history
- PVN-511 Admin login history
- PVN-512 Brute-force protection dashboard
- PVN-513 Security-event audit
- PVN-514 IP allowlist UI validation
- PVN-515 Token scope editor
- PVN-516 Token expiry/last-used UI
- PVN-517 Token rotation workflow
- PVN-518 Secret rotation playbook
- PVN-519 Node API-key rotation
- PVN-520 JWT rotation strategy
- PVN-521 Backup encryption
- PVN-522 Backup signing
- PVN-523 Restore integrity verification
- PVN-524 Security-header audit
- PVN-525 Content Security Policy baseline
- PVN-526 CSRF posture audit
- PVN-527 CORS validation
- PVN-528 Cookie/session hardening
- PVN-529 Dependency vulnerability scan
- PVN-530 Container/image scan where applicable
- PVN-531 SAST baseline
- PVN-532 Secret scanning CI
- PVN-533 Git-history secret scan
- PVN-534 Public screenshot sanitization check
- PVN-535 PII redaction in support bundle
- PVN-536 Audit-log tamper-resistance strategy
- PVN-537 Two-person approval for destructive fleet actions
- PVN-538 Break-glass admin procedure
- PVN-539 Account lockout recovery
- PVN-540 2FA recovery codes
- PVN-541 Trusted-device policy
- PVN-542 Password policy UI
- PVN-543 Password breach-check optional
- PVN-544 Database least-privilege role
- PVN-545 Read-only reporting DB role
- PVN-546 Security release checklist
- PVN-547 Admin inactivity timeout
- PVN-548 Concurrent admin-session policy
- PVN-549 Admin IP/device notification
- PVN-550 Sensitive-action reauthentication
- PVN-551 Token one-time reveal policy
- PVN-552 Secret-field copy audit
- PVN-553 Restore authorization gate
- PVN-554 Bandwidth emergency-action authorization gate
- PVN-555 Fleet upgrade authorization gate
- PVN-556 Security settings change audit
- PVN-557 RBAC permission-diff UI
- PVN-558 Role migration tooling
- PVN-559 SSO fail-open/fail-closed policy
- PVN-560 LDAP/RADIUS connection test UI
- PVN-561 SAML metadata validation
- PVN-562 OIDC discovery validation
- PVN-563 Passkey recovery policy
- PVN-564 Security audit export
- PVN-565 Audit event signing optional
- PVN-566 API abuse-rate analytics
- PVN-567 API token anomaly detection
- PVN-568 Node-auth anomaly detection
- PVN-569 Login geo/IP anomaly indicator
- PVN-570 Secure default settings audit
- PVN-571 Environment-variable validation
- PVN-572 Startup secret-strength validation
- PVN-573 TLS configuration audit
- PVN-574 Certificate-expiry dashboard
- PVN-575 Let's Encrypt status UI
- PVN-576 Automated TLS renewal health check
- PVN-577 CSP report-only rollout
- PVN-578 Security dependency pinning
- PVN-579 Supply-chain checksum policy
- PVN-580 Release artifact signature verification
- PVN-581 Admin backup download authorization
- PVN-582 Backup sensitive-data inventory
- PVN-583 DB backup access policy
- PVN-584 Sanitized bug-report exporter
- PVN-585 Security regression tests
- PVN-586 RBAC regression tests
- PVN-587 SSO integration tests
- PVN-588 TOTP recovery tests
- PVN-589 API-token tests
- PVN-590 IP allowlist lockout guard
- PVN-591 Emergency recovery access procedure
- PVN-592 Security documentation bilingual refresh
- PVN-593 Threat-model document
- PVN-594 Data-flow privacy inventory
- PVN-595 Public-repository privacy checklist
- PVN-596 Security issue template
- PVN-597 Vulnerability disclosure workflow
- PVN-598 Security release audit
- PVN-599 Security release sign-off

## PVN-600..699 — API, Mirza, bots, webhooks, billing and automation

- PVN-600 Generic outbound webhooks
- PVN-601 Webhook signing
- PVN-602 Webhook retry/dead-letter
- PVN-603 Billing provisioning templates
- PVN-604 Billing suspension webhook
- PVN-605 Billing renewal webhook
- PVN-606 Billing traffic top-up webhook
- PVN-607 Telegram management bot
- PVN-608 Telegram user lookup/renew
- PVN-609 Telegram node health actions
- PVN-610 Telegram emergency policy actions
- PVN-611 Mirza full lifecycle parity
- PVN-612 Mirza bulk operations
- PVN-613 Mirza webhook callbacks
- PVN-614 API idempotency keys
- PVN-615 API request correlation IDs
- PVN-616 API pagination consistency
- PVN-617 API filtering consistency
- PVN-618 API versioning policy
- PVN-619 OpenAPI examples
- PVN-620 SDK generation baseline
- PVN-621 CLI admin client
- PVN-622 Event-bus abstraction
- PVN-623 Background job queue
- PVN-624 Retry queue for offline nodes
- PVN-625 Scheduled-jobs subsystem
- PVN-626 Job cancel/retry UI
- PVN-627 Job progress streaming
- PVN-628 Import/export API
- PVN-629 Migration API
- PVN-630 Plugin/integration registry
- PVN-631 External monitoring integration
- PVN-632 External SIEM webhook
- PVN-633 Prometheus auth option
- PVN-634 Grafana provisioning files
- PVN-635 Webhook event replay
- PVN-636 Webhook delivery log
- PVN-637 Billing event audit
- PVN-638 API request audit search
- PVN-639 API rate-limit headers
- PVN-640 API error schema standardization
- PVN-641 Bulk API job model
- PVN-642 Async operation status endpoint
- PVN-643 Mirza auth rotation
- PVN-644 Integration health dashboard
- PVN-645 Integration per-tenant scopes
- PVN-646 Telegram command RBAC
- PVN-647 Telegram 2FA/confirmation for destructive actions
- PVN-648 Billing provider adapter interface
- PVN-649 Generic CRM webhook adapter
- PVN-650 Generic accounting export adapter
- PVN-651 Job priority classes
- PVN-652 Job concurrency limits
- PVN-653 Job timeout policy
- PVN-654 Job cancellation semantics
- PVN-655 Job result retention
- PVN-656 API deprecation headers
- PVN-657 API compatibility tests
- PVN-658 OpenAPI breaking-change detector
- PVN-659 API client examples Persian/English
- PVN-660 Integration secrets vault abstraction
- PVN-661 Webhook allowlist/denylist
- PVN-662 Outbound webhook proxy option
- PVN-663 Billing dry-run endpoint
- PVN-664 Provisioning preview endpoint
- PVN-665 Provisioning rollback endpoint
- PVN-666 Scheduled renewal automation worker
- PVN-667 Periodic reset automation worker
- PVN-668 Notification automation worker
- PVN-669 Offline-node reconciliation worker
- PVN-670 Daily integrity-check worker
- PVN-671 Audit export worker
- PVN-672 Report generation worker
- PVN-673 Retry/backoff policy library
- PVN-674 Idempotent node mutation helpers
- PVN-675 Idempotent user mutation helpers
- PVN-676 API documentation portal
- PVN-677 Public API changelog
- PVN-678 Integration test sandbox
- PVN-679 Demo webhook receiver
- PVN-680 API performance budget
- PVN-681 API latency SLO
- PVN-682 Mirza latency/error metrics
- PVN-683 Webhook latency/error metrics
- PVN-684 Bot latency/error metrics
- PVN-685 API token usage analytics
- PVN-686 Integration retry dashboard
- PVN-687 Integration disabled-state handling
- PVN-688 Integration maintenance windows
- PVN-689 Integration event schema versioning
- PVN-690 Event replay safety guard
- PVN-691 Webhook payload redaction policy
- PVN-692 Billing payload redaction policy
- PVN-693 API docs secret/example scan
- PVN-694 API fuzz/smoke baseline
- PVN-695 Integration contract tests
- PVN-696 Mirza regression suite
- PVN-697 Bot regression suite
- PVN-698 Webhook regression suite
- PVN-699 Integration release sign-off

## PVN-700..799 — protocols, Xray/WireGuard/Sing-box and subscription formats

- PVN-700 WireGuard core integration
- PVN-701 Xray core integration
- PVN-702 VLESS
- PVN-703 VMess
- PVN-704 Trojan
- PVN-705 Shadowsocks
- PVN-706 REALITY
- PVN-707 Hysteria2
- PVN-708 TUIC
- PVN-709 Sing-box integration
- PVN-710 Multi-protocol user identity
- PVN-711 Protocol capability discovery
- PVN-712 Protocol-specific quota accounting
- PVN-713 Protocol-specific session limits
- PVN-714 Raw/Base64 subscriptions
- PVN-715 Xray JSON subscription
- PVN-716 Sing-box subscription
- PVN-717 Clash/Mihomo subscription
- PVN-718 User-Agent subscription negotiation
- PVN-719 Subscription template editor
- PVN-720 Subscription response rules
- PVN-721 Protocol-aware node assignment
- PVN-722 Protocol-aware health checks
- PVN-723 Protocol-aware analytics
- PVN-724 Mixed-protocol subscription page
- PVN-725 Protocol-specific client guides
- PVN-726 One-click client deep links
- PVN-727 Fallback inbound configuration
- PVN-728 Multi-inbound management
- PVN-729 Single-port fallback
- PVN-730 TLS/REALITY key lifecycle
- PVN-731 Geo asset updater
- PVN-732 Xray routing editor
- PVN-733 Sing-box route editor
- PVN-734 Protocol migration assistant
- PVN-735 Protocol feature flags
- PVN-736 Protocol rollout canary
- PVN-737 Protocol rollback
- PVN-738 Protocol node capability matrix
- PVN-739 Protocol-specific port management
- PVN-740 Protocol-specific certificate management
- PVN-741 WireGuard peer/device model
- PVN-742 WireGuard QR output
- PVN-743 WireGuard route policy
- PVN-744 Xray inbound templates
- PVN-745 Xray outbound templates
- PVN-746 REALITY key rotation
- PVN-747 Hysteria2/TUIC certificate workflow
- PVN-748 Sing-box config-profile templates
- PVN-749 Clash/Mihomo profile templates
- PVN-750 Base64 template customization
- PVN-751 Subscription format preview
- PVN-752 Subscription format validation
- PVN-753 Client User-Agent analytics privacy-safe
- PVN-754 Protocol connection diagnostics
- PVN-755 Protocol install preflight
- PVN-756 Protocol node upgrade compatibility
- PVN-757 Protocol traffic reconciliation
- PVN-758 Cross-protocol quota sharing
- PVN-759 Cross-protocol device limit
- PVN-760 Cross-protocol expiry handling
- PVN-761 Cross-protocol renewal
- PVN-762 Cross-protocol audit events
- PVN-763 Cross-protocol notifications
- PVN-764 Protocol-specific rate limiting
- PVN-765 Protocol-specific routing policies
- PVN-766 Outbound pool per protocol
- PVN-767 Load balancing per protocol
- PVN-768 Failover per protocol
- PVN-769 Protocol maintenance/drain behavior
- PVN-770 Protocol node smart recommendation
- PVN-771 Protocol health score
- PVN-772 Protocol metrics Prometheus labels
- PVN-773 Protocol Grafana panels
- PVN-774 Protocol admin mobile UX
- PVN-775 Protocol subscription mobile UX
- PVN-776 Protocol permissions/RBAC
- PVN-777 Protocol reseller scopes
- PVN-778 Protocol billing metadata
- PVN-779 Protocol migration dry-run
- PVN-780 Protocol migration rollback
- PVN-781 Protocol compatibility test suite
- PVN-782 Karing multi-format compatibility
- PVN-783 v2rayNG compatibility
- PVN-784 V2Box compatibility
- PVN-785 Mihomo compatibility
- PVN-786 Sing-box client compatibility
- PVN-787 WireGuard client compatibility
- PVN-788 Xray core version pinning
- PVN-789 Sing-box version pinning
- PVN-790 GeoIP/GeoSite version pinning
- PVN-791 Protocol release channel
- PVN-792 Protocol security audit
- PVN-793 Protocol privacy audit
- PVN-794 Protocol docs Persian
- PVN-795 Protocol docs English
- PVN-796 Protocol illustrated guides
- PVN-797 Protocol regression suite
- PVN-798 Universal-control-plane readiness gate
- PVN-799 Protocol release sign-off

## PVN-800..899 — install, update, backup, rollback, CI/CD, HA and DR

- PVN-800 `pvnetwork status`
- PVN-801 `pvnetwork doctor`
- PVN-802 `pvnetwork backup`
- PVN-803 `pvnetwork update`
- PVN-804 `pvnetwork rollback`
- PVN-805 Migration verification before update
- PVN-806 Automatic rollback on failed health
- PVN-807 Stable/beta release channels
- PVN-808 Fresh-install CI on disposable environment
- PVN-809 Disposable node auto-deploy E2E
- PVN-810 Installer OS preflight
- PVN-811 Installer disk/RAM preflight
- PVN-812 Installer port-conflict check
- PVN-813 Existing-service safety check
- PVN-814 Installer PostgreSQL setup option
- PVN-815 Installer Nginx setup option
- PVN-816 Installer TLS/Let's Encrypt option
- PVN-817 Minimal firewall-rule option
- PVN-818 Installer idempotency
- PVN-819 Installer noninteractive mode
- PVN-820 Node-installer idempotency
- PVN-821 Node-install rollback
- PVN-822 Node-installer checksum verification
- PVN-823 Update artifact checksum verification
- PVN-824 Signed release artifacts
- PVN-825 SBOM generation
- PVN-826 Dependency-lock verification
- PVN-827 DB backup before migration
- PVN-828 DB restore rehearsal
- PVN-829 PostgreSQL HA guide
- PVN-830 Control-plane HA guide
- PVN-831 Reverse-proxy HA guide
- PVN-832 Disaster-recovery runbook
- PVN-833 Automated DR restore test
- PVN-834 Release candidate checklist
- PVN-835 Release smoke test
- PVN-836 Upgrade-from-previous test
- PVN-837 Rollback-to-previous test
- PVN-838 Changelog automation
- PVN-839 Release-notes automation
- PVN-840 Screenshot refresh workflow
- PVN-841 Docs link checker
- PVN-842 Public-data/secret scan gate
- PVN-843 Branch protection policy
- PVN-844 Required CI status checks
- PVN-845 Conventional commit policy
- PVN-846 Version-bump automation
- PVN-847 Release artifact retention
- PVN-848 Support matrix documentation
- PVN-849 Upgrade compatibility matrix
- PVN-850 tmux/persistent maintenance session runbook
- PVN-851 Remote access watchdog/service for maintenance connector
- PVN-852 Maintenance session naming/ownership policy
- PVN-853 Read-only Production health command
- PVN-854 Pre-deploy backup manifest
- PVN-855 Post-deploy health manifest
- PVN-856 Rollback verification manifest
- PVN-857 Database migration dry run
- PVN-858 Database migration checksum
- PVN-859 Schema drift detection
- PVN-860 Dependency update policy
- PVN-861 Node.js/Python supported-version policy
- PVN-862 Ubuntu/Debian support matrix tests
- PVN-863 Fresh-server installer screenshot/guide
- PVN-864 Node-installer screenshot/guide
- PVN-865 Update screenshot/guide
- PVN-866 Rollback screenshot/guide
- PVN-867 Backup/restore screenshot/guide
- PVN-868 Installer telemetry-free policy
- PVN-869 Installer secret-output minimization
- PVN-870 Installer generated-password handling
- PVN-871 Installer CORS/public URL validation
- PVN-872 Installer reverse-proxy validation
- PVN-873 Installer health retry policy
- PVN-874 Update lock to prevent concurrent upgrades
- PVN-875 Backup lock to prevent conflicting restore
- PVN-876 Restore maintenance-mode workflow
- PVN-877 Release asset reproducibility
- PVN-878 Reproducible frontend build check
- PVN-879 Python dependency reproducibility
- PVN-880 Release artifact content manifest
- PVN-881 Release artifact secret scan
- PVN-882 Release artifact forbidden-file scan
- PVN-883 Release checksum verification docs
- PVN-884 Release signature verification docs
- PVN-885 Release known-issues section
- PVN-886 Release upgrade notes
- PVN-887 Release rollback notes
- PVN-888 Node compatibility notes
- PVN-889 DB migration notes
- PVN-890 Backup compatibility notes
- PVN-891 Release smoke on fresh install
- PVN-892 Release smoke on upgrade
- PVN-893 Release smoke on rollback
- PVN-894 Production canary deploy procedure — Production verified in v1.0.13; immutable release publication pending.
- PVN-895 Production health observation window
- PVN-896 Release incident rollback procedure
- PVN-897 Release postmortem template
- PVN-898 Release automation regression suite
- PVN-899 Operations release sign-off

## PVN-900..999 — migration and ecosystem compatibility

- PVN-900 Import from Marzban
- PVN-901 Import from 3X-UI
- PVN-902 Import from Hiddify
- PVN-903 Import from Remnawave
- PVN-904 Import from generic OpenVPN CSV
- PVN-905 Migration dry-run report
- PVN-906 Migration rollback snapshot
- PVN-907 Legacy upstream-panel migration assistant
- PVN-908 Subscription compatibility checker
- PVN-909 Client compatibility matrix
- PVN-910 Karing compatibility test
- PVN-911 v2rayNG compatibility test
- PVN-912 V2Box compatibility test
- PVN-913 Mihomo compatibility test
- PVN-914 OpenVPN Connect compatibility test
- PVN-915 Cisco AnyConnect client compatibility test
- PVN-916 Mobile Safari subscription test
- PVN-917 Android Chrome subscription test
- PVN-918 Desktop browser subscription test
- PVN-919 Internationalization translation coverage
- PVN-920 RTL screenshot regression
- PVN-921 LTR screenshot regression
- PVN-922 Public demo mode
- PVN-923 Demo-data generator
- PVN-924 Sanitized documentation snapshot generator
- PVN-925 Import field-mapping UI
- PVN-926 Import duplicate strategy
- PVN-927 Import validation errors UI
- PVN-928 Import rollback UI
- PVN-929 Migration audit trail
- PVN-930 Client version support matrix
- PVN-931 Client deep-link support matrix
- PVN-932 Client QR support matrix
- PVN-933 Client subscription format matrix
- PVN-934 Client troubleshooting guide
- PVN-935 OS/browser compatibility matrix
- PVN-936 Mobile safe-area compatibility matrix
- PVN-937 RTL browser compatibility
- PVN-938 Accessibility browser compatibility
- PVN-939 Upgrade migration from v1.0
- PVN-940 Upgrade migration from legacy/future minor-version schemes
- PVN-941 DB schema compatibility validator
- PVN-942 API compatibility validator
- PVN-943 Subscription backward-compatibility validator
- PVN-944 Node-agent compatibility validator
- PVN-945 Node version migration assistant
- PVN-946 External panel discovery import wizard
- PVN-947 Sanitized migration report export
- PVN-948 Demo-mode read-only guard
- PVN-949 Public demo reset scheduler
- PVN-950 Ecosystem regression suite
- PVN-951 Client guide screenshots Persian
- PVN-952 Client guide screenshots English
- PVN-953 Karing guide
- PVN-954 OpenVPN Connect guide
- PVN-955 AnyConnect guide
- PVN-956 v2rayNG guide
- PVN-957 V2Box guide
- PVN-958 Mihomo guide
- PVN-959 Sing-box guide
- PVN-960 WireGuard guide
- PVN-961 Windows compatibility audit
- PVN-962 Android compatibility audit
- PVN-963 iOS compatibility audit
- PVN-964 Linux compatibility audit
- PVN-965 macOS compatibility audit
- PVN-966 Browser download behavior audit
- PVN-967 Subscription MIME/content-type audit
- PVN-968 Content-Disposition filename audit
- PVN-969 Unicode username/download filename audit
- PVN-970 QR encoding audit
- PVN-971 Clipboard compatibility audit
- PVN-972 Push notification browser support matrix
- PVN-973 PWA install support matrix
- PVN-974 Offline admin shell behavior
- PVN-975 Demo/privacy disclaimer
- PVN-976 Open-source attribution audit
- PVN-977 License compatibility audit
- PVN-978 Public issue template privacy warning
- PVN-979 Public bug-report sanitization guide
- PVN-980 Public support bundle sanitizer
- PVN-981 Migration performance benchmark
- PVN-982 Large-user-count UI benchmark
- PVN-983 Large-node-count UI benchmark
- PVN-984 Large-session-count benchmark
- PVN-985 Subscription page performance benchmark
- PVN-986 Mobile performance benchmark
- PVN-987 Low-bandwidth admin usability test
- PVN-988 High-latency admin usability test
- PVN-989 Offline-node partial-failure UX test
- PVN-990 Browser refresh/state recovery test
- PVN-991 Session-expiry UX test
- PVN-992 API outage UX test
- PVN-993 DB outage recovery UX test
- PVN-994 Node outage recovery UX test
- PVN-995 Cross-version restore compatibility test
- PVN-996 Ecosystem docs link checker
- PVN-997 Public docs screenshot sanitizer test
- PVN-998 Ecosystem release audit
- PVN-999 Ecosystem release sign-off

## Rule

Every applicable capability discovered later receives an unused stable ID in the correct range. Never recycle an ID from a completed, rejected, deferred or superseded item. Competitor-derived tasks remain research inputs until Product fit and Production safety are confirmed.

## PVN-1037 final immutable-artifact preparation

Implementation `7db59e14b09ba7c1bccabb80d6d6dda214d72e80` passed CI [38973202731](https://github.com/DashSaman/OV-PvNetwork/actions/runs/38973202731): 726 discovered tests plus separate root/native/security/browser gates; all three Ubuntu 22.04/24.04 and Debian 12 fresh/repeat systemd jobs installed the same source SHA256 `a8556397a0c6d79ad5a1047187d874d02ab169ea27327740a93ad721522bbc26`. Native same-host backup restored/fingerprinted 32 PostgreSQL tables and verified six runtime files and five checksums. An isolated clone restored, migrated and served the candidate health/UI assets successfully; the live environment, proxy and protected service PIDs stayed unchanged. Production remains 1.0.40. These preparation results do not authorize deployment. The final source commit and official public bootstrap require their own exact CI/download checks.

The public-bootstrap QA helper and ancestry-only merge preserve the separately reviewed sequential task commits. Manifest channel is the intended promotion destination; the GitHub release remains explicitly QA/prerelease until applicable gates pass. No public stable promotion or new Production activation has occurred. Native security scan metadata remains partial/unsealed; five validated findings and their fixes remain recorded.

PVN-1038 validation: actual old built-preview failure reproduced; corrected full EN/FA x two themes x nine widths x native 100/125/150% zoom matrix PASS (108 cases, 216 actual browser downloads), with empty/failed-list no-request checks. Quiet lint/build, both frozen locks and public material guard PASS. Exact frozen-source CI/public artifact/native preparation/Production remain gates.

PVN-1038 release metadata correction: initial CI caught backend/version.py and three current-version contract expectations still at 1.0.53; aligned them with 1.0.54. Two applicable metadata contracts pass on Windows UTF-8; the POSIX-only settings module remains Linux CI coverage. Bilingual primary installer commands now pin this patch rather than obsolete v1.0.40. No old tag/assets changed.

## Final v1.0.54 QA checkpoint

Exact source `83badfdf05b3101e6b61a909ea4a667fd3fb0583`, archive SHA256 `f64bf8b0d93485334aaf30262fdd5fc1e9808a7ee12ecfd350ef4b28cb499ed8`, complete CI `38979371833`, public bootstrap `38980569129` on all three supported systemd distributions, anonymous asset verification and native backup/clone-canary PASS. Main includes all prior tasks and PR69 without source-tree changes. [Evidence and explicit limits](docs/VALIDATION-v1.0.54.md). Production remains 1.0.40; owner-authorized maintenance/activation and final stable promotion remain open. Native scanner metadata remains partial/unsealed. No task is marked DONE from QA publication alone.
