/* Sends the sign-in code through Resend. The address is used for this one email and not kept here. */
import { CODE_MINUTES } from "./store.js";

const RESEND = "https://api.resend.com/emails";
const WAIT_MS = 10000;

export function codeEmail(code, siteHost) {
  const lines = [
    `Your Starter Money code is ${code}`,
    `Type it on the page where you asked for it. It works for ${CODE_MINUTES} minutes, once.`,
    "If you did not ask for this, you can ignore it. Nobody will ever call or message you for this code, so do not share it.",
  ];
  const html = `<div style="font-family:system-ui,Segoe UI,Arial,sans-serif;font-size:16px;line-height:1.5;color:#1f2a2e;max-width:30em">`
    + `<p>Your Starter Money code is</p><p style="font-size:32px;font-weight:700;letter-spacing:4px;margin:8px 0">${code}</p>`
    + `<p>${lines[1]}</p><p style="color:#4d5b5f">${lines[2]}</p><p style="color:#4d5b5f">${siteHost}</p></div>`;
  return { subject: `${code} is your Starter Money code`, text: `${lines.join("\n\n")}\n\n${siteHost}\n`, html };
}

export async function sendCode(env, to, code, siteHost) {
  const response = await fetch(env.MAIL_URL || RESEND, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.MAIL_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: env.MAIL_FROM, to: [to], ...codeEmail(code, siteHost) }),
    signal: AbortSignal.timeout(WAIT_MS),
  });
  if (!response.ok) throw new Error(`mail service answered ${response.status}`); // never log the address
}
