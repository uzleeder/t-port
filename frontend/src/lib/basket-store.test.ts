import { describe, expect, it } from "vitest";
import { addLeg, basketTotal, removeLeg, sanitize, type BasketLeg } from "./basket-store";

const leg = (over: Partial<BasketLeg> = {}): BasketLeg => ({
  id: "a",
  from: "Tashkent",
  to: "Samarkand",
  date: "2026-12-01",
  mode: "train",
  provider: "Uzbekistan Railways",
  url: "https://eticket.railway.uz/en/",
  price: null,
  currency: null,
  priceType: null,
  ...over,
});

describe("journey basket", () => {
  it("adds legs once and removes them", () => {
    let legs = addLeg([], leg());
    legs = addLeg(legs, leg());
    expect(legs).toHaveLength(1);
    legs = addLeg(legs, leg({ id: "b", from: "Samarkand", to: "Bukhara", mode: "bus" }));
    expect(removeLeg(legs, "a").map((l) => l.id)).toEqual(["b"]);
  });

  it("shows no total when no price is known (provider links have none)", () => {
    expect(basketTotal([])).toEqual({ kind: "empty" });
    expect(basketTotal([leg(), leg({ id: "b" })])).toEqual({ kind: "none" });
  });

  it("totals only when every price is known, otherwise says it is partial", () => {
    const priced = leg({ id: "p", price: "120000", currency: "UZS", priceType: "indicative" });
    expect(basketTotal([priced, leg({ id: "q", price: "90000", currency: "UZS", priceType: "confirmed" })])).toEqual({
      kind: "full",
      amount: 210000,
      currency: "UZS",
    });
    expect(basketTotal([priced, leg()])).toEqual({ kind: "partial", amount: 120000, currency: "UZS", unknown: 1 });
  });

  it("never adds demo prices or mixes currencies", () => {
    expect(basketTotal([leg({ price: "100", currency: "UZS", priceType: "demo" })])).toEqual({ kind: "none" });
    expect(
      basketTotal([
        leg({ id: "x", price: "100", currency: "UZS", priceType: "indicative" }),
        leg({ id: "y", price: "10", currency: "USD", priceType: "indicative" }),
      ]),
    ).toEqual({ kind: "mixed" });
  });

  it("drops stored legs with unsafe links or malformed prices", () => {
    const stored = [
      leg(),
      leg({ id: "js", url: "javascript:alert(1)" }),
      leg({ id: "http", url: "http://evil.example/" }),
      leg({ id: "proto", url: "//evil.example/" }),
      { ...leg({ id: "bad" }), price: "12abc" },
      leg({ id: "page", url: "/journeys/abc" }),
    ];
    expect(sanitize(stored).map((l) => l.id)).toEqual(["a", "page"]);
    expect(sanitize("nope")).toEqual([]);
  });
});
