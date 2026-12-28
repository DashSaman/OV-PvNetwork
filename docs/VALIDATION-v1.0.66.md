# PVN-1054 validation

Regression coverage for piped Bash, the ACME directory under a private umask and exact-root redirects in private and public modes. Public one-line commissioning evidence will be recorded after the immutable candidate is available.

The original candidate failed the high-severity production npm check. The lockfile uses compatible dependency updates without a forced major upgrade. The three focused regression tests failed against the previous installer and passed after the repair. All 22 focused Linux checks passed including embedded Nginx fixtures.

## Public first-run installation

[Published release](https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.66) at `b0f22cdd7c500d8c74fcd45154150f9e1043a302`, archive SHA256 `755e9f2da33a964b6ef9dc28a136e322a06eb3762c6dae392d88acc1c392b7d0`. The push and pull request source checks passed. The published package passed six native installer jobs on Ubuntu 22.04, Ubuntu 24.04 and Debian 12 across AMD64 and ARM64.

On a clean Ubuntu 24.04 x86_64 systemd guest we verified an absent python3 binary, free web ports and no previous panel, site, certificate, runtime or journal. We ran the pinned curl-to-sudo-bash line from the release documentation with just the domain and contact placeholders substituted. The installer brought in Python 3.12.3, verified its archive and completed once with no recovery. No manual ACME directory or Nginx edits were used. All 7 logged HTTP-01 requests returned 200, zero returned 403. The certificate validated with the system trust store. The public webroot mode was 0755, private runtime 0700 and initial credentials 0600.

The public HTTPS root returned a relative 302 to `/panel/`. The login page and the panel path returned 200. Headless Chromium followed the redirect, submitted the administrator form and loaded the dashboard in Persian at 1360 and 390 pixels and English at 768 pixels. The public health version, database integrity, doctor, Nginx syntax and automatic renewal timer passed. The private setup listener with a non-default path was also checked in an isolated Nginx process. The VPN connection walkthrough in the guide belongs to the previous lab. This release covers clean installations. Existing custom sites are managed separately.
