/* Random ids, hashes and keyed fingerprints. */
const encoder = new TextEncoder();

function base64url(bytes) {
  return btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
}

export function randomId() {
  return base64url(crypto.getRandomValues(new Uint8Array(32)));
}

/* Six digits, every value equally likely. */
export function randomCode() {
  const range = 1000000, limit = Math.floor(2 ** 32 / range) * range, box = new Uint32Array(1);
  do crypto.getRandomValues(box); while (box[0] >= limit);
  return String(box[0] % range).padStart(6, "0");
}

export async function hash(text) {
  return base64url(new Uint8Array(await crypto.subtle.digest("SHA-256", encoder.encode(text))));
}

/* A fingerprint that nobody can make, or test guesses against, without the server's key.
   "purpose" keeps an email's mark different from a code's or a network's. */
export async function mark(key, purpose, text) {
  const imported = await crypto.subtle.importKey("raw", encoder.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return base64url(new Uint8Array(await crypto.subtle.sign("HMAC", imported, encoder.encode(`${purpose}\n${text}`))));
}
