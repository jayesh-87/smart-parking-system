import { rm } from "node:fs/promises";

export default async function globalTeardown() {
  const databasePath = process.env.PLAYWRIGHT_DATABASE_PATH;
  if (databasePath) {
    await rm(databasePath, { force: true });
    await rm(`${databasePath}-journal`, { force: true });
    await rm(`${databasePath}-shm`, { force: true });
    await rm(`${databasePath}-wal`, { force: true });
  }
}
