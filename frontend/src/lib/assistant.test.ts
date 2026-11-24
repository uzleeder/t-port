import { describe, expect, it } from "vitest";
import { appliedCorrections, confirmChoices, understoodAs, type InterpretResponse } from "./assistant";

const base: InterpretResponse["intent"] = {
  origin_id: "samarkand",
  destination_id: "khiva",
  travel_date: "2026-11-12",
  modes: [],
  budget_preference: "any",
  max_price: null,
  time_preference: "any",
  sort: "recommended",
  depart_after: null,
  depart_before: null,
  arrive_before: null,
  max_transfers: 1,
  transfer_preference: "any",
  prefer_modes: [],
  compare_modes: false,
};

describe("understoodAs", () => {
  it("is empty for a plain request", () => {
    expect(understoodAs(base)).toEqual([]);
  });

  it("lists validated constraints only", () => {
    expect(
      understoodAs({
        ...base,
        modes: ["train", "bus"],
        arrive_before: "18:00",
        max_transfers: 2,
        transfer_preference: "fewest",
        max_price: "400000",
        compare_modes: true,
      }),
    ).toEqual(["train or bus", "arrive by 18:00", "fewest changes", "max 400,000 UZS", "compare modes"]);
    expect(understoodAs({ ...base, max_transfers: 0, prefer_modes: ["train"] })).toEqual([
      "prefer train",
      "direct only",
    ]);
  });
});

describe("T-AI understanding helpers", () => {
  const base = {
    original: "Toshkntdan samrqandga",
    normalized: "Toshkntdan samrqandga",
    corrected: "Toshkentdan Samarqandga",
    language: "uz-Latn",
    language_confidence: 1,
    mixed_languages: [],
    reply_language: "uz" as const,
    corrections: [
      { original: "Toshkntdan", corrected: "Toshkentdan", location_id: "tashkent", confidence: 0.9, action: "auto" as const, role: "origin" },
      { original: "Bukhra", corrected: "Bukhara", location_id: "bukhara", confidence: 0.75, action: "suggest" as const, role: null },
    ],
    suggested_text: null,
    ambiguous: [],
  };

  it("lists only the corrections T-AI applied on its own", () => {
    expect(appliedCorrections(base)).toEqual(["Toshkntdan → Toshkentdan"]);
    expect(appliedCorrections(null)).toEqual([]);
  });

  it("offers the suggestion as a one-tap yes, in the user's language", () => {
    const choices = confirmChoices({ ...base, suggested_text: "Toshkentdan Buxoroga" });
    expect(choices).toEqual([{ label: "Ha: Toshkentdan Buxoroga", text: "Toshkentdan Buxoroga" }]);
  });

  it("lets the user pick between two places instead of guessing", () => {
    const choices = confirmChoices({
      ...base,
      corrected: "Men Kattaga boraman",
      ambiguous: [
        {
          word: "Kattaga",
          candidates: [
            { id: "a", name: "Kattaqo'rg'on (Samarkand Region)", replacement: "Kattaqo'rg'onga" },
            { id: "b", name: "Kattabog' (Somewhere)", replacement: "Kattabog'ga" },
          ],
        },
      ],
    });
    expect(choices.map((c) => c.text)).toEqual(["Men Kattaqo'rg'onga boraman", "Men Kattabog'ga boraman"]);
  });
});
