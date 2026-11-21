import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const packageRoot = new URL('../', import.meta.url);
const pkg = JSON.parse(readFileSync(new URL('package.json', packageRoot), 'utf8'));
const lock = JSON.parse(readFileSync(new URL('package-lock.json', packageRoot), 'utf8'));

function versionParts(version) {
  return version.split(/[.+-]/).slice(0, 3).map(Number);
}

function isAtLeast(version, minimum) {
  const current = versionParts(version);
  const target = versionParts(minimum);
  for (let i = 0; i < 3; i += 1) {
    if (current[i] !== target[i]) return current[i] > target[i];
  }
  return true;
}

test('lucide-react is pinned to the release that adds jacket and paint-gun', () => {
  const declared = pkg.dependencies?.['lucide-react'] ?? '';
  const installed = lock.packages?.['node_modules/lucide-react']?.version ?? '';

  assert.match(declared, /^\^1\.(7[5-9]|[89]\d|[1-9]\d{2,})\.\d+$/, `unexpected declared range: ${declared}`);
  assert.ok(isAtLeast(installed, '1.75.0'), `locked version is ${installed || 'missing'}`);
});

test('the icons added in lucide-react 1.75.0 are exported', async () => {
  const { Jacket, PaintGun } = await import('lucide-react');

  assert.ok(Jacket, 'Jacket icon is missing');
  assert.ok(PaintGun, 'PaintGun icon is missing');
  assert.equal(Jacket.displayName, 'Jacket');
  assert.equal(PaintGun.displayName, 'PaintGun');
});
