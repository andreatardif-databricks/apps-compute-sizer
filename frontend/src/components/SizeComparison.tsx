import { useSuspenseQuery } from "@tanstack/react-query";
import { sizesQuery } from "../api";

const nd = (v: number | null, unit: string) => (v === null ? "Not documented" : `${v} ${unit}`);

export function SizeComparison() {
  const { data: sizes } = useSuspenseQuery(sizesQuery);
  return (
    <div className="cards">
      {sizes.map((s) => (
        <article key={s.size_key} className={`card ${s.is_default ? "card--default" : ""}`}>
          <header>
            <h3>{s.display_name}</h3>
            {s.is_default && <span className="badge">Default</span>}
          </header>
          <dl>
            <dt>CPU</dt><dd>{s.vcpu_max === null ? "Not documented" : `Up to ${s.vcpu_max} vCPUs`}</dd>
            <dt>Memory</dt><dd>{nd(s.memory_gb, "GB")}</dd>
            <dt>Cost</dt><dd>{nd(s.dbu_per_hour, "DBU / hour")}</dd>
            <dt>CLI value</dt><dd><code>{s.size_key}</code></dd>
          </dl>
          <p>{s.when_to_use ?? "Not documented"}</p>
          {s.regional_availability_note && <p className="note">⚠ {s.regional_availability_note}</p>}
          <a href={s.source_url} target="_blank" rel="noreferrer">Source</a>
        </article>
      ))}
    </div>
  );
}
