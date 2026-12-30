import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { baseUrl, demoUser, demoToken, responseFor } from './accessibility-fixtures.mjs';
import { renderedText } from './rendered-contrast.mjs';

const browser = await chromium.launch({ headless: true });
const faults = [];
const ok = data => ({ success: true, data });
const fixtureCode = '0123456789-abcdef0123';
async function checkAlertContrast(page) {
  const alert = page.getByRole('alert').first();
  await alert.scrollIntoViewIfNeeded();
  const message = (await alert.innerText()).trim().slice(0, 60);
  const selector = (await alert.getAttribute('id')) === 'login-error' ? '#login-error' : 'p.error-message';
  const samples = (await renderedText(page)).filter(item =>
    item.selector === selector && item.text.startsWith(message));
  assert.ok(message && samples.length, 'Expected a visible error message');
  for (const sample of samples) {
    assert.ok(!sample.manual && sample.ratio >= 4.5, 'Error message contrast ' + sample.ratio);
  }
}
const watch = page => {
  page.on('pageerror', error => faults.push(error.message));
  page.setDefaultTimeout(7500);
};

async function login(theme) {
  const page = await browser.newPage({ viewport: { width: 360, height: 780 }, hasTouch: true });
  await page.addInitScript(value => localStorage.setItem('ov-dashboard-theme', value), theme);
  watch(page);
  const credentials = [];
  let release;
  const wait = new Promise(resolve => { release = resolve; });
  await page.route('**/api/**', async route => {
    if (!route.request().url().endsWith('/login')) return route.fulfill({ json: ok({}) });
    credentials.push(new URLSearchParams(route.request().postData()).get('client_secret'));
    await wait;
    return credentials.length === 1
      ? route.fulfill({ status: 429, json: { detail: 'Too many login attempts' } })
      : route.fulfill({ status: 401, json: { detail: 'TOTP code required or invalid' } });
  });
  await page.goto(baseUrl + '/login');
  await page.fill('#username', 'demo');
  await page.fill('#password', 'fixture');
  await page.fill('#otp', fixtureCode);
  assert.equal(await page.inputValue('#otp'), fixtureCode);
  assert.equal(await page.getAttribute('#password', 'autocomplete'), 'current-password');
  const sent = page.waitForRequest('**/api/login');
  await page.tap('button[type="submit"]');
  await sent;
  assert.ok(await page.locator('button[type="submit"]').isDisabled());
  release();
  await page.getByRole('alert').filter({ hasText: /minute/i }).waitFor();
  await page.fill('#otp', '۰۱۲۳۴۵');
  await page.press('#otp', 'Enter');
  await page.getByRole('alert').filter({ hasText: /recovery/i }).waitFor();
  await checkAlertContrast(page);
  assert.deepEqual(credentials, [fixtureCode, '012345']);
  assert.ok(!(await page.evaluate(() => performance.getEntriesByType('resource').some(
    item => /\/(UserManagement|DashboardHome|NodeManagement|ar|zh_CN)-[^/]+\.js/.test(item.name)
  ))));
  await page.close();
}

async function panel() {
  const page = await browser.newPage();
  watch(page);
  await page.addInitScript(token => {
    localStorage.setItem('authToken', token);
    localStorage.setItem('userRole', 'main_admin');
    localStorage.setItem('pvnetwork_language', 'fa');
    // Run each polling interval on demand, independent of the speed of the runner.
    const native = window.setInterval;
    const timers = new Map();
    window.setInterval = (fn, delay, ...args) => {
      if (![1000, 30000].includes(delay)) return native(fn, delay, ...args);
      timers.set(delay, fn);
      return -delay;
    };
    window.tick = delay => timers.get(delay)?.();
    window.visible = value => {
      Object.defineProperty(document, 'hidden', { value: !value, configurable: true });
      document.dispatchEvent(new Event('visibilitychange'));
    };
  }, demoToken());
  let presence = 0, lists = 0, fullSettings = 0;
  let release;
  const wait = new Promise(resolve => { release = resolve; });
  const writes = [];
  const users = Array.from({ length: 11 }, (_, i) => ({
    ...demoUser, id: i + 1, name: 'fixture-' + (i + 1), uuid: 'fixture-' + (i + 1),
  }));
  await page.route('**/api/**', async route => {
    const req = route.request();
    const url = new URL(req.url());
    if (url.pathname === '/api/users/presence') {
      presence++;
      if (presence === 1) await wait;
      return route.fulfill({ json: ok({ counts_by_uuid: {}, rates_bps_by_uuid: {}, online_users: 0 }) });
    }
    if (url.pathname === '/api/users/') {
      lists++;
      if (lists === 2) return route.fulfill({ status: 503, json: { detail: [{ msg: 'Unavailable', input: 'private-test-field' }] } });
      return route.fulfill({ json: ok(lists === 1 ? users : users.slice(1)) });
    }
    if (url.pathname === '/api/backups/') {
      assert.equal(url.searchParams.get('summary'), 'true');
      return route.fulfill({ json: ok({ backup_retention_days: 0, backups: [
        { id: '20300101-120000', verified: false, verification: 'recorded', size_bytes: 4096 },
        { id: '20300101-130000', verified: false, verification: 'invalid', size_bytes: 4096 },
      ] }) });
    }
    if (url.pathname === '/api/security/') fullSettings++;
    if (req.method() === 'PUT') writes.push([url.pathname, req.postDataJSON()]);
    return route.fulfill({ json: responseFor(req.url()) });
  });
  const first = page.waitForRequest('**/api/users/presence');
  await page.goto(baseUrl + '/users');
  await first;
  const next = page.locator('.pagination-btn').last();
  await next.waitFor();
  assert.ok(await next.getAttribute('aria-label'));
  await next.click();
  await page.getByText('fixture-1', { exact: true }).first().waitFor();
  await page.evaluate(() => { window.tick(1000); window.tick(1000); window.tick(30000); });
  await page.getByRole('alert').first().waitFor();
  await checkAlertContrast(page);
  assert.equal(presence, 1);
  assert.ok(await page.getByText('fixture-1', { exact: true }).first().isVisible());
  assert.doesNotMatch(await page.innerText('body'), /private-test-field|\[object Object\]/);
  const completed = page.waitForResponse('**/api/users/presence');
  release();
  await completed;
  await page.evaluate(() => { window.visible(false); window.tick(1000); window.tick(30000); });
  await page.waitForLoadState('networkidle');
  assert.deepEqual([presence, lists], [1, 2]);
  await page.evaluate(() => window.visible(true));
  await page.getByText('fixture-11', { exact: true }).first().waitFor();
  assert.equal(await page.locator('.pagination-btn').count(), 0);
  assert.deepEqual([presence, lists], [2, 3]);
  const picker = page.locator('.language-picker select');
  const languages = await picker.locator('option').evaluateAll(options => options.map(o => o.value));
  assert.equal(languages.length, 13);
  for (const language of [...languages, 'en']) {
    await picker.selectOption(language);
    await page.waitForFunction(lang => document.documentElement.dataset.language === lang, language);
    assert.equal(await page.getAttribute('html', 'dir'), ['fa', 'ar'].includes(language) ? 'rtl' : 'ltr');
    assert.ok((await page.locator('main h1').first().textContent()).trim());
  }
  await page.goto(baseUrl + '/');
  const input = page.locator('#retention-input');
  await page.waitForFunction(() => document.getElementById('retention-input')?.value === '0');
  assert.equal(fullSettings, 0);
  const actions = page.locator('.ov-backup-file-actions button');
  assert.ok(await actions.first().isEnabled());
  assert.ok(await actions.last().isDisabled());
  await input.fill('');
  await input.press('Tab');
  await input.fill('14');
  await input.press('Tab');
  assert.equal(writes.length, 0);
  const saved = page.waitForResponse('**/api/security/backup-retention');
  await input.press('Enter');
  await saved;
  assert.deepEqual(writes, [['/api/security/backup-retention', { backup_retention_days: 14 }]]);
  await page.close();
}

async function firstList() {
  const page = await browser.newPage({ viewport: { width: 390, height: 800 } });
  watch(page);
  await page.addInitScript(token => {
    localStorage.setItem('ov-dashboard-theme', 'light');
    localStorage.setItem('authToken', token);
    localStorage.setItem('userRole', 'main_admin');
    localStorage.setItem('pvnetwork_language', 'en');
  }, demoToken());
  let release, attempts = 0;
  const waiting = new Promise(resolve => { release = resolve; });
  await page.route('**/api/**', async route => {
    const url = route.request().url();
    if (new URL(url).pathname !== '/api/users/') return route.fulfill({ json: responseFor(url) });
    if (++attempts === 1) {
      await waiting;
      return route.fulfill({ status: 503, json: { detail: 'Temporarily unavailable' } });
    }
    return route.fulfill({ json: ok([]) });
  });
  const request = page.waitForRequest(request => new URL(request.url()).pathname === '/api/users/');
  await page.goto(baseUrl + '/users');
  await request;
  const view = page.locator('#users-view');
  const empty = view.getByText('No users found.', { exact: true });
  assert.equal(await view.locator('.stats-grid, .pv-users-table').count(), 0);
  assert.ok(await view.getByRole('status').isVisible());
  release();
  await view.getByRole('alert').waitFor();
  await checkAlertContrast(page);
  assert.equal(await empty.count(), 0);
  assert.equal(await view.locator('.stats-grid').count(), 0);
  await view.getByRole('button', { name: /retry/i }).click();
  await empty.waitFor();
  assert.equal(attempts, 2);
  assert.equal(await view.getByRole('alert').count(), 0);
  assert.ok(await view.locator('.stats-grid').isVisible());
  await page.close();
}

async function unavailableRoute() {
  const page = await browser.newPage();
  await page.addInitScript(token => {
    localStorage.setItem('authToken', token);
    localStorage.setItem('userRole', 'main_admin');
    localStorage.setItem('pvnetwork_language', 'en');
  }, demoToken());
  await page.route('**/api/**', route => route.fulfill({ json: responseFor(route.request().url()) }));
  await page.route('**/UserManagement-*.js', route => route.abort());
  await page.goto(baseUrl + '/users');
  const retry = page.getByRole('alert').getByRole('button', { name: /refresh panel/i });
  await retry.waitFor({ timeout: 7500 });
  assert.ok(await page.locator('.language-picker').isVisible());
  await page.unroute('**/UserManagement-*.js');
  await retry.click();
  await page.getByText(demoUser.name, { exact: true }).first().waitFor({ timeout: 7500 });
  await page.close();
}

try {
  await login('dark');
  await login('light');
  await firstList();
  await panel();
  await unavailableRoute();
  assert.deepEqual(faults, []);
  console.log('Panel login, refresh, paging, languages and retention passed.');
} finally {
  await browser.close();
}
