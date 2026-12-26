import assert from "node:assert/strict";
import { after, before, beforeEach, test } from "node:test";
import { createServer } from "node:http";
import { handle, inboxOf, networkOf } from "../../account/api.js";
import { fakeD1 } from "./fake-d1.js";

const SITE = "https://guide.example";
const DAY = 86400000;
const NOW = 1766620800000;
let db, env, mails, mailStatus, mailServer;

before(async () => {
  mailServer = createServer((request, response) => {
    let text = "";
    request.on("data", (part) => { text += part; });
    request.on("end", () => {
      mails.push({ ...JSON.parse(text), auth: request.headers.authorization });
      response.writeHead(mailStatus).end("{}");
    });
  });
  await new Promise((ready) => { mailServer.listen(0, "127.0.0.1", ready); });
});
after(() => mailServer.close());
beforeEach(() => {
  db = fakeD1();
  mails = [];
  mailStatus = 200;
  env = { DB: db, SITE_ORIGIN: SITE, SECRET_KEY: "test-key", MAIL_KEY: "mail-key", MAIL_FROM: "Guide <hello@guide.example>", MAIL_URL: `http://127.0.0.1:${mailServer.address().port}/` };
});

async function call(method, path, { body, cookie = "", origin = SITE, now = NOW, type = "application/json", ip = "10.0.0.1" } = {}) {
  const headers = { "Content-Type": type, Cookie: cookie, "CF-Connecting-IP": ip };
  if (origin) headers.Origin = origin;
  const response = await handle(new Request(`${SITE}/api/${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env, now);
  return { status: response.status, json: await response.json(), cookies: response.headers.getSetCookie() };
}

const part = (cookies, name) => cookies.find((c) => c.startsWith(name))?.split(";")[0] ?? "";
const lastCode = () => mails.at(-1).subject.slice(0, 6);
const count = (table) => db.raw.prepare(`SELECT COUNT(*) AS n FROM ${table}`).get().n;

async function askCode(email, options = {}) {
  const { status, json, cookies } = await call("POST", "code", { ...options, body: { email } });
  return { status, error: json.error, cookie: part(cookies, "__Host-sm_try") };
}

async function signIn(email, options = {}) {
  const { cookie } = await askCode(email, options);
  const { status, json, cookies } = await call("POST", "session", { ...options, cookie, body: { code: lastCode() } });
  assert.equal(status, 200);
  return { ...json, cookie: part(cookies, "__Host-sm_session"), cookies };
}

test("the same email reaches the same account, however it is typed", async () => {
  const first = await signIn("asha@example.com");
  const again = await signIn("  Asha@Example.com ");
  const other = await signIn("ravi@example.com");
  assert.deepEqual([first.isNew, again.isNew, other.isNew], [true, false, true]);
  assert.equal(first.tag, again.tag);
  assert.notEqual(first.tag, other.tag);
  assert.equal(count("accounts"), 2);
});

test("the email address, the code and the network address are never stored", async () => {
  await askCode("asha@example.com", { ip: "203.0.113.9" });
  const pending = lastCode();
  const { cookie } = await signIn("ravi@example.com");
  const everything = ["accounts", "sessions", "codes", "counters"].map((t) => JSON.stringify(db.raw.prepare(`SELECT * FROM ${t}`).all())).join();
  for (const secret of ["asha", "ravi", "example.com", "203.0.113", `"${pending}"`, cookie.split("=")[1]]) assert.ok(!everything.includes(secret), secret);
});

test("the email carries only the code and goes only to the address typed", async () => {
  await askCode("asha@example.com");
  assert.match(mails[0].subject, /^\d{6} is your Starter Money code$/);
  assert.deepEqual(mails[0].to, ["asha@example.com"]);
  assert.equal(mails[0].auth, "Bearer mail-key");
  assert.ok(mails[0].text.includes(lastCode()) && mails[0].html.includes(lastCode()));
});

test("a reader on the Hindi pages gets the email in Hindi, with the Hindi site's address", async () => {
  await call("POST", "code", { body: { email: "asha@example.com", lang: "hi" } });
  const [mail] = mails;
  assert.match(mail.subject, /^\d{6} आपका Starter Money कोड है$/);
  assert.deepEqual(mail.to, ["asha@example.com"]);
  for (const body of [mail.text, mail.html]) {
    assert.ok(body.includes(lastCode()) && body.includes("10 मिनट") && body.includes("guide.example/hi/"), body);
    assert.ok(!/Type it|did not ask|Your Starter/.test(body), body);
  }
  assert.ok(mail.html.includes('lang="hi"'));
});

test("any other language asked for gets the English email", async () => {
  for (const lang of [undefined, "en", "HI", "fr", ["hi"], { hi: 1 }, "hi<script>"]) {
    await call("POST", "code", { body: { email: "asha@example.com", lang }, ip: `10.0.1.${mails.length}` });
    assert.match(mails.at(-1).subject, /^\d{6} is your Starter Money code$/, String(lang));
    assert.ok(mails.at(-1).text.endsWith("\n\nguide.example\n") && mails.at(-1).html.includes('lang="en"'), String(lang));
  }
});

test("addresses that are not one plain email are refused and nothing is sent", async () => {
  for (const bad of ["", "asha", "a@b", "a@b.com,c@d.com", "a b@c.com", "a@b.com\nBcc: x@y.com", "<a@b.com>", `${"a".repeat(65)}@b.com`, null, { a: 1 }, ["a@b.com", "c@d.com"]]) {
    assert.equal((await askCode(bad)).error, "bad-email", String(bad));
  }
  assert.equal(mails.length, 0);
});

test("a known and an unknown email get the same answer", async () => {
  await signIn("asha@example.com");
  const known = await call("POST", "code", { body: { email: "asha@example.com" } });
  const unknown = await call("POST", "code", { body: { email: "nobody@example.com" } });
  assert.deepEqual([known.status, known.json], [unknown.status, unknown.json]);
});

test("a code works once", async () => {
  const { cookie } = await askCode("asha@example.com");
  const tries = await Promise.all([1, 2, 3].map(() => call("POST", "session", { cookie, body: { code: lastCode() } })));
  assert.deepEqual(tries.map((t) => t.status).sort(), [200, 400, 400]);
});

test("a code allows five guesses, then the right one fails too", async () => {
  const { cookie } = await askCode("asha@example.com");
  const right = lastCode(), wrong = right === "000000" ? "000001" : "000000";
  for (let i = 0; i < 5; i += 1) assert.equal((await call("POST", "session", { cookie, body: { code: wrong } })).json.error, "wrong-code");
  assert.equal((await call("POST", "session", { cookie, body: { code: right } })).json.error, "code-ended");
  assert.equal(count("accounts"), 0);
});

test("a code ends after ten minutes", async () => {
  const { cookie } = await askCode("asha@example.com");
  assert.equal((await call("POST", "session", { cookie, body: { code: lastCode() }, now: NOW + 11 * 60000 })).json.error, "code-ended");
});

test("a stranger asking for the same email cannot cancel a reader's code or use up the day", async () => {
  const { cookie } = await askCode("asha@example.com");
  const code = lastCode();
  for (let i = 0; i < 9; i += 1) await askCode("asha@example.com", { ip: "10.9.9.9" });
  assert.equal(mails.length, 5);
  assert.equal((await call("POST", "session", { cookie, body: { code } })).status, 200);
  assert.equal((await askCode("asha@example.com")).status, 200);
});

test("a code works only in the browser that asked for it", async () => {
  await askCode("asha@example.com");
  const thief = await askCode("thief@example.com");
  const ashas = mails[0].subject.slice(0, 6);
  if (ashas !== lastCode()) assert.equal((await call("POST", "session", { cookie: thief.cookie, body: { code: ashas } })).status, 400);
  assert.equal((await call("POST", "session", { body: { code: ashas } })).json.error, "code-ended");
});

test("limits hold per email, per network and for the day, and clear the next day", async () => {
  for (let i = 0; i < 12; i += 1) assert.equal((await askCode("asha@example.com", { ip: `10.1.0.${i}` })).status, 200);
  assert.equal((await askCode("asha@example.com", { ip: "10.1.0.99" })).error, "too-many");
  assert.equal((await askCode("asha+x@example.com", { ip: "10.1.0.99" })).error, "too-many");
  for (let i = 0; i < 25; i += 1) await askCode(`p${i}@example.com`, { ip: "10.2.0.1" });
  assert.equal((await askCode("new@example.com", { ip: "10.2.0.1" })).error, "too-many");
  for (let i = 0; i < 58; i += 1) await askCode(`q${i}@example.com`, { ip: `10.3.0.${i}` });
  assert.equal(mails.length, 95);
  assert.equal((await askCode("late@example.com", { ip: "10.4.0.1" })).error, "busy");
  assert.equal((await askCode("late@example.com", { ip: "10.4.0.1", now: NOW + DAY })).status, 200);
});

test("requests at the same moment cannot get past the limits", async () => {
  const plain = env.DB;
  const slow = (statement) => new Proxy(statement, { get: (target, name) => {
    if (name === "bind") return (...values) => slow(target.bind(...values));
    const value = target[name];
    if (!["run", "first", "all"].includes(name)) return typeof value === "function" ? value.bind(target) : value;
    return async (...args) => { await new Promise((done) => { setTimeout(done, 3); }); return value.apply(target, args); };
  } });
  env = { ...env, DB: { prepare: (sql) => slow(plain.prepare(sql)), batch: (list) => plain.batch(list) } };
  await Promise.all(Array.from({ length: 40 }, () => askCode("asha@example.com")));
  assert.equal(mails.length, 4);
  await Promise.all(Array.from({ length: 60 }, (_, i) => askCode(`p${i}@example.com`)));
  assert.equal(mails.length, 25);
});

test("one home's IPv6 block and one inbox's aliases each count once", () => {
  assert.equal(networkOf("2401:4900:1c2a:0b3f:1:2:3:4"), networkOf("2401:4900:1c2a:b3f::9"));
  assert.notEqual(networkOf("2401:4900:1c2a:b3f::9"), networkOf("2401:4900:1c2a:b40::9"));
  assert.equal(networkOf("2401::1"), "2401:0:0:0");
  assert.equal(networkOf("10.0.0.1"), "10.0.0.1");
  assert.equal(inboxOf("a.sha+money@gmail.com"), "asha@gmail.com");
  assert.equal(inboxOf("a.sha+money@example.com"), "a.sha@example.com");
});

test("a refused request writes nothing", async () => {
  await askCode("asha@example.com");
  db.raw.prepare("UPDATE counters SET n = 95 WHERE what = 'all'").run();
  const rows = () => JSON.stringify(db.raw.prepare("SELECT * FROM counters ORDER BY what").all());
  const before = rows();
  await askCode("b@example.com");
  assert.equal(rows(), before);
});

test("when the mail service fails the reader is told, and the address is not logged", async () => {
  mailStatus = 500;
  const logged = [], quiet = console.error;
  console.error = (...parts) => logged.push(parts.join(" "));
  const { error } = await askCode("asha@example.com");
  console.error = quiet;
  assert.equal(error, "mail-failed");
  assert.ok(logged.length === 1 && !logged[0].includes("asha"));
});

test("nothing works without signing in, or from another site", async () => {
  const { cookie } = await signIn("asha@example.com");
  for (const [method, path] of [["POST", "progress"], ["DELETE", "progress"], ["DELETE", "account"], ["DELETE", "sessions/others"]]) {
    const body = method === "POST" ? {} : undefined;
    assert.equal((await call(method, path, { body })).status, 401, path);
    assert.equal((await call(method, path, { body, cookie: "__Host-sm_session=guess" })).status, 401, path);
    for (const origin of ["https://evil.example", "null", ""]) assert.equal((await call(method, path, { body, cookie, origin })).status, 403, path);
  }
  assert.equal(count("accounts"), 1);
});

test("the session cookie is locked down", async () => {
  const { cookies } = await signIn("asha@example.com");
  for (const wanted of ["Secure", "HttpOnly", "SameSite=Strict", "Path=/"]) assert.ok(cookies.find((c) => c.startsWith("__Host-sm_session")).includes(wanted), wanted);
});

test("progress from two devices is joined, newest change first", async () => {
  const a = await signIn("asha@example.com"), b = await signIn("asha@example.com");
  const save = (cookie, items) => call("POST", "progress", { cookie, body: { items } });
  await save(a.cookie, { "done:tax": { v: 1, t: 100 }, "done:investing": { v: 1, t: 100 } });
  const { json } = await save(b.cookie, { "done:tax": { v: 0, t: 200 }, "done:investing": { v: 0, t: 50 }, "tick:tax:0a1b2c3d": { v: 1, t: 5 } });
  assert.deepEqual(json.items, { "done:tax": { v: 0, t: 200 }, "done:investing": { v: 1, t: 100 }, "tick:tax:0a1b2c3d": { v: 1, t: 5 } });
  assert.deepEqual((await save(a.cookie, {})).json.items, json.items);
});

test("two saves at the same time both survive", async () => {
  const { cookie } = await signIn("asha@example.com");
  await Promise.all(["one", "two", "three"].map((name) => call("POST", "progress", { cookie, body: { items: { [`done:${name}`]: { v: 1, t: 1 } } } })));
  assert.equal(Object.keys((await call("POST", "progress", { cookie, body: { items: {} } })).json.items).length, 3);
});

test("one reader never sees or changes another's progress", async () => {
  const a = await signIn("asha@example.com"), b = await signIn("ravi@example.com");
  await call("POST", "progress", { cookie: a.cookie, body: { items: { "done:tax": { v: 1, t: 1 } } } });
  assert.deepEqual((await call("POST", "progress", { cookie: b.cookie, body: { items: {} } })).json.items, {});
  await call("DELETE", "account", { cookie: b.cookie });
  assert.equal(Object.keys((await call("POST", "progress", { cookie: a.cookie, body: { items: {} } })).json.items).length, 1);
});

test("junk is dropped, sizes are limited, and a clock set to the future cannot win for ever", async () => {
  const { cookie } = await signIn("asha@example.com");
  const send = (items, options) => call("POST", "progress", { cookie, body: { items }, ...options });
  const items = { "done:ok": { v: 1, t: NOW + 10 * DAY }, "name:Asha": { v: 1, t: 1 }, "done:<b>": { v: 1, t: 1 }, "done:x": { v: 2, t: 1 }, "done:y": { v: 1, t: 1.5 }, "done:z": null, "done:note": { v: 1, t: 1, extra: "text" } };
  assert.deepEqual((await send(items)).json.items, { "done:ok": { v: 1, t: NOW }, "done:note": { v: 1, t: 1 } });
  for (const bad of [null, [], "x", 7]) assert.equal((await send(bad)).status, 200);
  assert.equal((await send({ a: "x".repeat(70000) })).status, 413);
  assert.equal((await send({}, { type: "text/plain" })).status, 415);
  assert.equal(Object.keys((await send(Object.fromEntries(Array.from({ length: 900 }, (_, i) => [`done:c${i}`, { v: 1, t: 1 }])))).json.items).length, 400);
});

test("deleting saved progress empties the account, and another device cannot bring it back", async () => {
  const a = await signIn("asha@example.com"), b = await signIn("asha@example.com");
  const save = (cookie, items, now) => call("POST", "progress", { cookie, body: { items }, now });
  const old = { "done:tax": { v: 1, t: NOW - 100 }, "tick:tax:0a1b2c3d": { v: 1, t: NOW + 60000 } }; // one clock runs a minute fast
  await save(a.cookie, old);
  const gone = await call("DELETE", "progress", { cookie: a.cookie });
  assert.deepEqual([gone.status, gone.json], [200, { cleared: NOW + 60000 }]);
  assert.equal(db.raw.prepare("SELECT data FROM accounts").get().data, "{}");
  assert.deepEqual((await save(b.cookie, old)).json, { items: {}, cleared: NOW + 60000 });
  const later = { "done:tax": { v: 1, t: NOW + 70000 } };
  assert.deepEqual((await save(b.cookie, later, NOW + 70000)).json.items, later);
  assert.equal((await signIn("asha@example.com")).cleared, NOW + 60000);
  assert.equal((await signIn("ravi@example.com")).cleared, 0);
});

test("a save at the same moment as a delete cannot undo it", async () => {
  const { cookie } = await signIn("asha@example.com");
  const old = { "done:tax": { v: 1, t: NOW - 1 } };
  await Promise.all([call("POST", "progress", { cookie, body: { items: old } }), call("DELETE", "progress", { cookie }), call("POST", "progress", { cookie, body: { items: old } })]);
  assert.deepEqual((await call("POST", "progress", { cookie, body: { items: old } })).json.items, {});
});

test("deleting an account leaves nothing of it behind", async () => {
  const { cookie } = await signIn("asha@example.com");
  await askCode("asha@example.com");
  assert.equal((await call("DELETE", "account", { cookie })).json.deleted, true);
  for (const table of ["accounts", "sessions", "codes"]) assert.equal(count(table), 0, table);
  assert.equal((await signIn("asha@example.com")).isNew, true);
});

test("signing out ends this session, and the others can be ended too", async () => {
  const [a, b, c] = [await signIn("asha@example.com"), await signIn("asha@example.com"), await signIn("asha@example.com")];
  const works = async ({ cookie }) => (await call("POST", "progress", { cookie, body: { items: {} } })).status === 200;
  await call("DELETE", "session", { cookie: a.cookie });
  assert.deepEqual([await works(a), await works(b), await works(c)], [false, true, true]);
  await call("DELETE", "sessions/others", { cookie: b.cookie });
  assert.deepEqual([await works(b), await works(c)], [true, false]);
});

test("sessions end after 180 days, and unused accounts and old counts are cleared", async () => {
  const { cookie } = await signIn("old@example.com");
  const status = async (days) => (await call("POST", "progress", { cookie, body: { items: {} }, now: NOW + days * DAY })).status;
  assert.deepEqual([await status(0), await status(181)], [200, 401]);
  await askCode("x@example.com", { now: NOW + 729 * DAY });
  assert.equal(count("accounts"), 1);
  await askCode("x@example.com", { now: NOW + 731 * DAY });
  assert.equal(count("accounts"), 0);
  assert.equal(db.raw.prepare("SELECT COUNT(*) AS n FROM counters WHERE day < ?").get(Math.floor(NOW / DAY) + 730).n, 0);
});

test("no query reads a whole table", () => {
  const plans = ["DELETE FROM codes WHERE email_mark = 'x'", "DELETE FROM codes WHERE expires < 1", "DELETE FROM sessions WHERE expires < 1", "DELETE FROM sessions WHERE account_id = 'x'",
    "DELETE FROM accounts WHERE seen < 1", "SELECT id FROM accounts WHERE email_mark = 'x'", "DELETE FROM counters WHERE day < 1", "SELECT n FROM counters WHERE day = 1 AND what IN ('a', 'b')"];
  for (const sql of plans) for (const row of db.raw.prepare(`EXPLAIN QUERY PLAN ${sql}`).all()) assert.ok(!row.detail.startsWith("SCAN"), `${sql}: ${row.detail}`);
});

test("unknown addresses are refused, and faults or missing settings do not leak details", async () => {
  for (const path of ["nothing", "constructor", "../progress"]) assert.equal((await call("GET", path)).status, 404, path);
  const quiet = console.error;
  console.error = () => {};
  const { cookie } = await signIn("asha@example.com");
  const whole = env;
  env = { ...whole, DB: { prepare() { throw new Error("secret detail"); } } };
  const fault = await call("POST", "progress", { cookie, body: {} });
  env = { ...whole, SECRET_KEY: undefined };
  const unset = await askCode("asha@example.com");
  console.error = quiet;
  assert.deepEqual([fault.status, fault.json, unset.error], [500, { error: "server" }, "server"]);
});
