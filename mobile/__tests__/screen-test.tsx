import { messages } from '@hiking/shared';
import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';

import App from '../App';
import { findProblems, fixProblem } from '../src/track/checks';
import { startRecording } from '../src/track/recorder';

jest.mock('@maplibre/maplibre-react-native', () => ({
  Map: () => null,
  Camera: () => null,
  GeoJSONSource: () => null,
  Layer: () => null,
}));
jest.mock('../src/map/install', () => ({ installMap: async () => 'file:///map/' }));
jest.mock('../src/track/db', () => ({
  lastSession: () => null,
  sessionStats: jest.fn(),
  sessionLine: () => [],
}));
jest.mock('../src/track/recorder', () => ({
  recorderState: async () => 'idle',
  lastSaveError: () => null,
  startRecording: jest.fn(async () => {}),
  resumeRecording: jest.fn(),
  stopRecording: jest.fn(),
}));
jest.mock('../src/track/checks', () => ({
  blocking: ['locationOff', 'permission', 'precise'],
  findProblems: jest.fn(),
  fixProblem: jest.fn(async () => {}),
}));

const locale = Intl.DateTimeFormat().resolvedOptions().locale.startsWith('ko') ? 'ko' : 'en';
const text = messages[locale].track;
const problems = findProblems as jest.Mock;

test('ruxsat bo‘lmasa yozuv boshlanmaydi, sozlama tugmasi chiqadi', async () => {
  problems.mockResolvedValue(['permission']);
  await render(<App />);
  await screen.findByText(text.problems.permission);
  await fireEvent.press(screen.getByText(text.start));
  expect(startRecording).not.toHaveBeenCalled();
  await fireEvent.press(screen.getByText(text.fix));
  await waitFor(() => expect(fixProblem).toHaveBeenCalledWith('permission'));
});

test('quvvat tejash ogohlantiradi, lekin yozuvni to‘smaydi', async () => {
  problems.mockResolvedValue(['powerSaver']);
  await render(<App />);
  await screen.findByText(text.problems.powerSaver);
  await waitFor(() => expect(screen.getByText('© OpenStreetMap')).toBeTruthy());
  await fireEvent.press(screen.getByText(text.start));
  await waitFor(() => expect(startRecording).toHaveBeenCalled());
});
