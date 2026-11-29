# PVN-1048 production verification

The panel is running v1.0.63 as released from `e68e4cebf4816627c88525da381d656d617c53b5`. The release archive SHA-256 is `af87402b606e3568c604e0c7bf38314e2f0f1c89c236f562486dd6ef396e3d8b`.

- Exact-source [push CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46280626455) and [pull-request CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46280631729) passed. The published artifact was downloaded anonymously and its SHA-256 matched the release checksum. Three [x86](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46282820512) and three [ARM](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46282819801) public installation jobs passed their fresh/repeat checks.
- A native PostgreSQL dump completed an isolated restore of 33 tables. The candidate passed startup, an expired subscription download refusal, anonymous logo download and custom-path frontend asset checks in an isolated process.
- The panel service was restarted for activation. Local and public health passed. The account identities, entitlements, assignments, node endpoint fields and byte digests of four working profiles matched before and after activation. VPN, gateway, reverse proxy and other protected service processes retained their process IDs. The previous panel release and verified database copy are retained for recovery.
- Bulk results were exercised in Chromium at phone, tablet and desktop sizes in both languages. Subscription image loading was also verified with the existing public page at all three viewport sizes.

Host addresses, identities, raw profiles and backup paths are retained with private operational receipts.

[Synthetic English example](evidence/pvn-1048-bulk-en.png) · [نمونهٔ فارسی](evidence/pvn-1048-bulk-fa.png)
