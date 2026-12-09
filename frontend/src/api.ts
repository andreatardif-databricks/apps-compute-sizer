export type ComputeSize = {
  size_key: string; display_name: string; vcpu_max: number | null; memory_gb: number | null;
  dbu_per_hour: number | null; is_default: boolean; regional_availability_note: string | null;
  when_to_use: string | null; sort_order: number; source_url: string;
};
export type DocSource = { url: string; title: string; retrieved_at: string };
export type ChangeMethod = { method: string; instructions: string; sort_order: number; source_url: string };

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error ?? `${path} failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const sizesQuery = {
  queryKey: ["sizes"],
  queryFn: () => getJson<{ sizes: ComputeSize[] }>("/api/sizes").then((d) => d.sizes),
};
export const sourcesQuery = {
  queryKey: ["sources"],
  queryFn: () => getJson<{ sources: DocSource[] }>("/api/sources").then((d) => d.sources),
};
export const changeMethodsQuery = {
  queryKey: ["change-methods"],
  queryFn: () => getJson<{ methods: ChangeMethod[] }>("/api/change-methods").then((d) => d.methods),
};
