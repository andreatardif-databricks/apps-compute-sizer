import { describe, expect, it } from "vitest";
import { estimateMonthlyDbus, parseNumberInput } from "./estimator";

describe("estimateMonthlyDbus", () => {
  it("multiplies rate x hours x days", () => {
    expect(estimateMonthlyDbus(0.5, 8, 22)).toEqual({ ok: true, monthlyDbus: 88 });
    expect(estimateMonthlyDbus(3, 24, 30)).toEqual({ ok: true, monthlyDbus: 2160 });
  });
  it("rejects undocumented rate", () => {
    expect(estimateMonthlyDbus(null, 8, 22).ok).toBe(false);
  });
  it("rejects out-of-range or non-numeric input", () => {
    expect(estimateMonthlyDbus(1, 25, 22).ok).toBe(false);
    expect(estimateMonthlyDbus(1, -1, 22).ok).toBe(false);
    expect(estimateMonthlyDbus(1, 8, 32).ok).toBe(false);
    expect(estimateMonthlyDbus(1, Number.NaN, 22).ok).toBe(false);
  });
});

describe("boundaries", () => {
  it("accepts 0 and max bounds", () => {
    expect(estimateMonthlyDbus(1, 0, 22).ok).toBe(true);
    expect(estimateMonthlyDbus(1, 24, 22).ok).toBe(true);
    expect(estimateMonthlyDbus(1, 8, 0).ok).toBe(true);
    expect(estimateMonthlyDbus(1, 8, 31).ok).toBe(true);
  });
  it("rejects Infinity", () => {
    expect(estimateMonthlyDbus(1, Infinity, 22).ok).toBe(false);
    expect(estimateMonthlyDbus(1, 8, Infinity).ok).toBe(false);
  });
});

describe("parseNumberInput", () => {
  it("maps blank to NaN and parses numbers", () => {
    expect(parseNumberInput("")).toBeNaN();
    expect(parseNumberInput("   ")).toBeNaN();
    expect(parseNumberInput("8")).toBe(8);
    expect(parseNumberInput("2.5")).toBe(2.5);
  });
});
