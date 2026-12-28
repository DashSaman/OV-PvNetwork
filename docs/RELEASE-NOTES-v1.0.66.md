# PVNetwork v1.0.66 — PVN-1054

The public bootstrap protects the streamed script from package-manager input reads. The installer sets the public ACME directory to 0755 even under a restrictive umask. The exact site root redirects to the configured path after setup or TLS activation. The pre-certificate challenge site still returns 503 outside the challenge path.

[Validation](VALIDATION-v1.0.66.md)

[Fresh installation in pictures](LAB-INSTALL.fa.md#https)

```bash
curl -fsSL https://raw.githubusercontent.com/DashSaman/OV-PvNetwork/v1.0.66/install.sh | sudo bash -s -- --domain panel.example.com --email operator@example.com
```
