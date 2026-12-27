import { messages } from '@hiking/shared';
import { render, screen } from '@testing-library/react-native';

import App from '../App';

test('ekranda ilova nomi chiqadi', async () => {
  await render(<App />);
  expect(screen.getByText(messages.ko.app.name)).toBeTruthy();
});
