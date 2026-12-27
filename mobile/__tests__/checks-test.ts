import { isBatteryOptimizationEnabledAsync, isLowPowerModeEnabledAsync } from 'expo-battery';
import * as Location from 'expo-location';
import { Linking } from 'react-native';

import { findProblems, fixProblem } from '../src/track/checks';

jest.mock('expo-battery', () => ({
  isBatteryOptimizationEnabledAsync: jest.fn(async () => false),
  isLowPowerModeEnabledAsync: jest.fn(async () => false),
}));
jest.mock('expo-intent-launcher', () => ({ ActivityAction: {}, startActivityAsync: jest.fn() }));
jest.mock('expo-location', () => ({
  hasServicesEnabledAsync: jest.fn(async () => true),
  getForegroundPermissionsAsync: jest.fn(async () => ({ granted: true, canAskAgain: true })),
  requestForegroundPermissionsAsync: jest.fn(),
}));

test('hammasi joyida bo‘lsa muammo yo‘q', async () => {
  expect(await findProblems()).toEqual([]);
});

test('har bir muammo topiladi', async () => {
  (Location.hasServicesEnabledAsync as jest.Mock).mockResolvedValueOnce(false);
  (Location.getForegroundPermissionsAsync as jest.Mock).mockResolvedValueOnce({ granted: false });
  (isBatteryOptimizationEnabledAsync as jest.Mock).mockResolvedValueOnce(true);
  (isLowPowerModeEnabledAsync as jest.Mock).mockResolvedValueOnce(true);
  expect(await findProblems()).toEqual([
    'locationOff', 'permission', 'batteryOptimization', 'powerSaver',
  ]);
});

test('ruxsat butunlay rad etilgan bo‘lsa sozlama ochiladi', async () => {
  const open = jest.spyOn(Linking, 'openSettings').mockResolvedValue();
  (Location.getForegroundPermissionsAsync as jest.Mock).mockResolvedValueOnce({
    granted: false, canAskAgain: false,
  });
  await fixProblem('permission');
  expect(open).toHaveBeenCalled();
  expect(Location.requestForegroundPermissionsAsync).not.toHaveBeenCalled();
});
