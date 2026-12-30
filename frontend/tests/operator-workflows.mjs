import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { chromium } from 'playwright';
import { baseUrl, demoToken, demoUser, responseFor } from './accessibility-fixtures.mjs';

const browser = await chromium.launch({ headless: true });
const faults = [];
const languages = ['fa', 'en', 'ar', 'es', 'id', 'ja', 'pt_BR', 'ru', 'tr', 'uk', 'vi', 'zh_CN', 'zh_TW'];
const ok = data => ({ success: true, data });
const metrics = { samples: 2048, errors: 4, p95_ms: 28, p99_ms: 52 };
const job = { kind: 'restore', state: 'running', stage: 'restoring_database', progress: 35, updated_at: 1700000000 };
const panel = async (language, width, theme) => {
  const labels = JSON.parse(readFileSync(new URL(`../src/lang/${language}.json`, import.meta.url), 'utf8'));
  const page = await browser.newPage({ viewport: { width, height: 900 }, hasTouch: width < 1000 });
  page.on('pageerror', e => faults.push(e.message));
  page.setDefaultTimeout(15000);
  console.log(language, width, theme);
  const mutations = [];
  let revoked = false;
  let restores = 0;
  await page.addInitScript(({ language, token, theme }) => {
    localStorage.setItem('authToken', token);
    localStorage.setItem('userRole', 'main_admin');
    localStorage.setItem('ov-dashboard-theme', theme);
    localStorage.setItem('pvnetwork_language', language);
  }, { language, token: demoToken(), theme });
  await page.route('**/api/**', async route => {
    const req = route.request();
    const url = new URL(req.url());
    const path = url.pathname;
    if (req.method() !== 'GET') mutations.push({ path, data: req.postData() ? req.postDataJSON() : null });
    let json = responseFor(url.href);
    if (path === '/api/operations/jobs') json = ok([job]);
    if (path === '/api/operations/diagnostics') json = ok({
      disk: { used_percent: 92, free_bytes: 4096000000, bytes_per_day: 950000, level: 'critical', days_left: 43.1 },
      history_rows_per_day: 240000, memory_bytes: 160000000, storage: 'database', node: metrics, api: metrics,
      database_bytes: { total: 128 * 1048576, audit: 95 * 1048576, history: 16 * 1048576 },
    });
    if (path === '/api/backups/') json = ok({ backups: [], backup_retention_days: 10, upload_free_bytes: 1048576 });
    if (path.startsWith('/api/backups/restore/')) { restores++; json = ok({ ...job, state: 'succeeded' }); }
    if (path === '/api/security/') json.data.tokens = [{ id: 1, name: 'Observer', prefix: 'demo', scopes: ['users:read'],
      revoked_at: revoked ? 1700000001 : null, expires_at: Math.floor(Date.now()/1000) + 3600, last_used_at: 1700000000 }];
    if (path === '/api/security/sessions') json = ok([{ device: 'Firefox', current: true, last_used: 1700000000, expires: 1900000000, ref: 'a' }]);
    if (path === '/api/security/tokens') json = ok({ id: 1, token: 'fixture' });
    if (path === '/api/security/tokens/1' && req.method() === 'DELETE') {
      revoked = true;
      json = ok(null);
    }
    if (path === '/api/users/') {
      const current = Number(url.searchParams.get('page'));
      const search = url.searchParams.get('search');
      assert.equal(url.searchParams.get('page_size'), '10');
      json = ok({ page: current, matches: search ? 1 : 11, stats: { total: 11, active: 3, inactive: 8 },
        items: [{ ...demoUser, name: search || 'account-' + current }] });
    }
    await route.fulfill({ json });
  });
  const navigate = async (path, selector) => {
    await page.goto(baseUrl + path);
    await page.locator(selector).first().waitFor();
    await page.waitForFunction(lang => document.documentElement.dataset.language === lang, language);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), language + path);
    assert.doesNotMatch(await page.innerText('body'), /\[object Object\]|undefined|NaN|health\.summary|jobs\.latest/);
  };
  try {
    await navigate('/operations', '#health-heading');
    assert.equal((await page.locator('#health-heading').innerText()).trim(), labels['health.summary']);
    const sizes = await page.getByTestId('database-usage').innerText();
    assert.ok(sizes.includes(labels['health.auditSize']) && sizes.includes(labels['health.historySize']));
    assert.match(sizes, /128 MiB.*95 MiB.*16 MiB/);
    await page.getByText('restoring_database', { exact: false }).first().waitFor();
    await page.getByRole('heading', { name: labels['jobs.latest'], exact: true }).waitFor();
    const filter = page.locator('select').filter({ has: page.locator('option[value="queued"]') });
    await filter.selectOption('failed');
    assert.equal(await page.getByText('restoring_database', { exact: false }).count(), 0);
    await navigate('/security', 'select:has(option[value="365"])');
    await page.getByRole('button', { name: labels['session.load'], exact: true }).waitFor();
    await page.getByRole('button', { name: labels['api.onlyRead'], exact: true }).waitFor();
    await page.getByText('Observer', { exact: false }).first().waitFor();
    const table = page.locator('[role="region"][aria-labelledby="api-token-heading"]');
    assert.equal(await table.evaluate(el => el.tabIndex), 0);
    if (width === 360 && ['en', 'fa'].includes(language)) {
      await table.focus();
      assert.ok(await table.evaluate(el => document.activeElement === el));
      const { scrollable, rtl } = await table.evaluate(el => ({
        scrollable: el.scrollWidth > el.clientWidth, rtl: getComputedStyle(el).direction === 'rtl',
      }));
      if (scrollable) {
        await page.keyboard.press(rtl ? 'ArrowLeft' : 'ArrowRight');
        await page.waitForFunction(() => Math.abs(document.querySelector('[aria-labelledby="api-token-heading"]').scrollLeft) > 0);
      }
    }
    if (!['en', 'fa'].includes(language)) {
      await navigate('/', '#upload-preflight');
      assert.ok((await page.locator('#upload-preflight').innerText()).includes(labels['backup.uploadSize']));
      return;
    }
    if (language === 'en') {
      await page.getByRole('button', { name: 'Show active sessions' }).press('Enter');
      await page.getByText('Firefox').waitFor();
      const section = page.locator('section').filter({ has: page.locator('option[value="365"]') });
      await section.locator('input:not([type=checkbox])').first().fill('observer');
      await section.locator('select').selectOption('7');
      await section.getByRole('button', { name: 'Select user read access only' }).click();
      await section.locator('button.btn').nth(1).press('Enter');
      await section.locator('textarea').waitFor();
      const expiry = mutations[0].data.expires_at;
      assert.ok(Math.abs(expiry - Date.now() / 1000 - 604800) < 30);
      assert.deepEqual(mutations[0].data.scopes, ['users:read']);
    }
    const revoke = table.getByRole('button', { name: /demo/ });
    const prompts = [];
    page.on('dialog', async dialog => {
      prompts.push(dialog.message());
      if (prompts.length === 1) await dialog.dismiss(); else await dialog.accept();
    });
    await revoke.press('Enter');
    assert.equal(prompts.length, 1);
    assert.match(prompts[0], /demo/);
    assert.doesNotMatch(prompts[0], /fixture|\{\{/);
    assert.ok(!mutations.some(m => m.path === '/api/security/tokens/1'));
    await revoke.click();
    await table.locator('button:disabled').waitFor();
    await page.getByText(language === 'fa' ? 'کلید API باطل شد.' : 'API key revoked.', { exact: true }).waitFor();
    assert.equal(prompts.length, 2);
    assert.ok(revoked);
    assert.equal(await page.locator('section:has(#api-token-heading) textarea').count(), 0);
    await navigate('/users', '.pagination-btn');
    const next = page.locator('.pagination-btn').last();
    if (width < 1000) await next.tap(); else await next.press('Enter');
    await page.getByText('account-2', { exact: true }).first().waitFor();
    await page.locator('.search-input').first().fill('filtered');
    await page.getByText('filtered', { exact: true }).first().waitFor();
    assert.equal(await page.locator('.pagination-btn').count(), 0);
    await page.evaluate(() => sessionStorage.setItem('pvnRestoreJob', 'a'.repeat(24)));
    await navigate('/', '#upload-preflight');
    await page.waitForFunction(() => !sessionStorage.getItem('pvnRestoreJob'));
    const upload = page.locator('.ov-backup-panel input[type=file]');
    await upload.setInputFiles({ name: 'fixture.tar.gz', mimeType: 'application/gzip', buffer: Buffer.alloc(1048577) });
    await page.locator('.ov-backup-panel input[type=text]').fill('RESTORE');
    assert.ok(await page.locator('.ov-backup-button.danger').isDisabled());
    assert.equal(restores, 1);
    assert.deepEqual(mutations.map(m => m.path), [
      ...(language === 'en' ? ['/api/security/tokens'] : []), '/api/security/tokens/1',
    ]);
  } catch (error) {
    console.error(faults, (await page.innerText('body')).slice(-260));
    throw error;
  } finally { await page.close(); }
};
try {
  for (const language of languages) await panel(language, 360, 'dark');
  for (const language of ['en', 'fa']) {
    await panel(language, 768, 'light');
    await panel(language, 1440, 'dark');
  }
  assert.deepEqual(faults, []);
  console.log('Operator workflows passed for 13 locales at 360px plus Persian and English tablet and desktop.');
} finally { await browser.close(); }
