import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { baseUrl, demoToken, responseFor } from './accessibility-fixtures.mjs';

const browser = await chromium.launch({ headless: true });
try {
  for (const [lang, width, theme] of [['fa', 390, 'dark'], ['en', 1366, 'light'], ['fa', 768, 'light']]) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, hasTouch: width < 900 });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    let count = 0, info = 0, tick = 0, mode = 'ok';
    await page.addInitScript(({ token, lang, theme }) => {
      localStorage.setItem('authToken', token);
      localStorage.setItem('userRole', 'main_admin');
      localStorage.setItem('pvnetwork_language', lang);
      localStorage.setItem('ov-dashboard-theme', theme);
      const schedule = window.setInterval.bind(window);
      window.setInterval = (fn, delay, ...args) => {
        if (delay === 1000) { window.liveTick = fn; return -1; }
        if (delay === 15000) { window.infoTick = fn; return -2; }
        return schedule(fn, delay, ...args);
      };
    }, { token: demoToken(), lang, theme });
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin !== new URL(baseUrl).origin) return route.abort();
      if (url.pathname === '/healthz') return route.fulfill({ json: { version: 'demo' } });
      if (!url.pathname.startsWith('/api/')) return route.continue();
      const json = responseFor(url.href);
      if (url.pathname.endsWith('/server/info')) info++;
      if (url.pathname.endsWith('/dashboard-live')) {
        count++;
        if (mode === 'fail') return route.fulfill({ status: 503, json: { detail: 'Unavailable' } });
        if (mode !== 'cached') tick++;
        json.data.sample_time = 1720000000 + tick;
        json.data.nodes[0].download_bps = tick * 125000;
        json.data.nodes[0].upload_bps = 250000;
        json.data.nodes[0].api_latency_ms = 9.5;
        json.data.nodes[1].rate_ready = false;
        if (mode === 'unavailable') json.data.nodes[0].available = false;
        if (mode === 'invalid') json.data.nodes[0].download_bps = null;
        json.data.nodes.push({ id: 55, available: true, rate_ready: true, download_bps: 1e9, upload_bps: 1e9 });
      }
      return route.fulfill({ json });
    });
    try {
      await page.goto(baseUrl + '/', { waitUntil: 'domcontentloaded' });
      const live = page.locator('.ov-live-badge[data-live=true]');
      const slider = page.getByRole('slider');
      const refresh = () => page.evaluate(() => window.liveTick());
      await slider.waitFor();
      await live.waitFor();
      await page.locator('.pv-resource strong').first().waitFor();
      assert.equal(await page.locator('.pv-node-latency bdi').innerText(), '9.5 ms');
      assert.equal(await page.locator('.ov-hero-value').innerText(), (tick + 2).toFixed(1) + ' Mbps');
      for (let i = 0; i < 4; i++) await refresh();
      await page.waitForFunction(() => Number(document.querySelector('.pv-scrubber').getAttribute('aria-valuemax')) >= 5);
      const size = await slider.getAttribute('aria-valuemax');
      const traces = page.locator('.ov-node-card').first().locator('.pv-sparkline path[stroke]');
      await traces.nth(1).waitFor({ state: 'attached' });
      const [down, up] = await traces.evaluateAll(paths => paths.map(path => ({
        points: path.getAttribute('d'), dash: path.getAttribute('stroke-dasharray'),
      })));
      assert.match(down.points, /^M.+L/);
      assert.match(up.points, /^M.+L/);
      assert.notEqual(down.points, up.points);
      assert.equal(down.dash, null);
      assert.ok(up.dash);
      mode = 'cached';
      await refresh();
      assert.equal(await slider.getAttribute('aria-valuemax'), size);
      await page.getByRole('button', { name: '30 s', exact: true }).click();
      assert.equal(await page.locator('.pv-time-range button[aria-pressed=true]').innerText(), '30 s');
      await slider.press('Home');
      assert.equal(await slider.getAttribute('aria-valuenow'), '1');
      await slider.press('ArrowRight');
      assert.equal(await slider.getAttribute('aria-valuenow'), '2');
      assert.match(await slider.getAttribute('aria-valuetext'), /Mbps/);
      await slider.press('Escape');
      assert.equal(await page.locator('.pv-chart-tip').count(), 0);
      if (width < 900) await slider.tap({ position: { x: (await slider.boundingBox()).width - 3, y: 30 } });
      else await slider.hover({ position: { x: (await slider.boundingBox()).width - 3, y: 30 } });
      await page.locator('.pv-chart-tip').waitFor();
      await page.locator('.pv-pause').click();
      assert.equal(await live.count(), 0);
      const before = [count, info];
      await page.evaluate(() => Promise.all([window.liveTick(), window.infoTick()]));
      assert.deepEqual([count, info], before, 'Paused monitors still request samples');
      mode = 'ok';
      await page.locator('.pv-pause').click();
      await live.waitFor();
      assert.ok(count > before[0]);
      mode = 'fail';
      const last = await page.locator('.ov-hero-value').innerText();
      await refresh();
      await page.locator('.ov-live-badge[data-live=false]').waitFor();
      assert.equal(await page.locator('.ov-hero-value').innerText(), last);
      for (mode of ['unavailable', 'invalid']) {
        await refresh();
        await page.waitForFunction(() => !document.querySelector('.ov-hero-value').innerText.includes('Mbps'));
        assert.equal(await live.count(), 0);
      }
      mode = 'ok';
      await refresh();
      await live.waitFor();
      const path = await page.locator('.pv-lines path[stroke]').first().getAttribute('d');
      assert.ok(path.split('M').length >= 3, 'Pause and missing readings must leave breaks');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      assert.deepEqual(errors, []);
      console.log(lang, width, theme, 'sampling, scope, units, controls and recovery passed');
    } finally { await page.close(); }
  }
} finally { await browser.close(); }
