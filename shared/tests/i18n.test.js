import assert from 'node:assert/strict';
import { test } from 'node:test';

import en from '../i18n/en.json' with { type: 'json' };
import ko from '../i18n/ko.json' with { type: 'json' };

function entries(value, prefix = '') {
  return Object.entries(value).flatMap(([key, child]) =>
    typeof child === 'object' ? entries(child, `${prefix}${key}.`) : [[prefix + key, child]],
  );
}

test('ko va en tarjimalarida bir xil kalitlar bor va hech biri bo‘sh emas', () => {
  const koEntries = entries(ko);
  const enEntries = entries(en);
  assert.deepEqual(koEntries.map(([key]) => key).sort(), enEntries.map(([key]) => key).sort());
  for (const [key, text] of [...koEntries, ...enEntries]) {
    assert.ok(text.trim(), `${key} bo‘sh`);
  }
});
