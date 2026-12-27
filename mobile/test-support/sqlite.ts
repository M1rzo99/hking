/** expo-sqlite o'rniga Node'ning haqiqiy SQLite'i, faylda. */
import { DatabaseSync, type SQLInputValue } from 'node:sqlite';

export const file = { path: '' };

export function openDatabaseSync() {
  const db = new DatabaseSync(file.path);
  return {
    execSync: (sql: string) => db.exec(sql),
    runSync: (sql: string, params: SQLInputValue[] = []) => {
      const result = db.prepare(sql).run(...params);
      return { lastInsertRowId: Number(result.lastInsertRowid), changes: Number(result.changes) };
    },
    getFirstSync: (sql: string, params: SQLInputValue[] = []) =>
      db.prepare(sql).get(...params) ?? null,
    getAllSync: (sql: string, params: SQLInputValue[] = []) => db.prepare(sql).all(...params),
  };
}
