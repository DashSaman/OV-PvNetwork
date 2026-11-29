# OpenVPN carrier comparison — 29 November 2026

The test used temporary, private ingress on the same gateway and copied the actual OpenVPN carrier settings. The test account was removed. The production gateway process IDs, configuration digest and four default selectors matched their pre-test values.

All five choices per node received three initialization attempts. Every path that initialized completed a 16-second hold. Ten leading choices received five further attempts and a 42-second heartbeat test. The table shows the median initialization time of the five follow-up attempts for each recommended path. This is a comparative short-window test, with no throughput figure or long-period uptime measurement.

| Node | Preferred path | Follow-up median | Backup |
| --- | --- | ---: | --- |
| Finland | T6 | 1,117 ms | Hysteria2 SL2 |
| USA | T6 3S | 1,098 ms | T6 |
| Germany | Hysteria2 SL2 | 1,036 ms | T6 |
| Turkey | T6 | 533 ms | Hysteria2 SL2 |

- All four preferred and backup paths passed every measured initialization and hold. USA T6 was faster in the follow-up, while T6 3S was steadier across both waves. Germany Hysteria2 SL2 had fewer startup spikes than T6. Turkey T6 led the repeat sample.
- Germany T6 3S and Turkey T6 3S failed all three initial connection attempts. The other 18 paths passed all initial attempts.
- The recommended paths are observations. The active selectors were left as they were.
