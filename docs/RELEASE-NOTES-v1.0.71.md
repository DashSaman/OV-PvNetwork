# PVNetwork v1.0.71 · Live monitoring · PVN-1059

[فارسی](RELEASE-NOTES-v1.0.71.fa.md) · [Operator guide](UI-GUIDE.md#candidate-71) · [Measurements](PERFORMANCE-v1.0.71.md) · [Deployment checks](DEPLOYMENT-v1.0.71.md)

## Changes since v1.0.70

The dashboard puts online accounts, active nodes, transferred data and OpenVPN sessions above a traffic chart and a CPU, memory and disk panel. The dark theme now uses navy surfaces with coloured highlights. The light theme uses the same visual hierarchy. The shield and gold controls remain part of the panel.

- Use the 30, 60 or 90 second window, then pause or resume sampling. Touch a point, hover or use the arrow keys to inspect both rates. Home and End select the first and last sample. Escape dismisses the readout.
- Solid cyan represents download. Dashed violet represents upload. The large value adds the two directions for ready nodes. The count of reporting nodes can be lower than the number of online nodes.
- A missed update leaves the last readings visible with a status label. Missing intervals break the line. An idle link can still show a measured zero. Pausing stops traffic and resource polling, including hidden-tab refreshes.
- A node's API response time measures the panel's existing status call in milliseconds. It includes connection and application work. A separate client test is needed to evaluate VPN latency and packet loss.

![Dark dashboard with sample traffic and a resource panel](evidence/pvn-1059-home-fa.png)

## Compatibility and scope

The panel remains Python with React and JavaScript. No new runtime service, database migration or agent rollout is needed. The API adds a timing field for successful node calls. The browser keeps at most 100 samples over 90 seconds per series in memory. Previous single-session agents remain supported. The public installer stays pinned to its published build.

The charts are local SVG components. Removing Recharts removed 39 packages from the installed frontend tree. The dashboard layout draws on [Tabler cards](https://docs.tabler.io/ui/components/card) and [Tremor blocks](https://www.tremor.so/blocks). The time controls and visual conventions draw on [Netdata](https://learn.netdata.cloud/docs/dashboards-and-charts/time-controls) and [Grafana](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/time-series/). No hosted widget or third-party telemetry is used.

## Recheck

From the frontend directory, run `npm ci`, `npm run lint`, `npm run build`, `node tests/entry-budget.mjs` and `node --test tests/traffic-series.test.mjs tests/visible-polling.test.mjs`. Serve the build at the test URL configured by `PV_UI_BASE_URL` and run `node tests/traffic-monitor-smoke.mjs`. Browser tests use synthetic samples and local fixtures only. The new server timing test is part of `tests.test_panel_runtime`.
