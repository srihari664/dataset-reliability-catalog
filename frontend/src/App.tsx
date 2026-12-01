import { useEffect, useState } from "react";

type Status = "FRESH" | "STALE" | "UNKNOWN";
type Owner = { id: string; name: string; team: string; email: string };
type Freshness = { status: Status; checked_at: string; updated_at: string | null; threshold_minutes: number; age_minutes: number | null };
type Upstream = { dataset_id: string; job_name: string };
type Dataset = { id: string; name: string; description: string; domain: string; owner: Owner; freshness: Freshness; upstream?: Upstream[] };
type DatasetPage = { items: Dataset[]; total: number; limit: number; offset: number };
const labels: Record<Status, string> = { FRESH: "On schedule", STALE: "Needs attention", UNKNOWN: "No run recorded" };

export default function App() {
  const [page, setPage] = useState<DatasetPage | null>(null);
  const [search, setSearch] = useState("");
  const [freshness, setFreshness] = useState("ALL");
  const [offset, setOffset] = useState(0);
  const [selected, setSelected] = useState<Dataset | null>(null);
  const [error, setError] = useState("");
  const limit = 10;

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
    if (search.trim()) params.set("search", search.trim());
    if (freshness !== "ALL") params.set("freshness", freshness);
    fetch(`/api/v1/datasets?${params}`, { signal: controller.signal })
      .then(async (response) => { if (!response.ok) throw new Error(`Catalog request failed (${response.status})`); return (await response.json()) as DatasetPage; })
      .then((result) => { setPage(result); setError(""); })
      .catch((cause: unknown) => { if (cause instanceof DOMException && cause.name === "AbortError") return; setError(cause instanceof Error ? cause.message : "Unable to load catalog"); });
    return () => controller.abort();
  }, [search, freshness, offset]);

  async function showDetails(id: string) {
    setError("");
    try {
      const response = await fetch(`/api/v1/datasets/${encodeURIComponent(id)}`);
      if (!response.ok) throw new Error(`Dataset detail request failed (${response.status})`);
      setSelected((await response.json()) as Dataset);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load details"); }
  }

  const totalPages = page ? Math.max(1, Math.ceil(page.total / limit)) : 1;
  const currentPage = Math.floor(offset / limit) + 1;
  return <main className="shell">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">F</span>fieldnotes<span className="brand-period">.</span></a><span className="environment"><i className="live-dot"/>Synthetic workspace</span></header>
    <section className="hero" id="top"><div className="hero-copy"><p className="eyebrow">DATA PLATFORM / CATALOG</p><h1>Know what’s fresh.<br/><span>And who owns it.</span></h1><p className="hero-description">A clear view of your data landscape, from the people behind it to the jobs that keep it moving.</p></div><div className="hero-art" aria-hidden="true"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="art-core">data<i>✳</i></div><span className="art-node node-a">01</span><span className="art-node node-b">02</span><span className="art-node node-c">03</span></div><div className="hero-index"><span>01 — 03</span><span>YOUR DATA, IN CONTEXT</span></div></section>
    <section className="catalog-section" aria-labelledby="catalog-heading"><div className="section-heading"><div><p className="eyebrow">THE COLLECTION</p><h2 id="catalog-heading">Dataset catalog <span className="count">{page ? String(page.total).padStart(2, "0") : "—"}</span></h2></div><p className="section-note">Lineage, ownership, and freshness<br/>in one place.</p></div>
      <div className="toolbar"><label className="search-box"><span aria-hidden="true">⌕</span><input aria-label="Search datasets" placeholder="Search datasets, domains..." value={search} onChange={(e) => { setSearch(e.target.value); setOffset(0); }}/></label><label className="filter-box"><span>FRESHNESS</span><select aria-label="Filter by freshness" value={freshness} onChange={(e) => { setFreshness(e.target.value); setOffset(0); }}><option value="ALL">All statuses</option><option value="FRESH">On schedule</option><option value="STALE">Needs attention</option><option value="UNKNOWN">No run recorded</option></select></label></div>
      {error && <div className="notice" role="alert">{error}</div>}<div className="dataset-list">{page?.items.map((dataset, index) => <button className="dataset-row" key={dataset.id} onClick={() => void showDetails(dataset.id)}><span className="row-number">{String(offset + index + 1).padStart(2, "0")}</span><span className="dataset-main"><span className="dataset-name">{dataset.name}</span><span className="dataset-description">{dataset.description}</span></span><span className="domain-tag">{dataset.domain}</span><span className="owner-cell"><span className="owner-avatar">{dataset.owner.name[0]}</span><span><b>{dataset.owner.name}</b><small>{dataset.owner.team}</small></span></span><span className={`status status-${dataset.freshness.status.toLowerCase()}`}><i/>{labels[dataset.freshness.status]}</span><span className="row-arrow" aria-hidden="true">↗</span></button>)}{page?.items.length === 0 && <p className="empty-state">No datasets match those filters.</p>}{!page && !error && <p className="empty-state">Loading catalog…</p>}</div>
      <div className="pagination"><span>Showing {page?.items.length ?? 0} of {page?.total ?? 0} datasets</span><div><button aria-label="Previous page" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - limit))}>←</button><span>Page {currentPage} / {totalPages}</span><button aria-label="Next page" disabled={!page || offset + limit >= page.total} onClick={() => setOffset(offset + limit)}>→</button></div></div>
    </section><footer><span>FIELDNOTES CATALOG / DEMO ENVIRONMENT</span><span>BUILT FOR CLARITY <i>✳</i></span></footer>
    {selected && <div className="modal-backdrop" role="presentation" onClick={() => setSelected(null)}><section className="detail-panel" role="dialog" aria-modal="true" aria-labelledby="detail-title" onClick={(e) => e.stopPropagation()}><button className="close-button" onClick={() => setSelected(null)} aria-label="Close details">×</button><p className="eyebrow">DATASET PROFILE / {selected.domain.toUpperCase()}</p><h2 id="detail-title">{selected.name}</h2><p>{selected.description}</p><div className="detail-block"><span>OWNER</span><strong>{selected.owner.name}</strong><small>{selected.owner.team} · {selected.owner.email}</small></div><div className="detail-block"><span>FRESHNESS</span><strong className={`status-text-${selected.freshness.status.toLowerCase()}`}>{labels[selected.freshness.status]}</strong><small>{selected.freshness.updated_at ? `Last updated ${new Date(selected.freshness.updated_at).toLocaleString()}` : "No successful update timestamp has been recorded."} · Threshold {selected.freshness.threshold_minutes} min</small></div><div className="detail-block"><span>UPSTREAM / PRODUCING JOB</span>{selected.upstream?.length ? selected.upstream.map((item) => <p className="lineage-item" key={`${item.dataset_id}-${item.job_name}`}><code>{item.dataset_id}</code><span>→</span><code>{item.job_name}()</code></p>) : <small>No upstream references recorded.</small>}</div></section></div>}
  </main>;
}
