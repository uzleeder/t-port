/**
 * Uzbek Latin as the site writes it. Texts are kept in the current official alphabet (oʻ, gʻ with
 * U+02BB, tutuq ʼ U+02BC, sh, ch) and converted when shown: the 2026 alphabet law (OʻRQ-1184, signed
 * 21 October 2026, in force from April 2027) replaces Oʻ, Gʻ, Sh, Ch with Ö, Ğ, Ş, Ç and keeps the
 * tutuq. Set NEXT_PUBLIC_UZ_ALPHABET=1995 to keep the current letters. Same rules as the backend's
 * app/ai/language.py, so the page and T-AI's replies always match.
 */

export const UZ_ALPHABET: "2027" | "1995" =
  process.env.NEXT_PUBLIC_UZ_ALPHABET === "1995" ? "1995" : "2027";

const APOS = "'’‘`ʻʼ´ʹ′";
const OG = new RegExp("([oOgG])[" + APOS + "](?=\\p{L})", "gu");
const TUTUQ = new RegExp(
  "(?<=\\p{L})[" + APOS.replace("ʻ", "") + "](?=\\p{L})",
  "gu",
);
const NEW: Record<string, string> = {
  Oʻ: "Ö",
  oʻ: "ö",
  Gʻ: "Ğ",
  gʻ: "ğ",
  SH: "Ş",
  Sh: "Ş",
  sh: "ş",
  CH: "Ç",
  Ch: "Ç",
  ch: "ç",
};
const NEW_RE = /Oʻ|oʻ|Gʻ|gʻ|SH|Sh|sh|CH|Ch|ch/g;
const WORD = /\p{L}[\p{L}\p{N}_ʻʼ'-]*/gu;
/** Uzbek Latin has no c (except in ch) and no w: such words are foreign names and keep their spelling. */
const FOREIGN = /[wW]|[cC](?![hH])/;

/** Look-alike apostrophes -> the official oʻ, gʻ and tutuq. */
export function officialUz(text: string): string {
  return text.replace(OG, "$1ʻ").replace(TUTUQ, "ʼ");
}

/** Current official Latin -> the 2027 letters: "Oʻzbekiston" -> "Özbekiston", "choy" -> "çoy". */
export function newUzLetters(text: string): string {
  return officialUz(text).replace(WORD, (w) =>
    FOREIGN.test(w) ? w : w.replace(NEW_RE, (m) => NEW[m]),
  );
}

/** Uzbek text in the configured alphabet. */
export function uzOut(text: string): string {
  return UZ_ALPHABET === "2027" ? newUzLetters(text) : officialUz(text);
}
