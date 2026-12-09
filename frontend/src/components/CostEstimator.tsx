import { useSuspenseQuery } from "@tanstack/react-query";
import { useState } from "react";
import { sizesQuery } from "../api";
import { estimateMonthlyDbus, parseNumberInput } from "../estimator";

export function CostEstimator() {
  const { data: sizes } = useSuspenseQuery(sizesQuery);
  const [sizeKey, setSizeKey] = useState(sizes.find((s) => s.is_default)?.size_key ?? sizes[0]?.size_key);
  const [hoursText, setHoursText] = useState("8");
  const [daysText, setDaysText] = useState("22");
  const size = sizes.find((s) => s.size_key === sizeKey);
  const est = estimateMonthlyDbus(size?.dbu_per_hour ?? null, parseNumberInput(hoursText), parseNumberInput(daysText));
  return (
    <form className="estimator" onSubmit={(e) => e.preventDefault()}>
      <label>Size
        <select value={sizeKey} onChange={(e) => setSizeKey(e.target.value)}>
          {sizes.map((s) => <option key={s.size_key} value={s.size_key}>{s.display_name}</option>)}
        </select>
      </label>
      <label>Hours running / day
        <input type="number" min={0} max={24} step={0.5} value={hoursText} onChange={(e) => setHoursText(e.target.value)} />
      </label>
      <label>Days / month
        <input type="number" min={0} max={31} value={daysText} onChange={(e) => setDaysText(e.target.value)} />
      </label>
      <output aria-live="polite">
        {est.ok ? <><strong>{est.monthlyDbus}</strong> DBUs / month <em>(DBUs, not $)</em></> : <span className="error">{est.error}</span>}
      </output>
      <p className="note">Apps accrue DBUs while running. (This demo app is configured with an idle job that stops it after 5 minutes without user activity.)</p>
    </form>
  );
}
