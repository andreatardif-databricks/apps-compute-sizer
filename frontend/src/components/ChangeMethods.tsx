import { useSuspenseQuery } from "@tanstack/react-query";
import { changeMethodsQuery } from "../api";

export function ChangeMethods() {
  const { data: methods } = useSuspenseQuery(changeMethodsQuery);
  return (
    <table className="methods">
      <thead><tr><th>Method</th><th>How</th><th>Source</th></tr></thead>
      <tbody>
        {methods.map((m) => (
          <tr key={m.method}>
            <td>{m.method}</td>
            <td><code>{m.instructions}</code></td>
            <td><a href={m.source_url} target="_blank" rel="noreferrer">Docs</a></td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
