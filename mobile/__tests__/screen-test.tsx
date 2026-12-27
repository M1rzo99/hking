import { messages } from '@hiking/shared';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import { AppState } from 'react-native';

import App from '../App';
import { findProblems, fixProblem } from '../src/track/checks';
import { lastSession, sessionStats } from '../src/track/db';
import { gpsLost, recorderState, startRecording } from '../src/track/recorder';

jest.mock('@maplibre/maplibre-react-native', () => ({
  Map: () => null,
  Camera: () => null,
  GeoJSONSource: () => null,
  Layer: () => null,
}));
jest.mock('../src/map/install', () => ({ installMap: async () => 'file:///map/' }));
jest.mock('../src/track/db', () => ({
  lastSession: jest.fn(() => null),
  sessionStats: jest.fn(),
  sessionLine: () => [],
}));
jest.mock('../src/track/recorder', () => ({
  recorderState: jest.fn(async () => 'idle'),
  lastSaveError: () => null,
  gpsLost: jest.fn(() => false),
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

test('GPS yo‘qolsa ogohlantiradi, qaytsa ogohlantirish o‘zi yo‘qoladi', async () => {
  AppState.currentState = 'active'; // jest-expo'da bu qiymat yo'q
  problems.mockResolvedValue([]);
  (recorderState as jest.Mock).mockResolvedValue('recording');
  (gpsLost as jest.Mock).mockReturnValue(true);
  await render(<App />);
  await screen.findByText(text.gpsLost);
  (gpsLost as jest.Mock).mockReturnValue(false);
  await waitFor(() => expect(screen.queryByText(text.gpsLost)).toBeNull(), { timeout: 4000 });
});

test('vaqt har soniyada bittaga oshadi, sakramaydi', async () => {
  AppState.currentState = 'active';
  problems.mockResolvedValue([]);
  (recorderState as jest.Mock).mockResolvedValue('recording');
  const started_at = Date.now();
  (lastSession as jest.Mock).mockReturnValue({ id: 1, started_at, ended_at: null });
  (sessionStats as jest.Mock).mockReturnValue({ count: 0, last_time: null, max_gap: null, max_delay: null });
  await render(<App />);
  const seen: string[] = [];
  const end = Date.now() + 4500;
  while (Date.now() < end) {
    await act(() => new Promise((done) => setTimeout(done, 50)));
    const shown = screen.getByText(/^0:00:0\d$/).props.children as string;
    if (seen.at(-1) !== shown) seen.push(shown);
  }
  const seconds = seen.map((value) => Number(value.slice(-1)));
  expect(seconds.length).toBeGreaterThanOrEqual(4);
  expect(seconds).toEqual(seconds.map((_, i) => seconds[0] + i));
}, 10000);
