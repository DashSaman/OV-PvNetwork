# PVNetwork v1.0.70 interface candidate · PVN-1058

[فارسی](RELEASE-NOTES-v1.0.70.fa.md) · [Illustrated guide](UI-GUIDE.md#candidate-70) · [Live verification](DEPLOYMENT-v1.0.70.md)

## Changes since v1.0.69

The PVNetwork shield sets the gold accent in both themes. Graphite and warm white surfaces keep the tables, status messages and dialogs readable. The sign-in screen uses a small perspective model with a beveled rim, three stars and an orbit. It responds to a pointer or a scroll and does no animation work while idle. The form remains available if the optional module fails.

Mobile layouts prioritize the form. Reduced motion, forced colors, data saving and low-power devices skip the renderer. The bundled Manrope and Vazirmatn fonts need no external font host. [Font license](../frontend/public/assets/font-licenses.txt)

The dashboard distinguishes live rates, the last successful sample and unavailable data. Operations totals have translated labels. The profile picker distinguishes an empty node list from a loading failure and blocks submissions in both cases. Node refreshes with identical assignments keep the current quick edit.

## Verification

Run the following inside `frontend` with the repository's Node toolchain and Chromium installed. Use a disposable checkout without a runtime environment file. Set `URLPATH` and `VITE_URLPATH` to `panel`, then run `npm ci`, `npm run build` and `node tests/entry-budget.mjs`. Serve that build with `npm run preview -- --host 127.0.0.1 --port 4173 --strictPort`. In a second terminal in the same folder run

```sh
node tests/golden-shield-smoke.mjs
node tests/profile-download-selection.mjs
node tests/responsive-smoke.mjs
node tests/accessibility-smoke.mjs
node tests/manual-accessibility-smoke.mjs
node tests/assistive-display-smoke.mjs
node tests/control-contrast.mjs
```

The local build measured 156,580 gzip bytes across three initial scripts, up 1,478 bytes from v1.0.69. This measurement excludes styles, fonts and lazy chunks. The sign-in renderer is a separate 3,763-byte minified module. The screenshots use simulated data.

The main panel runs this version. Public release review remains open and the installer pin is unchanged. The UI requires no database migration or VPN restart.
