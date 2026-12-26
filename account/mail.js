/* Sends the sign-in code through Resend, in the language of the page that asked. The address is used for this one email and not kept here. */
import { CODE_MINUTES } from "./store.js";

const RESEND = "https://api.resend.com/emails";
const WAIT_MS = 10000;

/* The words of the email in each language the site is written in. "Starter Money" stays as it is. */
const WORDS = Object.freeze({
  en: {
    subject: (code) => `${code} is your Starter Money code`,
    opening: "Your Starter Money code is",
    first: (code) => `Your Starter Money code is ${code}`,
    use: `Type it on the page where you asked for it. It works for ${CODE_MINUTES} minutes, once.`,
    care: "If you did not ask for this, you can ignore it. Nobody will ever call or message you for this code, so do not share it.",
    home: "",
  },
  hi: {
    subject: (code) => `${code} आपका Starter Money कोड है`,
    opening: "आपका Starter Money कोड",
    first: (code) => `आपका Starter Money कोड ${code} है`,
    use: `इसे उसी पेज पर टाइप करें जहाँ आपने कोड माँगा था। यह कोड ${CODE_MINUTES} मिनट तक ही चलेगा और सिर्फ़ एक बार इस्तेमाल हो सकता है।`,
    care: "अगर आपने यह कोड नहीं माँगा, तो आप इस ईमेल को अनदेखा कर सकते हैं। यह कोड माँगने के लिए कोई भी आपको कभी कॉल या मैसेज नहीं करेगा, इसलिए इसे किसी को न बताएँ।",
    home: "/hi/",
  },
});

const languageOf = (asked) => (typeof asked === "string" && Object.hasOwn(WORDS, asked) ? asked : "en");

export function codeEmail(code, siteHost, lang = "en") {
  const language = languageOf(lang), words = WORDS[language], site = siteHost + words.home;
  const html = `<div lang="${language}" style="font-family:system-ui,Segoe UI,Arial,sans-serif;font-size:16px;line-height:1.5;color:#1f2a2e;max-width:30em">`
    + `<p>${words.opening}</p><p style="font-size:32px;font-weight:700;letter-spacing:4px;margin:8px 0">${code}</p>`
    + `<p>${words.use}</p><p style="color:#4d5b5f">${words.care}</p><p style="color:#4d5b5f">${site}</p></div>`;
  return { subject: words.subject(code), text: `${[words.first(code), words.use, words.care].join("\n\n")}\n\n${site}\n`, html };
}

export async function sendCode(env, to, code, siteHost, lang) {
  const response = await fetch(env.MAIL_URL || RESEND, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.MAIL_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: env.MAIL_FROM, to: [to], ...codeEmail(code, siteHost, lang) }),
    signal: AbortSignal.timeout(WAIT_MS),
  });
  if (!response.ok) throw new Error(`mail service answered ${response.status}`); // never log the address
}
