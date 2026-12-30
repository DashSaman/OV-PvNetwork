# PVN-1056 · v1.0.68 source candidate

[فارسی](RELEASE-NOTES-v1.0.68.fa.md)

[Desktop and phone walkthrough](UI-GUIDE.md#candidate-68)

## What changes from v1.0.67

- **Add user.** Eligible nodes are selected even when the list arrives after the dialog opens. Refreshing the list preserves manual exclusions. Errors in the sign-in and backup forms are darker in the light theme.

- **Sign in.** Use a six-digit authenticator code or an unused recovery code when two-factor authentication is enabled. Persian and Arabic numerals work. A busy form prevents repeat submissions. A rate limit, connection error and second-factor error now have different messages.
- **Users.** The panel waits for the first successful load before showing counts or an empty list. A failed refresh leaves the previous list in view with a warning and a retry button. When the last page becomes empty, the table displays the last remaining page. Previous and next buttons have accessible names and follow the reading direction.
- **Dashboard.** Concurrent readers share a short-lived sample. Each reseller still receives a separately filtered presence view. Hidden tabs pause periodic reads of live metrics, user lists and node health. Upload and download sparklines use the same bit units.
- **Light theme.** The traffic label and backup instructions stay legible as you scroll under the mobile header.
- **Backups.** Listing is read-only. The dashboard shows the recorded creation check. A download checks the files again and includes the database rehearsal record if present. Change the number of days and select **Save** or press Enter. Zero disables automatic cleanup. The native backup process owns retention and protects recovery points.
- **Security.** Panel access tokens require expiry. One-time recovery claims are atomic. Sensitive API and subscription responses default to no-store. Audit events use server-generated request IDs and the same client address policy as access controls.

## Scope and verification

The login entry and module preloads in the local production build dropped from 1,068,889 to about 471,000 bytes before compression. English and Persian are bundled. The other eleven catalogs and feature pages load on demand. This comparison measures file size. Network conditions and device speed determine actual latency. The CI budget is 550,000 bytes raw and 185,000 gzip bytes.

Fresh SQLite databases use SQLite-compatible generated primary keys. Existing databases are left intact. Inspect older SQLite schemas separately before upgrading. PostgreSQL keeps its original primary key types. The backup API keeps the fully checked default listing for existing clients. The panel requests `?summary=true` to avoid hashing large files on every visit.

Before an upgrade, save the running application, configuration and matching keys privately. Take a native database backup and restore it in isolation. Record the previous entry point. For an application rollback with compatible schema, switch back to that build and check health, sign-in and subscriptions. Restoring an old database over new usage can lose data.

The [owner-authorized panel deployment](DEPLOYMENT-v1.0.68.md) passed a separate database restore and live checks. The public installer remains pinned to v1.0.67. The deployment did not change database schemas or VPN nodes.
