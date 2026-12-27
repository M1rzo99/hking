import { messages, type Locale } from '@hiking/shared';
import { getBatteryLevelAsync } from 'expo-battery';
import * as Location from 'expo-location';
import * as TaskManager from 'expo-task-manager';

import { createSession, endSession, lastSession, savePoints, type TrackPoint } from './db';

export const TRACK_TASK = 'track-points';

let saveError: string | null = null;
let gpsError = false;

/** Oxirgi yozish xatosi. Koordinata bo'lmaydi. */
export const lastSaveError = () => saveError;

/** GPS hozir joy bermayapti. Keyingi nuqta kelishi bilan o'zi o'chadi. */
export const gpsLost = () => gpsError;

// Ilova ekransiz (fonda) uyg'onganda ham ishlashi uchun fayl yuklanishi bilan e'lon qilinadi
TaskManager.defineTask<{ locations: TrackPoint[] }>(TRACK_TASK, async ({ data, error }) => {
  if (error) {
    gpsError = true;
    return;
  }
  gpsError = false;
  try {
    savePoints(data.locations);
    saveError = null;
  } catch (cause) {
    saveError = cause instanceof Error ? cause.message : String(cause);
  }
});

async function batteryLevel(): Promise<number | null> {
  try {
    const level = await getBatteryLevelAsync();
    return level >= 0 ? level : null;
  } catch {
    return null;
  }
}

function startUpdates(locale: Locale): Promise<void> {
  const text = messages[locale].track;
  return Location.startLocationUpdatesAsync(TRACK_TASK, {
    accuracy: Location.Accuracy.BestForNavigation,
    timeInterval: 3000,
    distanceInterval: 0,
    activityType: Location.ActivityType.Fitness,
    pausesUpdatesAutomatically: false,
    showsBackgroundLocationIndicator: true,
    foregroundService: {
      notificationTitle: text.notificationTitle,
      notificationBody: text.notificationBody,
      notificationColor: '#F6A62A',
      killServiceOnDestroy: false,
    },
  });
}

export async function startRecording(locale: Locale): Promise<void> {
  gpsError = false;
  const id = createSession(await batteryLevel());
  try {
    await startUpdates(locale);
  } catch (error) {
    endSession(id, null);
    throw error;
  }
}

/** Uzilib qolgan yurishni o'sha yozuvning o'zida davom ettiradi. */
export const resumeRecording = startUpdates;

export async function stopRecording(): Promise<void> {
  if (await Location.hasStartedLocationUpdatesAsync(TRACK_TASK)) {
    await Location.stopLocationUpdatesAsync(TRACK_TASK);
  }
  const session = lastSession();
  if (session && session.ended_at === null) {
    endSession(session.id, await batteryLevel());
  }
}

export type RecorderState = 'idle' | 'recording' | 'interrupted';

export async function recorderState(): Promise<RecorderState> {
  const session = lastSession();
  if (!session || session.ended_at !== null) {
    return 'idle';
  }
  return (await Location.hasStartedLocationUpdatesAsync(TRACK_TASK)) ? 'recording' : 'interrupted';
}
