# PVNetwork v1.0.69 candidate · PVN-1057

[فارسی](RELEASE-NOTES-v1.0.69.fa.md) · [Monitoring screenshots](UI-GUIDE.md#candidate-68) · [Deployment results](DEPLOYMENT-v1.0.69.md)

## Changes since v1.0.68

The native agent persists counters every second. It aggregates history only when a report is requested. Overlapping authenticated requests share one read on a worker thread. A later request reads fresh data. Final disconnect records commit together before their files are retired. Replaying a record keeps the largest RX and TX value per session. Pending OpenVPN handshakes named exactly `UNDEF` are excluded. Existing rows remain on disk.

The panel refreshes up to 100 existing leases at a time for an authenticated node. It checks user assignments and limits across nodes. Missing, stale or over-limit locks use the same policy as individual heartbeats. PostgreSQL uses ordered user locks and avoids index creation in normal traffic. One complete snapshot still reconciles disappeared sessions with a 15-second grace period. A partial status is never sent as an empty list. A panel returning HTTP 404 or 405 on the new route triggers individual callbacks. A timeout, malformed result, or batch-wide denial cannot trigger a client disconnect.

## Verification and rollout

With 1,000 synthetic sessions the native callback test counted 10 batches and one snapshot instead of 1,001 requests. The 1,200-row snapshot test uses three write statements. Eight simultaneous acquisition and recovery requests on two synthetic nodes retained one lock for a one-device account in an isolated PostgreSQL cluster. These are fixture results. The browser layout and VPN data path are unchanged.

Deploy the panel first. Verify the running release and database, rehearse a new backup, and retain the prior application for rollback. Existing agents continue to use individual callbacks. Upgrade a compatible native agent separately after checking its own runtime and preserving its ledger. Reverting the panel leaves native agents able to fall back. There is no schema change and no need to restart OpenVPN. The public installer keeps its published pin.

The [Go reader](../experiments/session-reader/README.md) runs only against generated input. Its comparison includes the cost of transferring results back to Python. It is excluded from production node bundles.
