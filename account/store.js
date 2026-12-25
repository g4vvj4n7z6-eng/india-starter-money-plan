/* Every database query in one place. All values are bound, never joined into the SQL. */
import { hash, randomId } from "./secrets.js";

const DAY = 24 * 60 * 60 * 1000;
export const SESSION_DAYS = 180;
export const CODE_MINUTES = 10;
const MAX_GUESSES = 5;
const UNUSED_ACCOUNT_LIFE = 730 * DAY; // the note on the My progress page promises two years

export function openStore(db, now) {
  const run = (sql, ...values) => db.prepare(sql).bind(...values).run();
  const first = (sql, ...values) => db.prepare(sql).bind(...values).first();
  const today = Math.floor(now / DAY);

  return {
    /* limits: [[what, most allowed today], ...]. Reads first, so a refused request writes nothing. */
    async underLimits(limits) {
      const marks = limits.map(() => "?").join(", ");
      const { results } = await db.prepare(`SELECT what, n FROM counters WHERE day = ? AND what IN (${marks})`)
        .bind(today, ...limits.map(([what]) => what)).all();
      const used = new Map(results.map((row) => [row.what, row.n]));
      return limits.every(([what, most]) => (used.get(what) ?? 0) < most);
    },
    /* Takes one from a day's allowance. One statement, so requests at the same moment cannot share a place. */
    async take([what, most]) {
      return Boolean(await first("INSERT INTO counters (day, what, n) VALUES (?, ?, 1) ON CONFLICT (day, what) DO UPDATE SET n = n + 1 WHERE n < ? RETURNING n", today, what, most));
    },

    /* Clears out old rows, on the first request of each day. */
    async tidyOnceADay() {
      const { meta } = await run("INSERT OR IGNORE INTO counters (day, what, n) VALUES (?, 'tidy', 1)", today);
      if (meta.changes !== 1) return;
      await db.batch([
        db.prepare("DELETE FROM codes WHERE expires < ?").bind(now),
        db.prepare("DELETE FROM sessions WHERE expires < ?").bind(now),
        db.prepare("DELETE FROM counters WHERE day < ?").bind(today - 1),
        db.prepare("DELETE FROM accounts WHERE seen < ?").bind(now - UNUSED_ACCOUNT_LIFE),
      ]);
    },

    /* Earlier codes stay good until they end, so a stranger cannot cancel the one a reader is waiting for. */
    async saveCode(emailMark, codeMark, id) {
      await run("INSERT INTO codes (id_hash, email_mark, code_mark, guesses, expires) VALUES (?, ?, ?, 0, ?)",
        await hash(id), emailMark, codeMark, now + CODE_MINUTES * 60 * 1000);
    },
    /* Uses up one guess, whether or not it turns out right. */
    async guess(id) {
      return first("UPDATE codes SET guesses = guesses + 1 WHERE id_hash = ? AND expires >= ? AND guesses < ? RETURNING email_mark, code_mark, guesses",
        await hash(id), now, MAX_GUESSES);
    },
    /* True only for the one request that removes it, so a code cannot be used twice. */
    async useCode(id) {
      return (await run("DELETE FROM codes WHERE id_hash = ?", await hash(id))).meta.changes === 1;
    },

    async findOrMakeAccount(emailMark) {
      const { meta } = await run("INSERT OR IGNORE INTO accounts (id, email_mark, seen, data, version) VALUES (?, ?, ?, '{}', 0)", randomId(), emailMark, now);
      const { id, cleared } = await first("SELECT id, cleared FROM accounts WHERE email_mark = ?", emailMark);
      return { id, cleared, isNew: meta.changes === 1 };
    },

    async openSession(accountId) {
      const id = randomId();
      await run("INSERT INTO sessions (id_hash, account_id, expires) VALUES (?, ?, ?)", await hash(id), accountId, now + SESSION_DAYS * DAY);
      return id;
    },
    async accountOfSession(id) {
      const row = await first("SELECT account_id FROM sessions WHERE id_hash = ? AND expires >= ?", await hash(id), now);
      return row ? row.account_id : null;
    },
    closeSession: async (id) => run("DELETE FROM sessions WHERE id_hash = ?", await hash(id)),
    closeOtherSessions: async (accountId, id) => run("DELETE FROM sessions WHERE account_id = ? AND id_hash <> ?", accountId, await hash(id)),

    progress: (accountId) => first("SELECT data, version, cleared FROM accounts WHERE id = ?", accountId),
    /* Saves only if nobody else saved since we read it. */
    async saveProgress(accountId, data, version) {
      const done = await run("UPDATE accounts SET data = ?, version = version + 1 WHERE id = ? AND version = ?", data, accountId, version);
      return done.meta.changes === 1;
    },
    /* Empties the saved progress, only if nobody saved since we read it. */
    async clearProgress(accountId, moment, version) {
      const done = await run("UPDATE accounts SET data = '{}', cleared = ?, version = version + 1 WHERE id = ? AND version = ?", moment, accountId, version);
      return done.meta.changes === 1;
    },
    markSeen: (accountId) => run("UPDATE accounts SET seen = ? WHERE id = ? AND seen < ?", now, accountId, now - DAY),

    removeAccount: (accountId) => db.batch([
      db.prepare("DELETE FROM codes WHERE email_mark = (SELECT email_mark FROM accounts WHERE id = ?)").bind(accountId),
      db.prepare("DELETE FROM sessions WHERE account_id = ?").bind(accountId),
      db.prepare("DELETE FROM accounts WHERE id = ?").bind(accountId),
    ]),
  };
}
