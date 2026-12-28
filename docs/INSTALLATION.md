# Install PVNetwork

[Illustrated setup and first connection in Persian](START.fa.md) · These commands target the **v1.0.66 candidate** on a fresh server. [First-run validation](VALIDATION-v1.0.66.md) · [Stable v1.0.37](https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.37)

[فارسی](INSTALLATION.fa.md) · [README](../README.md) · [Illustrated manual](UI-GUIDE.md)

## 1. Choose the correct path

Fresh installation is for an eligible empty panel target. An existing `/opt/pvnetwork-panel`, panel unit/site, nonempty database or occupied required port is a reason to use the existing installation's verified update/adoption path. Do not reinstall over a working panel.

Use Ubuntu 22.04, Ubuntu 24.04 or Debian 12 on x86_64 or ARM64 with at least 1 GiB RAM and 3 GiB free disk. Check curl and sudo access before starting.

## 2. Install in private Setup Mode

Run this check on the fresh host first. When it prints `PASS`, run the installation command below.

```bash
curl -fsSL https://raw.githubusercontent.com/DashSaman/OV-PvNetwork/v1.0.66/install.sh | sudo bash -s -- --preflight
```

1. Log in with authorized root access. Check existing listeners, services and available resources before starting.
2. Run the version-pinned bootstrap on the fresh target:

```bash
curl -fsSL https://raw.githubusercontent.com/DashSaman/OV-PvNetwork/v1.0.66/install.sh | sudo bash -s --
```

3. Wait for the final verified result. The bootstrap validates the official archive/SHA256 and metadata; the native installer stages tools, dependencies, database, build, service and managed proxy before activation.
4. Read the initial credentials privately from `/etc/pvnetwork-panel/initial-credentials.txt` as root. This mode-0600 file is not intended for installation logs or public issues.
5. From your own computer, open an encrypted SSH forward, replacing the placeholders with your SSH account and host:

```bash
ssh -L 18443:127.0.0.1:18443 USER@SERVER
```

6. Keep that SSH session open and browse `http://127.0.0.1:18443/panel/` locally. Setup Mode binds to loopback; it is not a public URL and is not a remotely reachable controller for node deployment.

<a id="public"></a>
## 3. Fresh target with public HTTPS

The v1.0.66 installer prepares the ACME challenge webroot itself and redirects the exact root to the chosen panel path. [Illustrated guide](LAB-INSTALL.fa.md#https)

1. Prepare a real domain with correct DNS and authorized ACME email. Required public ports 80/443 must be free and ACME validation reachable through your existing network policy.
2. On the eligible fresh target, use:

```bash
curl -fsSL https://raw.githubusercontent.com/DashSaman/OV-PvNetwork/v1.0.66/install.sh | sudo bash -s -- --domain panel.example.com --email operator@example.com
```

3. Replace the example domain/email first. Until a certificate exists, the owned HTTP site serves ACME challenges and returns 503 for other paths.
4. Wait for certificate issuance, Nginx syntax check and local/public health/UI validation. Use only the final verified URL; failed issuance does not provide a working public HTTPS panel.
5. Check the managed renewal status with the CLI. The installer does not alter firewall rules to make ACME succeed.

For an existing Setup Mode installation, do not run Fresh Install again to add TLS. Inspect `pvnetwork tls --help`, the managed proxy and existing certificate configuration, and perform a separately reviewed TLS transition. Settings path/port changes alone do not issue a public certificate.

For an interrupted TLS install with a confirmed webroot permission failure, run `sudo install -d -m 0755 /var/lib/pvnetwork-panel/acme /var/lib/pvnetwork-panel/acme/.well-known /var/lib/pvnetwork-panel/acme/.well-known/acme-challenge` and append `--recover` to the same pinned HTTPS command with the original options. Keep the private runtime directory at mode `0700`. Verify issuance with `sudo certbot certificates` and renewal with `sudo certbot renew --dry-run`.

Open the bare HTTPS hostname. The exact root returns a relative 302 to the configured path. The default login is `/panel/login`. On a minimal Ubuntu 24.04 guest with curl and sudo but no Python, the tagged one-liner installed Python, completed certificate issuance and reached the dashboard in one invocation. [Validation](VALIDATION-v1.0.66.md).

## 4. Verify and add a first node

```bash
sudo pvnetwork version --json
sudo pvnetwork status --json
sudo pvnetwork doctor --json
sudo pvnetwork database check --json
sudo pvnetwork jobs --json
```

1. Confirm the installed version, active panel, local health and database checks. Check public HTTPS separately if configured.
2. Sign in, select your language/theme and follow [node installation](NODE-INSTALLATION.md).
3. Create a synthetic test user and follow [profile and VPN verification](UI-GUIDE.md#3-profiles-subscriptions-and-anyconnect).
4. Make a verified native backup and keep a private off-host copy before serving real users.

![Dashboard after sign-in — synthetic Demo](images/v1.0.54/en/desktop/dashboard.png)

## 5. Runtime locations and recovery

| Path | Purpose |
| --- | --- |
| `/opt/pvnetwork-panel` | Active application pointer |
| `/opt/pvnetwork-panel-releases` | Staged/current/previous immutable application releases |
| `/var/lib/pvnetwork-panel/runtime` | Private runtime environment/data for fresh installations |
| `/etc/pvnetwork-panel` | Private credentials, keys and durable operation journals |
| `/opt/pvnetwork-panel-tools` | Privately pinned tools |
| `/var/backups/pvnetwork-panel` | Private verified native backups |

A repeat of the exact completed installation verifies health without regenerating credentials. A different source hash claiming the same version is refused. If Fresh Install was interrupted, inspect its private journal and rerun the same pinned bootstrap with `--recover` only for the matching owned failed transaction. For update/settings recovery, use `sudo pvnetwork recover --yes --json` after inspecting `jobs`. These are different recovery contexts.

Preserve the failed journal and diagnostics. Do not erase a database or directory to force a fresh start. See [native installer details](INSTALLER-CANDIDATE.md), [CLI](CLI.md) and [update/rollback](UPDATES.md).
