# PVNetwork follow-up review

[فارسی](REVIEW-1056.fa.md) · [Review #94](https://github.com/DashSaman/OV-PvNetwork/pull/94) · [Release order](../AGENTS.md#review-queue-following-pvn-1056)

This is a review stack on candidate #93. All 20 items remain open for individual release checks. Keep the published installer pin and deployed services unchanged. Tests use synthetic data, private temporary directories and disposable signing keys.

## What to check in the panel

| Task | Change and scope |
|---|---|
| PVN-616 | Users now requests a page, scoped counts, stable sort and literal search. Tests cover 10,000 accounts, ownership changes and an empty last page. Older list responses still work. |
| PVN-508 | For a new HTTPS sign-in the browser uses a Secure, HttpOnly, SameSite=Strict cookie. Check current and other sessions in Security, then revoke another session. Older bearer clients keep their existing behavior. Verify the trusted proxy preserves HTTPS and origin. |
| PVN-516 | New API keys require an explicit scope selection. Review expiration, warning and last use. The form defaults to 30 days. Existing keys are unchanged. Confirm the prefix before revoking a key. Cancellation sends no request. |
| PVN-1010 | Subscription scripts use a separate nonce on each response. Check QR, copy, download and keyboard behavior. |
| PVN-404 | Operations shows disk warnings at 80% and 90%. Growth estimates need at least 24 hours in the same process. The disk reading uses the panel state volume. On demand, PostgreSQL reports database, audit log and usage history sizes including indexes. These may be on a different host. For SQLite the database figure is the main file size. Daily history rows are an estimate at 48 samples per account. |
| PVN-442 | Review process memory, error counts and p95/p99 latency over up to 2,048 samples per category. A restart resets these measurements. |
| PVN-801 | Open the connection checklist and export aggregate diagnostics. Review the export before sharing. Addresses, account names, request paths and secrets are excluded. |
| PVN-626 | Filter up to 24 recent installation, transfer and restore journals. Reopening the browser resumes status checks without repeating a job. Verify the last result before deciding to retry. |
| PVN-457 | Diagnostic logs rotate at 8 MiB with three older files. The panel reads at most 64 KiB for the tail. Audit data stays separate. |
| PVN-625 | Periodic node reports reconcile up to 500 session IDs per write. A test with 800 refreshes and 400 stale locks took three writes on SQLite and PostgreSQL. Separate node assignments, new locks and newer heartbeat timestamps are preserved. Tasks use host-local scheduling locks. Provision a private writable worker directory. Shared request counts require the process environment setting `PVNETWORK_SHARED_LIMITS=1` and private local storage under `/run`. Keep one worker until cross-worker callbacks are validated. Test notifications retry a short SQLite reservation conflict once and recheck the subscription. A persistent lock returns 503 without sending. The hourly budget and provider call are never replayed after dispatch. |
| PVN-137 | The browser test measures script requests, compressed bytes, transfer and readiness on cold and warm routes under constrained networking. It uses synthetic API responses. |
| PVN-938 | Operator workflows cover 13 mobile locales plus Persian and English tablet and desktop. The API key table is keyboard-focusable even with no active buttons. Verify arrow scrolling, long text, focus return and RTL rate units. All 13 catalogs include the new operation, disk, session, API key, backup and tunnel messages. Browser checks compare visible labels with the selected catalog. A real NVDA and VoiceOver review is outstanding. |
| PVN-890 | Upload preflight checks size and space. The web limit stays at 240 MiB. Larger offline comparisons spill sorted rows to private temporary storage. Reserve free space for temporary files and the copy. |

## Offline exercises

Use the candidate's Python environment on an isolated Linux host. Set the quoted variables to private absolute paths. Each output must be new. Use only a verified offline SQLite snapshot with no sidecars. Keep the original encrypted backup and matching configuration separately. These are independent commands. Run the staging lines only after reviewing the corresponding check. Never point them at a running database.

~~~bash
python scripts/pvnetwork_sqlite_ids.py "$SNAPSHOT"
python scripts/pvnetwork_sqlite_ids.py "$SNAPSHOT" --stage "$NEW_DB"
python scripts/pvnetwork_history.py "$CHECKED_DB" --days 365
python scripts/pvnetwork_history.py "$CHECKED_DB" --days 365 --stage-daily-copy "$DAILY_DB"
python scripts/pvnetwork_field_rotation.py "$CHECKED_DB"
python scripts/pvnetwork_field_rotation.py "$CHECKED_DB" --stage "$REKEYED_DB" --new-key-file "$NEW_KEY_FILE"
~~~

- **PVN-805** checks seven SQLite ID columns. An exit code of 1 requests schema review. Code 2 means the check could not run. Only the recognized legacy layout can be repaired on a separate copy. Use a copy that passes the check as `CHECKED_DB`.
- **PVN-836** rehearses sign-in, reseller visibility, subscription access and rollback. In the isolated 1.0.67 → candidate → 1.0.67 exercise, all 120 accounts remained, 80 were visible to the reseller, and the original snapshot hash was unchanged. A separate PostgreSQL 16 rehearsal exercised 1.0.66 → 1.0.67 → 1.0.68 → review → 1.0.66. The older application read newer usage before an isolated restore of the original backup. Verify current writes and rollback compatibility separately on the target version.
- **PVN-404** previews older usage samples. The optional copy retains the last sample for each user per UTC day outside the selected window. This discards intraday detail on that copy. No automated production purge is enabled.
- **PVN-518** uses the original configuration for the check. Obtain a fresh independent Fernet key from private storage in a file accessible only to its owner. Rehearse the rewrapped copy with `PVNETWORK_FIELD_KEY` set in its isolated configuration. Verify TOTP, Telegram and router fields before changing the JWT secret. Keep the AnyConnect key separate. Native restores reject a mismatched field key before maintenance. Recover older backups with their original keys offline. Roll back the database and matching configuration together.
- **PVN-518** for a signed PostgreSQL backup, use `recover` with both `--rehearse-postgres` and `--rehearse-fields` as described below. The private cluster tests a temporary key on the three protected fields, rolls back the transaction and compares every table again. A wrong key stops recovery before file publication. Only counts are reported. This leaves the original dump and configuration intact.
- **PVN-518** for host access, confirm console recovery, a verified backup and the host fingerprint independently. Keep the existing session open. Test a unique replacement key in a second session, update each dependent service, verify health and only then revoke the old access. Work on one host at a time. No live credentials changed.
- **PVN-809** exercises the panel API, source packaging, pinned SSH transfer and authenticated HTTPS status check over loopback. A disposable responder verifies the bundle and returns a test receipt without executing the installer. Successful health finalizes registration. An HTTP 503 or a certificate different from the one supplied over SSH triggers rollback and leaves no node row. The HTTPS server with a mismatched certificate receives no API key. For external acceptance use a disposable VPS with a verified snapshot and provider-confirmed host fingerprint. Install from the panel, check public TLS, use a test subscription from a separate network, confirm DNS, egress, traffic accounting and disconnect, then restore the disposable host. Verify active nodes were unaffected.
- **PVN-504** is a separate virtual-authenticator pilot. With Playwright Chromium installed, the locked backend dependencies and `webauthn==3.1.0` in a disposable environment, run `PV_PILOT_PYTHON=/path/to/venv/bin/python node frontend/tests/passkey-pilot.mjs`. The pilot cancels one browser prompt, checks that no grant was issued and uses fresh challenges for three sign-ins across two virtual authenticators. It uses temporary SQLite data and panel authorization code to allow user reads, deny writes and settings access, reject recovery-code reuse and revoke both temporary grants. Enrollment, account recovery and a new operator role in the real panel remain outside this pilot.

## Protected backups and build inventory

The recovery tool stages all files in a private directory on the destination filesystem. On Linux it uses `renameat2(RENAME_NOREPLACE)` to publish the complete directory in one step. Use a filesystem that supports this operation. An incomplete transfer, a failure while syncing a file or a destination created by a concurrent recovery leaves the requested output absent or unchanged. If syncing the parent directory fails after the rename, verify the existing output before retrying.

**PVN-521** requires independently confirmed full GPG fingerprints. Use separate backup signing and recovery keys. Run the recovery command on an isolated recovery host with the recovery secret and only the signer's public key. Plan for private temporary plaintext storage. A verified SQLite restore is included. For PostgreSQL, add `--rehearse-postgres` to the recovery command on a disposable Linux host as a non-root user. Put matching PostgreSQL server and client tools on PATH and allow space for the restored database. The tool creates a temporary cluster on a private Unix socket, restores as a restricted role and checks each table before returning files. Without this option, PostgreSQL recovery only checks the archive. Configure and test off-site storage and periodic recovery separately. The tool does not send files.

~~~bash
python scripts/pvnetwork_artifacts.py seal "$VERIFIED_BACKUP" "$SEALED" --signer "$BACKUP_SIGNER" --recipient "$RECOVERY"
python scripts/pvnetwork_artifacts.py recover "$SEALED" "$RESTORED_DIR" --signer "$BACKUP_SIGNER"
~~~

**PVN-824**

Use a release archive named `pvnetwork-panel-v<version>.tar.gz`. The signer checks the embedded versions and compares both Python lockfiles and the frontend lockfile against the reviewed checkout. A mismatch stops the process before signing. Budget private temporary space for the archive and its extracted source. AMD64 and ARM64 inventories use separate signatures.

~~~bash
python scripts/pvnetwork_artifacts.py attest "$ARTIFACT" "$ARTIFACT.amd64.cdx.json" --signer "$RELEASE_SIGNER" --arch amd64
python scripts/pvnetwork_artifacts.py verify "$ARTIFACT" "$ARTIFACT.amd64.cdx.json" --signer "$RELEASE_SIGNER"
~~~

Use a separate release signer and the actual target architecture. The signed CycloneDX inventory identifies locked Python and JavaScript dependencies, artifact digest, version and CPU. It does not enumerate every system package on the host. Verify the inventory and its `.sig` on a matching CPU. The independently trusted bootstrap can enforce verification using an absolute public `PVNETWORK_SIGNING_KEYRING` and full `PVNETWORK_SIGNER_FINGERPRINT` together. Only enable this for releases with matching published signatures. Existing public assets remain unchanged.

## Local acceptance evidence

**PVN-938.** The light subscription theme rendered the username at about 1:1 contrast. Both themes now use opaque heading colors, distinct status colors and readable text on offline cards. The browser test serves the actual logo and checks painted text while scrolling the page and opening the QR dialog. Persian and English passed at 390, 768 and 1440 pixels in each theme. The automated scanner still flags layered backgrounds for review. The additional pixel measurements cover visible samples. A separate local check switched themes and operated the QR dialog in Chromium, Firefox and WebKit using emulated touch or a mouse. Physical screen-reader testing remains open.

**PVN-809.** On a fresh guest with the accounting change, two separate OpenVPN connections each carried 557,056 verified payload bytes and passed DNS and HTTPS checks. After disconnect, the ledger had two sessions for one test user and no pending hooks. Two authenticated reads over HTTPS matched the ledger total of 1,244,796 bytes in both directions combined. The status file showed no connected clients. Neither service restarted. This is a local VM exercise.

The Persian add-node form sent one request to the deployment API and followed the job to completion. The administrator session and unrelated dashboard calls used fixtures. On the fresh guest all 664 original packages kept their versions, four new packages were installed and the uv executable was owner-only. A pending OpenVPN handshake appeared as `UNDEF` before authentication. The node omits that exact placeholder from user totals and heartbeat samples. A replay against a copy confirmed that historical rows were retained and the authenticated client's traffic was unchanged. Existing nodes need an agent update to use this accounting change.

An isolated Ubuntu 24.04 KVM guest reproduced two failures in the panel's node installer. Passwordless sudo discarded the SSH peer address, then installing the system venv package would have upgraded seven existing packages. The login shell now passes the peer separately to the installer. An explicit source IP still takes precedence. The node extracts the native uv executable from the project's checksum-verified wheel. The package plan still refuses upgrades and removals. The panel installer retains its own Python environment.

The panel deployment API used an isolated administrator fixture, a pinned SSH host key and a private controller CA. It installed and finalized a fresh node with the source IP field empty. The test retrieved a disposable user profile. An OpenVPN client in a separate network namespace with no direct internet route checked 557,056 bytes through the tunnel, queried the pushed DNS resolver and received HTTPS 200 with certificate verification. The guest and client shared one physical host. Public VPS routing, a separate access network and the production control plane have not been tested with these changes.

The login test runs against the built panel with simulated HTTP replies. In `frontend`, run `npx playwright install chromium firefox webkit`, `npm run build` and `node tests/login-accessibility.mjs`. Each engine checks keyboard navigation, the link between the one-time code and its alert, Persian and Arabic digits, recovery text, rate limiting and unavailable service responses. The four layouts span 360 to 1366 pixels. They passed locally. A screen reader on a physical device still needs to confirm what an operator hears.

The two-key pilot now cancels replacement enrollment after recovery. No credential or grant is issued, the previous session remains revoked and retry uses a fresh challenge. The offline SQLite tool rejects reuse of the current field key even when called from Python and limits the staged copy to its owner. No production key was rotated.

The node worker now records a failed job if startup or database access fails. If the panel cannot prove whether registration committed, inspect the panel row and the node transaction before retrying. It leaves the remote installation in place in this case. Backup export rejects a failure marker and inconsistent checksum lists. The release inventory is published after its signature. An interrupted write test checks that retry works and a competing file survives. Disposable signing keys are used throughout.

The PostgreSQL 16 rehearsal checked 10,000 synthetic rows with both legacy and separate field keys. Both configurations passed the temporary rewrap and transaction rollback. An incorrect field key and incorrect row count were refused. Additional tests interrupted the encrypted transfer and the second file write, and created a competing empty destination. All three stopped without publishing partial data. A retry in a fresh directory passed. These checks used one physical machine. Off-site recovery, console access, physical authenticators, screen readers and release signing still require independent acceptance.

In an isolated HTTPS panel with two browser contexts, the actual login, session listing, single-device revocation, reload, logout, key creation and revocation endpoints passed. The diagnostic download contained aggregate measurements only. Unrelated dashboard calls were simulated. In a separate PostgreSQL 16 rehearsal, a 10,000-row fixture with duplicates and nulls matched the previous fingerprint format and a native dump restored into a separate database. A local Nginx fixture served the new test certificate only after a successful reload.

## Measurements and limits

A local 270.1 MiB SQLite fixture with 61,440 synthetic rows used 30.6 MiB peak process RSS for the fingerprint and verified copy exercise. On the local browser fixture, compressed JavaScript was 157,346 bytes at login and 181,306 bytes for Users. Repeated visits transferred zero script bytes with that cache policy. These measurements depend on workload, hardware and cache policy. They do not measure production traffic. Check the latest commit's tests and independent acceptance evidence before promoting any item.
