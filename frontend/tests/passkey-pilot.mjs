import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { once } from 'node:events';
import { chromium } from 'playwright';
import path from 'node:path';

const browser = await chromium.launch({ headless: true });
const verifier = spawn(process.env.PV_PILOT_PYTHON || 'python3',
  [path.resolve(import.meta.dirname, '../../tests/passkey_pilot.py')], { stdio: ['pipe', 'pipe', 'inherit'] });
const done = once(verifier, 'exit');
const lines = createInterface({ input: verifier.stdout })[Symbol.asyncIterator]();
const next = async () => {
  const line = await lines.next();
  assert.ok(!line.done, 'The pilot verifier exited before completing the checks');
  return JSON.parse(line.value);
};
const send = value => verifier.stdin.write(JSON.stringify(value) + '\n');
try {
  const page = await browser.newPage();
  const origin = 'https://observer.example.invalid';
  await page.route('**/*', route => route.request().url() === origin + '/'
    ? route.fulfill({ contentType: 'text/html', body: '<title>Isolated test</title>' }) : route.abort());
  await page.goto(origin);
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('WebAuthn.enable');
  const addAuthenticator = () => cdp.send('WebAuthn.addVirtualAuthenticator', {
    options: { protocol: 'ctap2', transport: 'internal', hasResidentKey: true,
      hasUserVerification: true, isUserVerified: true, automaticPresenceSimulation: true },
  });
  const enroll = async ({ cancelFirst = false } = {}) => {
    const { authenticatorId } = await addAuthenticator();
    let options = await next();
    if (cancelFirst) {
      const state = await page.evaluate(async options => {
        const controller = new AbortController();
        const request = navigator.credentials.create({
          publicKey: PublicKeyCredential.parseCreationOptionsFromJSON(options),
          signal: controller.signal,
        });
        controller.abort();
        return request.then(() => 'unexpected credential', error => error.name);
      }, options);
      assert.equal(state, 'AbortError');
      assert.deepEqual((await cdp.send('WebAuthn.getCredentials', { authenticatorId })).credentials, []);
      send({ cancelled: true });
      assert.deepEqual(await next(), { enrolled: false, issued: false, oldSession: 401 });
      const previous = options.challenge;
      options = await next();
      assert.notEqual(options.challenge, previous);
    }
    const result = await page.evaluate(async options => (await navigator.credentials.create({
      publicKey: PublicKeyCredential.parseCreationOptionsFromJSON(options),
    })).toJSON(), options);
    send(result);
    return authenticatorId;
  };
  const signIn = async ({ cancelFirst = false } = {}) => {
    const challenge = await next();
    if (cancelFirst) {
      const state = await page.evaluate(async options => {
        const controller = new AbortController();
        const request = navigator.credentials.get({
          publicKey: PublicKeyCredential.parseRequestOptionsFromJSON(options),
          signal: controller.signal,
        });
        controller.abort();
        return request.then(() => 'unexpected credential', error => error.name);
      }, challenge);
      assert.equal(state, 'AbortError');
      send({ cancelled: true });
      assert.deepEqual(await next(), { issued: false });
    }
    const assertion = await page.evaluate(async options => (await navigator.credentials.get({
      publicKey: PublicKeyCredential.parseRequestOptionsFromJSON(options),
    })).toJSON(), cancelFirst ? await next() : challenge);
    send(assertion);
    assert.deepEqual(await next(), { verified: true, read: 200, write: 403, settings: 403 });
  };
  const authenticatorId = await enroll();
  await signIn({ cancelFirst: true });
  await signIn();
  await cdp.send('WebAuthn.removeVirtualAuthenticator', { authenticatorId });
  assert.deepEqual(await next(), { recovered: true, reused: false, oldSession: 401 });
  const replacement = await enroll({ cancelFirst: true });
  await signIn();
  assert.deepEqual(await next(), { enrolled: false, revokedSession: 401 });
  await cdp.send('WebAuthn.removeVirtualAuthenticator', { authenticatorId: replacement });
  assert.equal((await done)[0], 0);
  console.log('Passkey pilot passed with cancelled sign-in and replacement, 3 sign-ins, read-only scope, single-use recovery and revocation.');
} finally {
  verifier.kill();
  await browser.close();
}
