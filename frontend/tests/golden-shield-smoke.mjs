// PVN-1058 · isolated preview, synthetic telemetry, no real sign-in.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { baseUrl, demoToken, responseFor } from './accessibility-fixtures.mjs';

const origin = new URL(baseUrl).origin;
const browser = await chromium.launch({ headless: true });
const faults = [];
const renderer = /\/shieldRenderer[-.]/;
async function open({ width = 1366, reducedMotion = 'no-preference', forcedColors = 'none',
  lowPower = false, blocked = false, auth = false, lang = 'en' } = {}) {
  const page = await browser.newPage({ viewport: { width, height: 900 }, hasTouch: width < 800,
    reducedMotion, forcedColors, serviceWorkers: 'block' });
  page.setDefaultTimeout(10000);
  const state = { requests: 0, sample: 'ok' };
  page.on('pageerror', e => faults.push(e.message));
  await page.addInitScript(({ auth, token, lowPower, lang }) => {
    localStorage.setItem('pvnetwork_language', lang);
    if (!localStorage.getItem('ov-dashboard-theme')) localStorage.setItem('ov-dashboard-theme', 'dark');
    if (auth) {
      localStorage.setItem('authToken', token);
      localStorage.setItem('userRole', 'main_admin');
    }
    Object.defineProperty(navigator, 'hardwareConcurrency', { value: lowPower ? 2 : 8 });
    Object.defineProperty(navigator, 'deviceMemory', { value: 8 });
    const clear = CanvasRenderingContext2D.prototype.clearRect;
    window.shieldDraws = 0;
    CanvasRenderingContext2D.prototype.clearRect = function (...args) {
      if (this.canvas.closest('.pv-shield')) window.shieldDraws++;
      return clear.apply(this, args);
    };
  }, { auth, token: auth ? demoToken() : '', lowPower, lang });
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.origin !== origin) {
      faults.push('Unexpected third-party request');
      return route.abort();
    }
    if (renderer.test(url.pathname)) {
      state.requests++;
      if (blocked) return route.abort();
    }
    if (url.pathname === '/healthz') return route.fulfill({ json: { status: 'ok', version: 'test' } });
    if (url.pathname.startsWith('/api/')) {
      if (url.pathname.endsWith('/dashboard-live')) {
        if (state.sample === 'fail') return route.fulfill({ status: 503, json: { detail: 'Unavailable' } });
        if (state.sample === 'missing') return route.fulfill({ json: { success: true, data: { nodes: [] } } });
      }
      return route.fulfill({ json: responseFor(url.href) });
    }
    return route.continue();
  });
  await page.goto(baseUrl + '/', { waitUntil: 'domcontentloaded' });
  if (!auth) await page.locator('#username').waitFor();
  return { page, state };
}

try {
  for (const options of [{ width: 390, lang: 'fa' }, { reducedMotion: 'reduce' },
    { forcedColors: 'active' }, { lowPower: true }, { blocked: true }]) {
    const { page, state } = await open(options);
    await page.waitForLoadState('networkidle');
    assert.equal(state.requests, options.blocked ? 1 : 0);
    assert.ok(await page.locator('.pv-shield canvas').isHidden());
    assert.ok(await page.locator('button[type="submit"]').isVisible());
    assert.ok(await page.locator('#password').isEditable());
    if (!options.width && !options.forcedColors) assert.ok(await page.locator('.pv-shield-still').isVisible());
    await page.close();
  }
  {
    const { page, state } = await open();
    const canvas = page.locator('.pv-shield canvas');
    await canvas.waitFor({ state: 'visible' });
    assert.equal(state.requests, 1);
    const before = await canvas.evaluate(el => el.toDataURL());
    await page.locator('.pv-shield').hover({ position: { x: 64, y: 170 } });
    await page.waitForFunction(old => document.querySelector('.pv-shield canvas').toDataURL() !== old, before);
    await page.waitForTimeout(150);
    const draws = await page.evaluate(() => window.shieldDraws);
    assert.ok(draws >= 2, 'Expected two distinct draws');
    await page.waitForTimeout(300);
    assert.equal(await page.evaluate(() => window.shieldDraws), draws, 'Redrawing when idle');
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await canvas.waitFor({ state: 'hidden' });
    assert.ok(await page.locator('.pv-shield-still').isVisible());
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await canvas.waitFor({ state: 'visible' });
    await page.close();
  }
  for (const lang of ['fa', 'en']) {
    const { page, state } = await open({ auth: true, lang });
    const badge = page.locator('.ov-live-badge');
    const rate = page.locator('.ov-hero-value');
    const live = page.locator('.ov-live-badge[data-live="true"]');
    await live.waitFor();
    assert.equal(state.requests, 0, 'Renderer loaded in authenticated workspace');
    const first = await rate.innerText();
    assert.match(first, /Mbps/);
    state.sample = 'fail';
    await page.locator('.ov-live-badge[data-live="false"]').waitFor();
    assert.match(await badge.innerText(), lang === 'fa' ? /آخرین نمونه/ : /last sample/i);
    assert.equal(await rate.innerText(), first, 'Failed poll discarded last known measurement');
    state.sample = 'missing';
    await page.waitForFunction(() => !document.querySelector('.ov-hero-value').innerText.includes('Mbps'));
    assert.equal(await badge.getAttribute('data-live'), 'false');
    state.sample = 'ok';
    await live.waitFor();
    await page.locator('.ov-theme-toggle').click();
    await page.locator('html[data-ov-theme="light"]').waitFor();
    await page.reload();
    await live.waitFor();
    assert.equal(await page.locator('html').getAttribute('data-ov-theme'), 'light');
    assert.equal(await page.locator('html').getAttribute('dir'), lang === 'fa' ? 'rtl' : 'ltr');
    await page.close();
  }
  assert.deepEqual(faults, []);
  console.log('Golden shield: fallback, input, idle, motion changes and two live dashboards passed.');
} finally {
  await browser.close();
}
