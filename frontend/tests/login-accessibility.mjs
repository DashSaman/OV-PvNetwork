import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { chromium, firefox, webkit } from 'playwright';

const root = path.resolve(import.meta.dirname, '../dist');
const index = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const prefix = index.match(/src="(\/[^/]+)\/assets\//)?.[1];
assert.ok(prefix, 'Build the panel with a URL path before running this check');
const origin = 'https://panel.example.invalid';

async function exercise(browser, language, theme, width) {
  const messages = JSON.parse(fs.readFileSync(path.resolve(import.meta.dirname, '../src/lang', language + '.json')));
  const page = await browser.newPage({ viewport: { width, height: 800 }, reducedMotion: 'reduce', colorScheme: theme });
  page.setDefaultTimeout(7500);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.addInitScript(({ language, theme }) => {
    localStorage.setItem('pvnetwork_language', language);
    localStorage.setItem('ov-dashboard-theme', theme);
  }, { language, theme });
  const codes = [];
  await page.route('**/*', route => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.origin !== origin) return route.abort();
    const p = url.pathname;
    if (p === prefix + '/login') return route.fulfill({ contentType: 'text/html', body: index });
    if (p === '/api/login' && request.method() === 'POST') {
      codes.push(new URLSearchParams(request.postData()).get('client_secret'));
      return route.fulfill({ status: [401, 429, 503][codes.length - 1] ?? 500,
        json: { detail: 'TOTP code required or invalid' } });
    }
    if (p.startsWith(prefix + '/assets/') || p.includes('/sub-clients/')) {
      const file = path.join(root, p.includes('/sub-clients/') ? 'sub-clients' : 'assets', path.basename(p));
      if (fs.existsSync(file)) return route.fulfill({ path: file });
    }
    return route.fulfill({ status: 404, json: { detail: 'Unknown fixture' } });
  });
  try {
    await page.goto(origin + prefix + '/login');
    await page.waitForFunction(lang => document.documentElement.dataset.language === lang, language);
    assert.equal(await page.locator('html').getAttribute('dir'), language === 'fa' ? 'rtl' : 'ltr');
    const otp = page.getByLabel(messages.otpOrRecovery, { exact: true });
    assert.equal(await otp.getAttribute('type'), 'password');
    assert.equal(await otp.getAttribute('autocomplete'), 'one-time-code');
    await page.getByLabel(messages.username, { exact: true }).fill('fixture');
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'password');
    await page.keyboard.type('fixture');
    await page.keyboard.press('Enter');
    const alert = page.getByRole('alert');
    await alert.filter({ hasText: messages.loginSecondFactor }).waitFor();
    await page.waitForFunction(() => document.activeElement.id === 'otp');
    assert.equal(await otp.getAttribute('aria-invalid'), 'true');
    const described = await otp.getAttribute('aria-describedby');
    assert.ok(described && described === await alert.getAttribute('id'));
    await otp.fill('۰١۲۳٤۵');
    await alert.waitFor({ state: 'detached' });
    assert.equal(await otp.getAttribute('aria-invalid'), null);
    assert.equal(await otp.getAttribute('aria-describedby'), null);
    await otp.press('Enter');
    await alert.filter({ hasText: messages.loginLimited }).waitFor();
    await otp.fill('demo-code');
    await otp.press('Enter');
    await alert.filter({ hasText: messages.loginUnavailable }).waitFor();
    assert.deepEqual(codes.slice(1), ['012345', 'demo-code']);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
    assert.deepEqual(errors, []);
  } finally {
    await page.close();
  }
}

for (const engine of [chromium, firefox, webkit]) {
  const browser = await engine.launch({ headless: true });
  try {
    for (const [language, theme, width] of [
      ['fa', 'dark', 360], ['en', 'light', 768], ['fa', 'light', 1366], ['en', 'dark', 390],
    ]) {
      await exercise(browser, language, theme, width);
      console.log(engine.name(), language, theme, width, 'keyboard, one-time code and alerts passed');
    }
  } finally {
    await browser.close();
  }
}
