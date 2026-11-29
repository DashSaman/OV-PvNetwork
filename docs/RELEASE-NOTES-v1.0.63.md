# PVNetwork v1.0.63 candidate — PVN-1048

- Bulk status uses the standard per-node client identity and reports incomplete node synchronization. Bulk reset takes the current counters as a baseline before clearing usage and preserves the subscription expiry.
- Transfer and rebalance stage the destination and verify its existing or newly provisioned profile before releasing the source. A live source session defers the move. Where provisioning is pending, both assignments can remain available until a safe retry.
- Expired, disabled, and quota-exhausted accounts retain their subscription page and its URL. OpenVPN downloads resume at the same URL after eligibility is restored. Eligible profiles keep their existing endpoint, protocol, certificate and port.
- The Operations Center shows completed and incomplete accounts separately. Review incomplete rows before retrying a batch.
- The subscription page serves the existing logo through a dedicated same-origin image endpoint. It can render when the reverse proxy cannot read the private release directory directly.
- The node-agent lock uses OpenTelemetry API 1.45.2, the fixed version reported by the release dependency audit.

The focused Linux regression run uses SQLite with synthetic users and stub node clients. Deployment and release gates are recorded in the active task ledger.
