import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

import { mapStyle } from '../src/map/style';

const assets = join(__dirname, '../assets/map');

test('xarita uslubida internet manzili yo‘q', () => {
  const style = JSON.stringify(mapStyle('file:///data/map/'));
  expect(style).not.toMatch(/https?:/);
  expect(style).toContain('pmtiles://file:///data/map/map.pmtiles');
});

test('ilovadagi xarita data paketidagi bilan bir xil', () => {
  const packaged = readFileSync(join(__dirname, '../../data/packages/soyosan/map.pmtiles'));
  expect(packaged.equals(readFileSync(join(assets, 'map.pmtiles')))).toBe(true);
});

test('uslubdagi har belgi va shrift telefonga joylangan', () => {
  const sprite = JSON.parse(readFileSync(join(assets, 'sprite-2x-json.bin'), 'utf8'));
  for (const layer of mapStyle('file:///map/').layers) {
    if (layer.type !== 'symbol') continue;
    expect(sprite).toHaveProperty(String(layer.layout?.['icon-image']));
    for (const font of (layer.layout?.['text-font'] as string[] | undefined) ?? []) {
      expect(existsSync(join(assets, 'glyphs', font, '0-255.pbf'))).toBe(true);
    }
  }
});
