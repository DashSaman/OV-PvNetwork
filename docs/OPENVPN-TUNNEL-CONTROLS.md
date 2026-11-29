# OpenVPN tunnel controls

The main administrator can open **Operations → OpenVPN tunnels** to read a route, select an allowed tunnel, or test the current public OpenVPN endpoint. An empty controller configuration hides this section. Resellers and API tokens have no access.

- **Read status** reads the gateway's current override and configured defaults.
- **Apply selection** first checks that the corresponding OpenVPN node reports no active sessions. The gateway compares the requested change with the last status read by the administrator. Re-read after a conflict. Choosing the gateway default clears the override.
- **Test OpenVPN** uses a dedicated certificate-based monitoring account from an external observer and reports the time to OpenVPN initialization. It can check the route even when the gateway management peer is unreachable. The test does not measure VPN throughput or verify arbitrary alternate tunnels before they are selected.

Selection is limited to a runtime override. A gateway restart restores the existing configured defaults. The panel does not edit a subscription, publish a new port, restart the gateway or change its unrelated routes.

## Private setup

Install `scripts/pvnetwork-tunnel-peer.py` as a root-owned, non-writable executable on both peers. Use separate low-privilege SSH accounts for gateway control and connection probes. Restrict each key to the panel host's source address, disable forwarding/PTY, and pin the corresponding server host key in the panel's private `known_hosts` file. Use a dedicated identity for each role. The script is invoked only through a forced command such as the following, with an account-specific root-owned configuration file.

```text
restrict,from="<panel-source>",command="/usr/local/libexec/pvnetwork-tunnel-peer gateway /etc/pvnetwork/tunnel-gateway.json" <authorized public key>
```

For the probe account, substitute `probe` and its configuration filename. The peer accounts need no shell access, elevated privileges or capability to change network interfaces. The gateway reaches its existing **loopback** Xray `RoutingService` API. Limit the gateway configuration to dedicated OpenVPN balancers. It must define `xray`, `api_port`, `lock`, and `routes`. Each route key uses the panel alias and maps to `balancer` and `choices` (short ID → exact outbound tag). The lock must be writable by the peer account in a private runtime directory. The gateway's normal default outbound must appear in its allowlist too.

The external probe has OpenVPN 2.6 or compatible installed. Its configuration contains `routes`, with each alias mapping to `profile` and `lock`. Use privately provisioned monitor certificates and the same host, UDP port and protocol distributed through customer subscriptions. The peer account must be able to read the profiles and write its lock files. It must not own the profile files or their directory. The probe uses a null device and does not configure routes. Test certificates must be rotated before expiration. Keep this account separate from customer identities.

A legacy node that does not expose a live session count may use a separate read-only `session_peer` in its panel route. Its forced command uses the `sessions` role. Map the alias to its existing OpenVPN status file and a `max_age` in seconds based on the status update interval. Grant read access only to that status file. The helper checks the timestamp and completeness and returns only the session count. Without a valid snapshot, the panel refuses the switch.

The panel configuration defaults to `/etc/pvnetwork/tunnels.json`. To use another private path, set `PVNETWORK_TUNNEL_SETTINGS`. The file must be readable by the panel service and managed by the system administrator. Example shape with placeholders:

```json
{
  "gateway": {"user": "pvn-gateway", "host": "gateway.example.invalid", "port": 22, "identity": "/etc/pvnetwork/private/gateway", "known_hosts": "/etc/pvnetwork/private/known_hosts"},
  "probe": {"user": "pvn-probe", "host": "observer.example.invalid", "port": 22, "identity": "/etc/pvnetwork/private/probe", "known_hosts": "/etc/pvnetwork/private/known_hosts"},
  "routes": {"demo": {"node_id": 1, "label": "Demo node", "choices": {"main": "Primary", "backup": "Backup"}}}
}
```

Before enabling new routes, verify the configured node ID against the public profile destination and check every route from the observer. Runtime changes apply to subsequent route selections. The empty-session check is a fresh observation. An incoming connection can still race the check, so changes belong in an idle window.

For UDP monitoring profiles, set `explicit-exit-notify 1` so the server can release probe sessions promptly. The status file may take one update interval to reflect the disconnect. [OpenVPN 2.6 manual](https://openvpn.net/community-docs/community-articles/openvpn-2-6-manual/)
