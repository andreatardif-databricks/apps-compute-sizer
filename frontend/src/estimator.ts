export type Estimate = { ok: true; monthlyDbus: number } | { ok: false; error: string };

export function estimateMonthlyDbus(
  dbuPerHour: number | null,
  hoursPerDay: number,
  daysPerMonth: number,
): Estimate {
  if (dbuPerHour === null) return { ok: false, error: "DBU rate is not documented for this size." };
  if (!Number.isFinite(hoursPerDay) || hoursPerDay < 0 || hoursPerDay > 24)
    return { ok: false, error: "Hours per day must be between 0 and 24." };
  if (!Number.isFinite(daysPerMonth) || daysPerMonth < 0 || daysPerMonth > 31)
    return { ok: false, error: "Days per month must be between 0 and 31." };
  return { ok: true, monthlyDbus: Math.round(dbuPerHour * hoursPerDay * daysPerMonth * 100) / 100 };
}

export function parseNumberInput(text: string): number {
  return text.trim() === "" ? Number.NaN : Number(text);
}
