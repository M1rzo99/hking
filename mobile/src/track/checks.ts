import {
  isBatteryOptimizationEnabledAsync,
  isLowPowerModeEnabledAsync,
} from 'expo-battery';
import { ActivityAction, startActivityAsync } from 'expo-intent-launcher';
import * as Location from 'expo-location';
import { Linking, PermissionsAndroid, Platform } from 'react-native';

export type Problem =
  | 'locationOff'
  | 'permission'
  | 'precise'
  | 'notifications'
  | 'batteryOptimization'
  | 'powerSaver';

/** Bular hal bo'lmaguncha yozuv boshlanmaydi. Qolganlari ogohlantirish. */
export const blocking: Problem[] = ['locationOff', 'permission', 'precise'];

const notificationsNeeded = Platform.OS === 'android' && Number(Platform.Version) >= 33;

export async function findProblems(): Promise<Problem[]> {
  const [locationOn, permission, optimized, powerSaver, notifications] = await Promise.all([
    Location.hasServicesEnabledAsync(),
    Location.getForegroundPermissionsAsync(),
    isBatteryOptimizationEnabledAsync(),
    isLowPowerModeEnabledAsync(),
    notificationsNeeded
      ? PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.POST_NOTIFICATIONS)
      : true,
  ]);
  const problems: Problem[] = [];
  if (!locationOn) problems.push('locationOff');
  if (!permission.granted) problems.push('permission');
  else if (permission.android?.accuracy === 'coarse') problems.push('precise');
  if (!notifications) problems.push('notifications');
  if (optimized) problems.push('batteryOptimization');
  if (powerSaver) problems.push('powerSaver');
  return problems;
}

async function openAndroid(action: ActivityAction): Promise<void> {
  try {
    await startActivityAsync(action);
  } catch {
    // Ba'zi telefonlarda bu sahifa yo'q
    await Linking.openSettings();
  }
}

/** Muammoni hal qiladigan oynani yoki sozlamani ochadi. */
export async function fixProblem(problem: Problem): Promise<void> {
  if (problem === 'permission' || problem === 'precise') {
    const { canAskAgain } = await Location.getForegroundPermissionsAsync();
    if (problem === 'permission' && canAskAgain) {
      await Location.requestForegroundPermissionsAsync();
      return;
    }
    await Linking.openSettings();
    return;
  }
  if (problem === 'notifications') {
    const result = await PermissionsAndroid.request(
      PermissionsAndroid.PERMISSIONS.POST_NOTIFICATIONS,
    );
    if (result === PermissionsAndroid.RESULTS.NEVER_ASK_AGAIN) await Linking.openSettings();
    return;
  }
  if (Platform.OS !== 'android') {
    await Linking.openSettings();
    return;
  }
  await openAndroid(
    {
      locationOff: ActivityAction.LOCATION_SOURCE_SETTINGS,
      batteryOptimization: ActivityAction.IGNORE_BATTERY_OPTIMIZATION_SETTINGS,
      powerSaver: ActivityAction.BATTERY_SAVER_SETTINGS,
    }[problem],
  );
}
