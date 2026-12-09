import { useSuspenseQuery } from "@tanstack/react-query";
import { sourcesQuery } from "../api";

export function SourcesFooter() {
  const { data: sources } = useSuspenseQuery(sourcesQuery);
  return (
    <ul className="sources">
      {sources.map((s) => (
        <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a> (retrieved {s.retrieved_at})</li>
      ))}
    </ul>
  );
}
