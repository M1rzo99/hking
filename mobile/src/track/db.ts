import { openDatabaseSync, type SQLiteDatabase } from 'expo-sqlite';

/** GPS bergan xom nuqta. O'zgartirilmaydi. */
export type TrackPoint = {
  timestamp: number;
  coords: {
    latitude: number;
    longitude: number;
    altitude: number | null;
    accuracy: number | null;
    speed: number | null;
  };
};

export type Session = {
  id: number;
  started_at: number;
  ended_at: number | null;
  battery_start: number | null;
  battery_end: number | null;
};

export type Stats = {
  count: number;
  first_time: number | null;
  last_time: number | null;
  /** Ketma-ket ikki nuqta orasidagi eng uzun vaqt, ms */
  max_gap: number | null;
  /** GPS vaqti bilan bazaga yozilgan vaqt orasidagi eng katta farq, ms */
  max_delay: number | null;
  last_accuracy: number | null;
};

let database: SQLiteDatabase | undefined;

function db(): SQLiteDatabase {
  if (!database) {
    database = openDatabaseSync('track.db');
    // FULL: har yozuv diskka tushadi, telefon o'chib qolsa ham yo'qolmaydi
    database.execSync(`
      PRAGMA journal_mode = WAL;
      PRAGMA synchronous = FULL;
      CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY,
        started_at INTEGER NOT NULL,
        ended_at INTEGER,
        battery_start REAL,
        battery_end REAL
      );
      CREATE TABLE IF NOT EXISTS points (
        id INTEGER PRIMARY KEY,
        session_id INTEGER NOT NULL REFERENCES sessions(id),
        time INTEGER NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        altitude REAL,
        accuracy REAL,
        speed REAL,
        saved_at INTEGER NOT NULL,
        UNIQUE (session_id, time)
      );
    `);
  }
  return database;
}

export function createSession(battery: number | null): number {
  return db().runSync('INSERT INTO sessions (started_at, battery_start) VALUES (?, ?)', [
    Date.now(),
    battery,
  ]).lastInsertRowId;
}

export function endSession(id: number, battery: number | null): void {
  db().runSync('UPDATE sessions SET ended_at = ?, battery_end = ? WHERE id = ?', [
    Date.now(),
    battery,
    id,
  ]);
}

export function lastSession(): Session | null {
  return db().getFirstSync<Session>('SELECT * FROM sessions ORDER BY id DESC LIMIT 1');
}

/**
 * Nuqtalarni oxirgi yurishga yozadi. Yurish tugagandan keyin navbatdan kechikib kelgan
 * nuqta ham saqlanadi, takror kelgani esa ikki marta yozilmaydi.
 */
export function savePoints(points: TrackPoint[]): void {
  for (const { timestamp, coords } of points) {
    db().runSync(
      `INSERT INTO points
         (session_id, time, latitude, longitude, altitude, accuracy, speed, saved_at)
       SELECT id, ?, ?, ?, ?, ?, ?, ? FROM sessions ORDER BY id DESC LIMIT 1
       ON CONFLICT (session_id, time) DO NOTHING`,
      [
        Math.round(timestamp),
        coords.latitude,
        coords.longitude,
        coords.altitude,
        coords.accuracy,
        coords.speed,
        Date.now(),
      ],
    );
  }
}

export function sessionStats(id: number): Stats {
  return db().getFirstSync<Stats>(
    `SELECT COUNT(*) AS count, MIN(time) AS first_time, MAX(time) AS last_time,
       MAX(gap) AS max_gap, MAX(saved_at - time) AS max_delay,
       (SELECT accuracy FROM points WHERE session_id = ?1 ORDER BY time DESC LIMIT 1)
         AS last_accuracy
     FROM (SELECT time, saved_at, time - LAG(time) OVER (ORDER BY time) AS gap
           FROM points WHERE session_id = ?1)`,
    [id],
  )!;
}

export function sessionLine(id: number): [number, number][] {
  return db()
    .getAllSync<{ longitude: number; latitude: number }>(
      'SELECT longitude, latitude FROM points WHERE session_id = ? ORDER BY time',
      [id],
    )
    .map((p) => [p.longitude, p.latitude]);
}
