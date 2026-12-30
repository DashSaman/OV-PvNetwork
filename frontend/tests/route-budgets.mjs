// Isolated HTTP fixtures allow a real Chromium memory cache (Playwright routing disables it).
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { basename, join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { chromium } from 'playwright';
import { routes, demoToken, responseFor } from './accessibility-fixtures.mjs';

const root = join(import.meta.dirname, '..', 'dist');
const shell = await readFile(join(root, 'index.html'));
const http = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (req.method !== 'GET') return res.writeHead(405).end();
  if (url.pathname.startsWith('/api/')) {
    return res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' })
      .end(JSON.stringify(responseFor(url.href)));
  }
  if (/^\/panel\/assets\/[\w.-]+\.(js|css)$/.test(url.pathname)) {
    try {
      const file = await readFile(join(root, 'assets', basename(url.pathname)));
      const type = url.pathname.endsWith('.js') ? 'text/javascript' : 'text/css';
      return res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'max-age=3600, immutable',
        'Content-Encoding': 'gzip' }).end(gzipSync(file));
    } catch { return res.writeHead(404).end(); }
  }
  if (!['/login', ...routes].includes(url.pathname.slice('/panel'.length))) return res.writeHead(404).end();
  return res.writeHead(200, { 'Content-Type': 'text/html', 'Cache-Control': 'no-store' }).end(shell);
});
await new Promise(resolve => http.listen(0, '127.0.0.1', resolve));
const browser = await chromium.launch({ headless: true });
const faults = [];
try {
  for (const route of ['/login', ...routes]) {
    const page = await browser.newPage({ viewport: { width: 390, height: 850 } });
    page.on('pageerror', e => faults.push(e.message));
    await page.addInitScript(({ route, token }) => {
      localStorage.setItem('pvnetwork_language', 'en');
      if (route !== '/login') {
        localStorage.setItem('authToken', token);
        localStorage.setItem('userRole', 'main_admin');
      }
    }, { route, token: demoToken() });
    const target = 'http://127.0.0.1:' + http.address().port + '/panel' + route;
    const cdp = await page.context().newCDPSession(page);
    await cdp.send('Network.emulateNetworkConditions', {
      offline: false, latency: 60, downloadThroughput: 650000, uploadThroughput: 150000,
    });
    for (const cache of ['cold', 'warm']) {
      await page.goto(target, { waitUntil: 'domcontentloaded' });
      await page.locator(route === '/login' ? '#username' : 'main input:not([type=hidden]):visible, main button:visible, main select:visible')
        .first().waitFor({ timeout: 15000 });
      assert.equal(page.url(), target);
      const ready = await page.evaluate(() => Math.round(performance.now()));
      await page.waitForLoadState('networkidle');
      const report = await page.evaluate(() => {
        const js = performance.getEntriesByType('resource').filter(r => r.name.endsWith('.js'));
        return { requests: js.length, bytes: js.reduce((n, r) => n + r.encodedBodySize, 0),
          transferred: js.reduce((n, r) => n + r.transferSize, 0) };
      });
      console.log(JSON.stringify({ route, cache, ready, ...report }));
      const max = route === '/login' ? 185000 : route === '/' ? 350000 : 285000;
      assert.ok(report.requests >= 3 && report.requests <= 25 && report.bytes > 0 && report.bytes <= max, route);
      assert.ok(ready < 15000 && (cache === 'cold' || report.transferred <= 4096), route);
    }
    await page.close();
  }
  assert.deepEqual(faults, []);
} finally {
  await browser.close();
  http.close();
}
