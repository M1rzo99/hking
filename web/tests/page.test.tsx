import { messages } from '@hiking/shared';
import { renderToStaticMarkup } from 'react-dom/server';
import { expect, test } from 'vitest';

import Home from '../app/page';

test('bosh sahifada ilova nomi chiqadi', () => {
  expect(renderToStaticMarkup(<Home />)).toContain(messages.ko.app.name);
});
