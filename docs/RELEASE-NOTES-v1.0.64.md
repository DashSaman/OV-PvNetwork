# PVNetwork v1.0.64 candidate — PVN-1049

- Add OpenVPN tunnel status, an independent connection probe, and a per-node selection control to the Operations Center.
- Refuse route changes when an OpenVPN node has active sessions or when the administrator's status is stale. A read-only probe reports success, connection time, or the failure stage.
- Limit the control channel to configured OpenVPN balancers and outbound IDs. Runtime selection returns to the gateway default after a gateway restart. Customer subscription URLs and ports remain part of the unchanged data path.

[Private setup and operating limits](OPENVPN-TUNNEL-CONTROLS.md)
