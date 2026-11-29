# PVN-1048 validation

- The subscription logo failed at the existing image URL with HTTP 403 and a zero-width decoded image. The reverse proxy worker could not traverse the private release directories. An exact public-file mapping restored the image on the installed version. A fresh browser loaded the same 192×192 WebP at phone, tablet, and desktop widths, with all four existing profile links present. The panel and VPN process IDs were preserved.
- The release candidate uses a public, same-origin backend image endpoint and retains the original logo bytes. Its regression exercises rendered HTML and requests the WebP without a subscription or administrator session.
- The account regression suite uses a synthetic database and stubbed node requests. It exercises canonical node identities, usage baselining, the verified-destination gate, the active-session guard, and renewed download access at the same subscription URL.

The image mapping is deployed. Full application rollout and its production acceptance checks are pending.
