import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

jest.mock('expo-sqlite', () => require('../test-support/sqlite'));
jest.mock('expo-battery', () => ({ getBatteryLevelAsync: async () => 0.8 }));
jest.mock('expo-task-manager', () => ({ defineTask: jest.fn() }));
jest.mock('expo-location', () => ({
  Accuracy: { BestForNavigation: 6 },
  ActivityType: { Fitness: 3 },
  startLocationUpdatesAsync: jest.fn(async () => {}),
  stopLocationUpdatesAsync: jest.fn(async () => {}),
  hasStartedLocationUpdatesAsync: jest.fn(async () => true),
}));

const point = (timestamp: number, latitude = 37.94) => ({
  timestamp,
  coords: { latitude, longitude: 127.08, altitude: 440.5, accuracy: 6, speed: 1.2 },
});

/** Ilovani yangi jarayondagidek qayta yuklaydi: xotira bo'sh, fayl o'sha. */
function launch() {
  jest.resetModules();
  const recorder: typeof import('../src/track/recorder') = require('../src/track/recorder');
  const db: typeof import('../src/track/db') = require('../src/track/db');
  const Location = require('expo-location');
  const deliver = require('expo-task-manager').defineTask.mock.calls[0][1];
  return { recorder, db, Location, deliver };
}

let folder: string;
beforeEach(() => {
  folder = mkdtempSync(join(tmpdir(), 'track-'));
});
afterEach(() => rmSync(folder, { recursive: true }));

function openApp() {
  const app = launch();
  require('../test-support/sqlite').file.path = join(folder, 'track.db');
  return app;
}

test('ilova majburan yopilsa ham nuqtalar qoladi va yozuv o‘sha yurishda davom etadi', async () => {
  const before = openApp();
  await before.recorder.startRecording('ko');
  await before.deliver({ data: { locations: [point(1000), point(4000)] }, error: null });

  // Yopish yoki tugatish chaqirilmaydi: jarayon o'ldirilgan
  const after = openApp();
  const session = after.db.lastSession()!;
  expect(session.ended_at).toBeNull();
  expect(after.db.sessionStats(session.id).count).toBe(2);

  after.Location.hasStartedLocationUpdatesAsync.mockResolvedValue(false);
  expect(await after.recorder.recorderState()).toBe('interrupted');
  await after.recorder.resumeRecording('ko');
  await after.deliver({ data: { locations: [point(64000)] }, error: null });
  const stats = after.db.sessionStats(session.id);
  expect(stats.count).toBe(3);
  expect(stats.max_gap).toBe(60000);
});

test('har nuqtada vaqt, joy, balandlik, aniqlik va tezlik saqlanadi, takrori yozilmaydi', async () => {
  const { recorder, deliver } = openApp();
  await recorder.startRecording('ko');
  await deliver({ data: { locations: [point(1000), point(1000)] }, error: null });
  const rows = require('../test-support/sqlite')
    .openDatabaseSync()
    .getAllSync('SELECT time, latitude, longitude, altitude, accuracy, speed FROM points');
  expect(rows.map((row: object) => ({ ...row }))).toEqual([
    { time: 1000, latitude: 37.94, longitude: 127.08, altitude: 440.5, accuracy: 6, speed: 1.2 },
  ]);
});

test('tugatilgandan keyin navbatdan kechikib kelgan nuqta ham saqlanadi', async () => {
  const { recorder, db, deliver } = openApp();
  await recorder.startRecording('ko');
  await recorder.stopRecording();
  await deliver({ data: { locations: [point(1000)] }, error: null });
  expect(db.sessionStats(db.lastSession()!.id).count).toBe(1);
  expect(await recorder.recorderState()).toBe('idle');
});

test('GPS boshlanmasa xato yashirilmaydi va ochiq yurish qolmaydi', async () => {
  const { recorder, Location } = openApp();
  Location.startLocationUpdatesAsync.mockRejectedValueOnce(new Error('rad etildi'));
  await expect(recorder.startRecording('ko')).rejects.toThrow('rad etildi');
  expect(await recorder.recorderState()).toBe('idle');
});

test('Android xizmati bildirishnoma bilan va ilova yopilganda to‘xtamaydigan qilib so‘raladi', async () => {
  const { recorder, Location } = openApp();
  await recorder.startRecording('ko');
  const options = Location.startLocationUpdatesAsync.mock.calls[0][1];
  expect(options.foregroundService).toMatchObject({
    notificationTitle: '산행 기록 중',
    killServiceOnDestroy: false,
  });
  expect(options.pausesUpdatesAutomatically).toBe(false);
});

test('bazaga yozish xatosi ko‘rinadi, xabarda koordinata yo‘q', async () => {
  const { recorder, deliver } = openApp();
  await recorder.startRecording('ko');
  const broken = { timestamp: 1, coords: { ...point(1).coords, latitude: null } };
  await deliver({ data: { locations: [broken] }, error: null });
  expect(recorder.lastSaveError()).toMatch(/NOT NULL/);
  expect(recorder.lastSaveError()).not.toContain('127.08');
});

test('GPS yo‘qolsa belgilanadi, keyingi nuqta kelganda belgi o‘chadi', async () => {
  const { recorder, db, deliver } = openApp();
  await recorder.startRecording('ko');
  await deliver({ data: null, error: { message: 'kCLErrorDomain Code=0' } });
  expect(recorder.gpsLost()).toBe(true);
  await deliver({ data: { locations: [point(1000)] }, error: null });
  expect(recorder.gpsLost()).toBe(false);
  expect(db.sessionStats(db.lastSession()!.id).count).toBe(1);
});
