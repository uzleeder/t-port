import { describe, expect, it } from "vitest";
import { I18N, LANG_LABEL, LANGS } from "./i18n";
import { durationIn, TAI, TAI_MODE, TAI_PROMPTS } from "./tai-i18n";

/** Look-alike apostrophes inside a word (Uzbek must use oʻ/gʻ = U+02BB and tutuq = U+02BC). */
const LOOKALIKE = /\p{L}['‘’`´ʹ′]\p{L}/u;
const OKINA_MISPLACED = /(?<![oOgG])ʻ/u;
const TUTUQ_FOR_OG = /[oOgG]ʼ(?=\p{L})/u;

function uzbekProblems(text: string): string[] {
  const out: string[] = [];
  if (LOOKALIKE.test(text)) out.push("look-alike apostrophe");
  if (OKINA_MISPLACED.test(text)) out.push("ʻ after a letter other than o/g");
  if (TUTUQ_FOR_OG.test(text)) out.push("ʼ used for oʻ/gʻ");
  return out;
}

describe("Uzbek interface text uses the official Latin alphabet", () => {
  const uzbek: [string, string][] = [
    ...Object.entries(TAI).map(
      ([k, v]) => [`TAI.${k}`, v.uz] as [string, string],
    ),
    ...Object.entries(TAI_MODE).map(
      ([k, v]) => [`mode.${k}`, v.uz] as [string, string],
    ),
    ...TAI_PROMPTS.uz.map((p, i) => [`prompt ${i}`, p] as [string, string]),
    ...Object.entries(I18N).flatMap(([k, v]) =>
      typeof v === "object" && v && "uz" in v
        ? [[`I18N.${k}`, (v as { uz: string }).uz] as [string, string]]
        : [],
    ),
    ["LANG_LABEL.uz", LANG_LABEL.uz],
  ];

  it.each(uzbek)("%s", (_, text) => {
    expect(uzbekProblems(text)).toEqual([]);
  });

  it("names the language Oʻzbek", () => {
    expect(LANG_LABEL.uz).toBe("Oʻzbek");
  });
});

describe("T-AI page text", () => {
  it("has every string in every language", () => {
    for (const [key, tr] of Object.entries(TAI)) {
      for (const l of LANGS) expect(tr[l], `${key}.${l}`).toBeTruthy();
    }
  });

  it("keeps the same placeholders in every language", () => {
    for (const [key, tr] of Object.entries(TAI)) {
      const vars = (s: string) =>
        [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();
      for (const l of LANGS)
        expect(vars(tr[l]), `${key}.${l}`).toEqual(vars(tr.en));
    }
  });

  it("formats durations per language", () => {
    expect(durationIn(125, "en")).toBe("2h 05m");
    expect(durationIn(125, "uz")).toBe("2 soat 05 daq");
    expect(durationIn(45, "ru")).toBe("45 мин");
  });
});
