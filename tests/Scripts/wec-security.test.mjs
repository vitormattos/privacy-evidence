import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluateSandbox } from '../../scripts/security/wec-verify-sandbox.mjs';

const good = {
  browserArguments: '/opt/chrome --headless --disable-gpu',
  sandboxPage: 'Sandbox Status\nNamespace Sandbox Yes\nSeccomp-BPF sandbox Yes',
  rendererStatus: 'Name:\tchrome\nSeccomp:\t2\nNoNewPrivs:\t1\n',
  distinctRendererUserNamespace: true,
};
test('sandbox attestation requires all positive independent signals', () => {
  assert.equal(evaluateSandbox(good).ok, true);
  for (const key of ['sandboxPage', 'rendererStatus', 'distinctRendererUserNamespace']) {
    const modified = {...good, [key]: key === 'distinctRendererUserNamespace' ? false : ''};
    assert.equal(evaluateSandbox(modified).ok, false, key);
  }
});
test('Chromium unsafe flags fail closed', () => {
  for (const flag of ['--no-sandbox', '--disable-setuid-sandbox', '--disable-seccomp-filter-sandbox', '--disable-namespace-sandbox', '--single-process', '--no-zygote']) {
    assert.equal(evaluateSandbox({...good, browserArguments: good.browserArguments + ' ' + flag}).ok, false, flag);
  }
});
test('synthetic fallback is not sufficient', () => {
  assert.equal(evaluateSandbox({...good, sandboxPage: 'Chromium launched successfully'}).ok, false);
});
