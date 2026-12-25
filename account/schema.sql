-- No email address is stored: only a keyed fingerprint of it, which cannot be turned back.
CREATE TABLE IF NOT EXISTS accounts (
  id TEXT PRIMARY KEY,
  email_mark TEXT NOT NULL UNIQUE,
  seen INTEGER NOT NULL,
  data TEXT NOT NULL,
  version INTEGER NOT NULL,
  -- When the reader last deleted their saved progress. Anything marked before then is refused.
  cleared INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS accounts_seen ON accounts (seen);
CREATE TABLE IF NOT EXISTS sessions (
  id_hash TEXT PRIMARY KEY,
  account_id TEXT NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  expires INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_account ON sessions (account_id);
CREATE INDEX IF NOT EXISTS sessions_expires ON sessions (expires);
-- A code that was emailed. It works for ten minutes, once, with five guesses.
CREATE TABLE IF NOT EXISTS codes (
  id_hash TEXT PRIMARY KEY,
  email_mark TEXT NOT NULL,
  code_mark TEXT NOT NULL,
  guesses INTEGER NOT NULL,
  expires INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS codes_email ON codes (email_mark);
CREATE INDEX IF NOT EXISTS codes_expires ON codes (expires);
-- How many codes were sent today: in all, per email and per network. Cleared after two days.
CREATE TABLE IF NOT EXISTS counters (
  day INTEGER NOT NULL,
  what TEXT NOT NULL,
  n INTEGER NOT NULL,
  PRIMARY KEY (day, what)
);
