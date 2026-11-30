import { describe, expect, it } from "vitest";
import { inLang, LANG_LABEL } from "./i18n";
import { newUzLetters, officialUz, UZ_ALPHABET } from "./uz-alphabet";

// The same cases as backend/tests/test_t_ai_uzbek.py::test_the_2027_alphabet, so both sides agree.
const CASES: [string, string][] = [
  ["Oʻzbekiston", "Özbekiston"],
  ["ogʻirligi", "oğirligi"],
  ["saqlash sharoiti", "saqlaş şaroiti"],
  ["choy, Chorsu, SHAHAR", "çoy, Çorsu, ŞAHAR"],
  ["Toʻgʻridan-toʻgʻri", "Töğridan-töğri"],
  ["maʼlumot, qalʼa, tong", "maʼlumot, qalʼa, tong"],
  ["avtobus (Demo Coach Lines), AvtoTicket", "avtobus (Demo Coach Lines), AvtoTicket"],
  ["Yo‘q", "Yöq"],
];

describe("Uzbek alphabet", () => {
  it.each(CASES)("%s -> %s", (text, expected) => {
    expect(newUzLetters(text)).toBe(expected);
  });

  it("turns look-alike apostrophes into the official characters", () => {
    expect(officialUz("yo'l, ma’lumot")).toBe("yoʻl, maʼlumot");
  });

  it("shows the language name and Uzbek text in the configured alphabet", () => {
    expect(UZ_ALPHABET).toBe("2027");
    expect(inLang(LANG_LABEL, "uz")).toBe("Özbek");
    expect(inLang({ en: "Search", uz: "Qidirish", ru: "Поиск" }, "en")).toBe("Search");
  });
});
