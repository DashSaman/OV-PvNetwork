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
const next = async () => JSON.parse((await lines.next()).value);
const send = value => verifier.stdin.write(JSON.stringify(value) + '\n');
try {
  const page = await browser.newPage();
  const origin = 'https://observer.example.invalid';
  await page.route('**/*', route => route.request().url() === origin + '/'
    ? route.fulfill({ contentType: 'text/html', body: '<title>Isolated test</title>' }) : route.abort());
  await page.goto(origin);
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('WebAuthn.enable');
  const { authenticatorId } = await cdp.send('WebAuthn.addVirtualAuthenticator', {
    options: { protocol: 'ctap2', transport: 'internal', hasResidentKey: true,
      hasUserVerification: true, isUserVerified: true, automaticPresenceSimulation: true },
  });
  const result = await page.evaluate(async options => (await navigator.credentials.create({
    publicKey: PublicKeyCredential.parseCreationOptionsFromJSON(options),
  })).toJSON(), await next());
  send(result);
  for (let i = 0; i < 2; i++) {
    const assertion = await page.evaluate(async options => (await navigator.credentials.get({
      publicKey: PublicKeyCredential.parseRequestOptionsFromJSON(options),
    })).toJSON(), await next());
    send(assertion);
    assert.deepEqual(await next(), { scopes: ['users:read'], verified: true });
  }
  assert.deepEqual(await next(), { enrolled: false });
  await cdp.send('WebAuthn.removeVirtualAuthenticator', { authenticatorId });
  assert.equal((await done)[0], 0);
  console.log('Isolated passkey registration, two verified sign-ins and removal passed.');
} finally {
  verifier.kill();
  await browser.close();
}
