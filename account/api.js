/* The account service: sign in with an emailed code, save progress, sign out, delete.
   It keeps a random id, a fingerprint of the email, sign-ins, and what was read or ticked. */
import rules from "../site-assets/progress-rules.js";
import { sendCode } from "./mail.js";
import { mark, randomCode, randomId } from "./secrets.js";
import { CODE_MINUTES, openStore, SESSION_DAYS } from "./store.js";

const SESSION_COOKIE = "__Host-sm_session";
const TRY_COOKIE = "__Host-sm_try";
const MAX_BODY = 64 * 1024;
const SAVE_ATTEMPTS = 4;
const EMAIL = /^[^\s@<>"',;:()[\]\\]{1,64}@[a-z0-9](?:[a-z0-9.-]{0,250}[a-z0-9])?\.[a-z]{2,24}$/;
// The free mail plan sends 100 a day. Many homes in India share one address, so the network limit is not tight.
// "both" is one email from one network: a stranger cannot use up somebody's codes for the day from one place.
const LIMITS = Object.freeze({ all: 95, email: 12, network: 25, both: 4 });

class Refusal extends Error {
  constructor(status, reason) {
    super(reason);
    this.status = status;
  }
}

function cookie(name, value, maxAge) {
  return `${name}=${value}; Path=/; Max-Age=${maxAge}; Secure; HttpOnly; SameSite=Strict`;
}

function readCookie(request, name) {
  const found = (request.headers.get("Cookie") ?? "").split(/;\s*/).find((part) => part.startsWith(`${name}=`));
  return found ? found.slice(name.length + 1) : "";
}

function reply(body, { status = 200, cookies = [] } = {}) {
  const headers = new Headers({ "Content-Type": "application/json", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" });
  cookies.forEach((value) => headers.append("Set-Cookie", value));
  return new Response(JSON.stringify(body), { status, headers });
}

async function readBody(request) {
  if (!(request.headers.get("Content-Type") ?? "").startsWith("application/json")) throw new Refusal(415, "json-only");
  if (Number(request.headers.get("Content-Length") ?? 0) > MAX_BODY) throw new Refusal(413, "too-big");
  const text = await request.text();
  if (text.length > MAX_BODY) throw new Refusal(413, "too-big");
  try {
    const body = JSON.parse(text);
    if (body && typeof body === "object" && !Array.isArray(body)) return body;
  } catch { /* refused below */ }
  throw new Refusal(400, "bad-request");
}

/* One home usually holds a whole block of IPv6 addresses, so only the first half counts. */
export function networkOf(ip) {
  if (!ip.includes(":")) return ip;
  const [head, tail] = ip.split("::").map((side) => (side ? side.split(":") : []));
  const groups = tail ? [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill("0"), ...tail] : head;
  return groups.slice(0, 4).map((group) => parseInt(group, 16).toString(16)).join(":");
}

/* The inbox behind an address, for counting only: name+anything reaches the same person. */
export function inboxOf(email) {
  const [name, site] = email.split("@"), plain = name.split("+")[0] || name;
  return `${site === "gmail.com" ? plain.replaceAll(".", "") : plain}@${site}`;
}

async function signedIn(ctx) {
  const id = readCookie(ctx.request, SESSION_COOKIE);
  const account = id ? await ctx.store.accountOfSession(id) : null;
  if (!account) throw new Refusal(401, "signed-out");
  return account;
}

const ROUTES = {
  /* Says the same thing whether or not the email has an account. */
  "POST code": async (ctx) => {
    const body = await readBody(ctx.request);
    const email = String(body.email ?? "").trim().toLowerCase();
    if (email.length > 254 || !EMAIL.test(email)) throw new Refusal(400, "bad-email");
    const key = ctx.env.SECRET_KEY;
    const emailMark = await mark(key, "email", email);
    const inbox = await mark(key, "inbox", inboxOf(email));
    const network = await mark(key, "network", networkOf(ctx.request.headers.get("CF-Connecting-IP") ?? "unknown"));
    const all = ["all", LIMITS.all];
    const own = [[`b:${await mark(key, "both", `${inbox}\n${network}`)}`, LIMITS.both], [`n:${network}`, LIMITS.network], [`e:${inbox}`, LIMITS.email]];
    await ctx.store.tidyOnceADay();
    if (!(await ctx.store.underLimits([all]))) throw new Refusal(429, "busy");
    if (!(await ctx.store.underLimits(own))) throw new Refusal(429, "too-many");
    for (const limit of own) if (!(await ctx.store.take(limit))) throw new Refusal(429, "too-many");
    if (!(await ctx.store.take(all))) throw new Refusal(429, "busy");
    const id = randomId(), code = randomCode();
    await ctx.store.saveCode(emailMark, await mark(key, "code", `${id}\n${code}`), id);
    try {
      await sendCode(ctx.env, email, code, new URL(ctx.origin).hostname, body.lang);
    } catch (error) {
      console.error("mail", error?.message);
      throw new Refusal(502, "mail-failed");
    }
    return reply({ sent: true }, { cookies: [cookie(TRY_COOKIE, id, CODE_MINUTES * 60)] });
  },

  "POST session": async (ctx) => {
    const code = String((await readBody(ctx.request)).code ?? "").replace(/\D/g, "");
    const id = readCookie(ctx.request, TRY_COOKIE);
    if (!id) throw new Refusal(400, "code-ended");
    if (code.length !== 6) throw new Refusal(400, "wrong-code");
    const saved = await ctx.store.guess(id);
    if (!saved) throw new Refusal(400, "code-ended");
    if (saved.code_mark !== (await mark(ctx.env.SECRET_KEY, "code", `${id}\n${code}`))) throw new Refusal(400, "wrong-code");
    if (!(await ctx.store.useCode(id))) throw new Refusal(400, "code-ended");
    const account = await ctx.store.findOrMakeAccount(saved.email_mark);
    const session = await ctx.store.openSession(account.id);
    return reply({ isNew: account.isNew, cleared: account.cleared, tag: await ownerTag(ctx, account.id) },
      { cookies: [cookie(SESSION_COOKIE, session, SESSION_DAYS * 86400), cookie(TRY_COOKIE, "", 0)] });
  },
  "DELETE session": async (ctx) => {
    const id = readCookie(ctx.request, SESSION_COOKIE);
    if (id) await ctx.store.closeSession(id);
    return reply({ signedIn: false }, { cookies: [cookie(SESSION_COOKIE, "", 0)] });
  },
  "DELETE sessions/others": async (ctx) => {
    await ctx.store.closeOtherSessions(await signedIn(ctx), readCookie(ctx.request, SESSION_COOKIE));
    return reply({ done: true });
  },

  "POST progress": async (ctx) => {
    const account = await signedIn(ctx);
    const sent = rules.clean((await readBody(ctx.request)).items, ctx.now);
    await ctx.store.tidyOnceADay();
    for (let i = 0; i < SAVE_ATTEMPTS; i += 1) {
      const saved = await ctx.store.progress(account);
      const before = JSON.parse(saved.data);
      const items = rules.clean(rules.merge(before, rules.after(sent, saved.cleared)), ctx.now);
      if (rules.same(before, items) || (await ctx.store.saveProgress(account, JSON.stringify(items), saved.version))) {
        await ctx.store.markSeen(account);
        return reply({ items, cleared: saved.cleared });
      }
    }
    throw new Refusal(409, "try-again");
  },
  /* Deletes what was saved and keeps the account. The moment is kept, so a device that has not heard cannot send it back. */
  "DELETE progress": async (ctx) => {
    const account = await signedIn(ctx);
    for (let i = 0; i < SAVE_ATTEMPTS; i += 1) {
      const saved = await ctx.store.progress(account);
      const times = Object.values(JSON.parse(saved.data)).map((item) => item.t);
      const cleared = Math.max(ctx.now, saved.cleared, ...times);
      if (await ctx.store.clearProgress(account, cleared, saved.version)) return reply({ cleared });
    }
    throw new Refusal(409, "try-again");
  },

  "DELETE account": async (ctx) => {
    await ctx.store.removeAccount(await signedIn(ctx));
    return reply({ deleted: true }, { cookies: [cookie(SESSION_COOKIE, "", 0)] });
  },
};

/* Lets a shared device tell one account's ticks from another's, without revealing the account id. */
async function ownerTag(ctx, accountId) {
  return (await mark(ctx.env.SECRET_KEY, "tag", accountId)).slice(0, 16);
}

export async function handle(request, env, now = Date.now()) {
  const url = new URL(request.url);
  const origin = env.SITE_ORIGIN || url.origin;
  const name = `${request.method} ${url.pathname.replace(/^\/api\//, "")}`;
  try {
    if (!Object.hasOwn(ROUTES, name)) throw new Refusal(404, "not-found");
    if (request.headers.get("Origin") !== origin) throw new Refusal(403, "wrong-site");
    if (!env.SECRET_KEY || !env.MAIL_KEY || !env.MAIL_FROM) throw new Error("SECRET_KEY, MAIL_KEY and MAIL_FROM must be set");
    return await ROUTES[name]({ request, env, now, origin, store: openStore(env.DB, now) });
  } catch (error) {
    if (error instanceof Refusal) return reply({ error: error.message }, { status: error.status });
    console.error("account service", name, error?.message);
    return reply({ error: "server" }, { status: 500 });
  }
}
