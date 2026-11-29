# PVNetwork v1.0.65 candidate — PVN-1050

- Give the Router/MikroTik export an optional public `remote` host and use the `tcp` protocol spelling accepted by the RouterOS importer. The regular subscription profile keeps its original endpoint and certificate-only authentication.
- To configure a node, put exactly one hostname or IP address in the root-owned `public-host` file under its Router/OpenVPN state directory. Without this setting the exporter retains the original host. The export uses the configured Router listener port and rejects malformed overrides.
- Administrators can give the generated Router profile and its separate username and password to the operator for import into RouterOS. Store the private endpoint configuration outside source control.

[Validation](VALIDATION-v1.0.65.md)
