import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mergePresence, startVisiblePolling } from '../src/utils/visiblePolling.mjs';

test('unchanged presence preserves list identity and updates copy only affected rows', () => {
  const users = Object.freeze(Array.from({ length: 10000 }, (_, n) =>
    Object.freeze({ uuid: String(n), online_count: 0, is_online: false })));
  assert.equal(mergePresence(users, {}), users);
  const updated = mergePresence(users, { '2': 3 });
  assert.equal(updated[0], users[0]);
  assert.equal(updated[2].online_count, 3);
  assert.equal(updated[2].is_online, true);
  assert.equal(mergePresence(updated, { '2': 3 }), updated);
  assert.equal(mergePresence(updated, {})[2].is_online, false);
});

test('hidden and pending polls do not overlap and cleanup aborts reads and timers', async t => {
  const doc = new EventTarget();
  let tick;
  let cleared = false;
  globalThis.document = doc;
  globalThis.window = {
    setInterval(fn) { tick = fn; return 42; },
    clearInterval(id) { assert.equal(id, 42); cleared = true; },
  };
  t.after(() => { delete globalThis.window; delete globalThis.document; });
  doc.hidden = true;
  const calls = [];
  let release;
  const stop = startVisiblePolling(signal => {
    calls.push(signal);
    return new Promise(resolve => { release = resolve; });
  }, 1000);
  await tick();
  assert.equal(calls.length, 0);
  doc.hidden = false;
  doc.dispatchEvent(new Event('visibilitychange'));
  await tick();
  assert.equal(calls.length, 1);
  release();
  await Promise.resolve();
  const last = tick();
  stop();
  assert.equal(calls.length, 2);
  assert.ok(cleared && calls[1].aborted);
  release();
  await last;
  doc.dispatchEvent(new Event('visibilitychange'));
  await tick();
  assert.equal(calls.length, 2);
});
