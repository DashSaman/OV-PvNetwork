# PVN-1050 validation

The default Router export took its host from the existing certificate-only profile, which can point to a separate subscription ingress. RouterOS 7.23.2 also rejected the old `tcp-client` protocol spelling during import. The isolated tests reproduced both issues, then checked the configured destination, the RouterOS TCP spelling, the default fallback, rejection of multiline overrides, and preservation of the ordinary profile byte-for-byte.

Private endpoint values, customer identifiers and live profile material stay outside source control. [Immutable release artifacts](https://github.com/DashSaman/OV-PvNetwork/releases/tag/v1.0.65) and [production results](PRODUCTION-v1.0.65.md).
