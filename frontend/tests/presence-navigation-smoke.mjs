import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { baseUrl, demoToken, demoUser, responseFor } from './accessibility-fixtures.mjs';

const browser = await chromium.launch({ headless: true });
const faults = [];
const reports = [];
const routes = ['admins', 'operations', 'security', 'fleet', 'monitoring', 'bandwidth'];
try {
  for (const language of ['en', 'fa']) {
    for (const [width, height] of [[320, 708], [390, 844], [768, 980], [844, 390], [1366, 850]]) {
      const touch = width < 993;
      const page = await browser.newPage({ viewport: { width, height }, hasTouch: touch, isMobile: touch });
      page.setDefaultTimeout(7500);
      page.on('pageerror', e => faults.push(e.message));
      await page.addInitScript(({ language, token, theme }) => {
        localStorage.setItem('authToken', token);
        localStorage.setItem('userRole', 'main_admin');
        localStorage.setItem('pvnetwork_language', language);
        localStorage.setItem('ov-dashboard-theme', theme);
      }, { language, token: demoToken(), theme: [320, 768, 1366].includes(width) ? 'light' : 'dark' });
      const names = { 1: 'USA', 2: 'Germany', 37: 'A-long-node-name-without-spaces-1234567' };
      let mode = 'ok';
      let seq = 0;
      const requests = [];
      await page.route('**/*', route => {
        const request = route.request();
        const url = new URL(request.url());
        if (url.origin !== new URL(baseUrl).origin) return route.abort();
        if (!url.pathname.startsWith('/api/')) return route.continue();
        const body = responseFor(url.href);
        if (request.method() !== 'GET') requests.push([request.method(), url.pathname, request.postDataJSON()]);
        if (url.pathname === '/api/server/dashboard-live') {
          const sample = body.data.nodes[0];
          body.data.sample_time = 1720000000 + ++seq;
          body.data.nodes = [2, 1, 37].map(id => ({
            ...sample, id, name: names[id], enabled: true, api_latency_ms: id * 10 + 0.1,
            online_sessions: id === 37 ? null : id, swap_total: id === 2 ? 4096 : 0, swap_percent: 36.2,
          }));
          body.data.presence = { online_users: 2, checked_nodes: 3, enabled_nodes: 3,
            sample_time: 1720000000, managed_online_by_node: { 1: 1, 2: 2, 37: 0 } };
          if (mode === 'partial') {
            Object.assign(body.data.presence, { checked_nodes: 2, failed_node_ids: [2], partial_node_ids: [2] });
            body.data.nodes.reverse();
          }
        }
        if (url.pathname === '/api/users/') body.data = [demoUser, { ...demoUser, id: 2, name: 'demo-idle', uuid: 'idle' }];
        if (url.pathname === '/api/users/presence') body.data.counts_by_uuid = { [demoUser.uuid]: 1 };
        return route.fulfill({ json: body });
      });
      const press = locator => touch ? locator.tap() : locator.click();
      try {
        await page.goto(baseUrl + '/');
        await page.locator('.ov-node-card .ov-status-pill.online').nth(2).waitFor();
        await page.locator('.pv-resource').filter({ hasText: 'SWAP' }).getByText('12.5%').waitFor();
        await page.evaluate(() => document.fonts.ready);
        const metrics = await page.locator('.ov-node-card').evaluateAll(cards => cards.map(card => {
          const box = card.getBoundingClientRect();
          const name = card.querySelector('.ov-node-name strong').getBoundingClientRect();
          const badge = card.querySelector('.ov-status-pill').getBoundingClientRect();
          const latency = card.querySelector('.pv-node-latency').getBoundingClientRect();
          const rtl = document.documentElement.dir === 'rtl';
          return { id: Number(card.dataset.nodeId), label: card.querySelector('.ov-node-name strong').textContent,
            value: card.querySelector('.ov-node-facts strong').textContent, ms: card.querySelector('.pv-node-latency bdi').textContent,
            y: badge.top - box.top, end: rtl ? badge.left - box.left : box.right - badge.right,
            within: badge.left >= box.left && badge.right <= box.right && latency.right <= box.right + 1 &&
              latency.left >= box.left - 1 && (badge.right <= name.left + 1 || name.right <= badge.left + 1),
          };
        }));
        for (const card of metrics) {
          assert.equal(card.label, names[card.id]);
          assert.equal(card.value, String(card.id === 37 ? 0 : card.id));
          assert.equal(card.ms, (card.id * 10 + 0.1) + ' ms');
          assert.ok(card.within && Math.abs(card.y - metrics[0].y) <= 1 &&
            Math.abs(card.end - metrics[0].end) <= 1, JSON.stringify(metrics));
        }
        assert.equal(await page.locator('.ov-node-progress[data-swap=true]').count(), 1);
        assert.equal(await page.locator('.ov-metric-box strong').first().textContent(), '2');
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
        mode = 'partial';
        await page.locator('[data-node-id="2"] .ov-node-facts strong').first().filter({ hasText: '—' }).waitFor();
        assert.equal(await page.locator('[data-node-id="1"] .ov-node-facts strong').first().innerText(), '1');
        await press(page.locator('.pv-presence a'));
        await page.locator('.pv-presence button[aria-pressed=true]').waitFor();
        await page.getByText('demo-user', { exact: true }).first().waitFor();
        assert.equal(await page.getByText('demo-idle', { exact: true }).count(), 0);
        await press(page.locator('.pv-presence button'));
        await page.getByText('demo-idle', { exact: true }).first().waitFor();
        await press(page.locator('.actions-dropdown-trigger').first());
        await press(page.getByRole('menuitem', { name: /quick edit|ویرایش سریع/i }));
        await page.locator('.inline-user-quick-edit').waitFor();
        await press(page.locator('.quick-edit-cancel'));
        if (touch) {
          const trigger = page.locator('.mobile-more-trigger');
          await trigger.tap();
          await page.keyboard.press('Escape');
          assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
          assert.ok(await trigger.evaluate(el => document.activeElement === el));
          for (const path of routes) {
            await trigger.tap();
            const link = page.locator('#mobile-more-menu a[href$="/' + path + '"]');
            await link.tap();
            await page.waitForURL(baseUrl + '/' + path);
            assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
          }
        }
        assert.deepEqual(requests, []);
        reports.push([language, width]);
      } catch (error) {
        throw new Error(language + '/' + width + ' ' + error.message, { cause: error });
      } finally { await page.close(); }
    }
  }
  assert.deepEqual(faults, []);
  console.log('Checked node identity, badge position, swap, partial reports and user actions', reports.length,
    'layouts,', reports.filter(([, width]) => width < 993).length * routes.length, 'More destinations');
} finally { await browser.close(); }
