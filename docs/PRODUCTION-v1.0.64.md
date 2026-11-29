# PVN-1049 production verification

The exact v1.0.64 source is `7a70fcf4a64d9ac427c599e818ea1fd59795c9f1`. The published archive SHA-256 is `1316e0ef69c4189081bac47bb21649035fc4701dd43e8ad784202e8a0744af89`.

- [Push CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46281336457) and [pull-request CI](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46281341580) passed. The published artifact was downloaded anonymously and matched the published digest. [Public x86](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46283680883) and [public ARM](https://github.com/DashSaman/OV-PvNetwork/actions/runs/46283680653) fresh/repeat installation jobs passed for all three supported distributions on both architectures.
- The private peer roles passed pinned-host access checks. The candidate required an interactive main administrator and returned status and a completed OpenVPN handshake for each of the four routes. The legacy node's read-only status peer reported a complete, fresh session snapshot.
- Before activation, an isolated restore of the panel's PostgreSQL backup verified all 33 tables. Activation preserved the same account and assignment snapshot, the exact four published OpenVPN profiles, and the protected service process IDs. The previous application remained available for rollback.
- The live admin page exposed all four routes and completed a connection test from Persian mobile and English desktop browser sessions. The gateway's process IDs and configuration digest matched the baseline. Its configured defaults remained effective throughout the switch verification.
- For each idle node, the panel applied and cleared a runtime selection using that node's current default. It also refused a switch when earlier probe sessions were still reported active. Alternate tunnel paths were left available for the operator and were outside the live switch verification.

The distributed profile endpoint, port and credentials remain independent of gateway runtime selection. The monitoring account has a 90-day lifetime. The private UDP probe profiles request an explicit exit, and idle detection uses the live status reported by the nodes. Keep profiles and exact peer addresses outside the repository.

[Synthetic English example](evidence/pvn-1049-tunnels-en.png) · [نمونهٔ فارسی](evidence/pvn-1049-tunnels-fa.png)
