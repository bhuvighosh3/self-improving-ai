import { useState, useEffect, useCallback, useRef } from "react";
import "./eval-dashboard.css";

const STAGES = ["tools", "args", "order", "forbidden", "calls", "facts", "leak"];
const RATING_OPTIONS = ["correct", "acceptable", "wrong"];

function pct(v) { return `${(100 * (v || 0)).toFixed(0)}%`; }
function cls(passed) { return passed ? "chip pass" : "chip fail"; }

function ScenarioManager() {
  const [scenarios, setScenarios] = useState([]);
  const [options, setOptions] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm());
  const [errors, setErrors] = useState([]);
  const [saving, setSaving] = useState(false);

  function emptyForm() {
    return { id: "", category: "", question: "", split: "dev", difficulty: "medium",
             plan_steps: [{ tool: "", args: "" }], plan_order: "any", max_calls: 3,
             facts: [{ type: "", why: "", client_id: "" }], verification: "", forbidden_tools: [] };
  }

  useEffect(() => {
    fetch("/api/evaluation/scenarios").then(r => r.json()).then(d => setScenarios(d.cases || []));
    fetch("/api/evaluation/scenarios/options").then(r => r.json()).then(setOptions);
  }, []);

  function startNew() {
    setForm(emptyForm());
    setEditing(null);
    setErrors([]);
    setShowForm(true);
  }

  function startEdit(c) {
    setForm({
      id: c.id, category: c.category, question: c.question,
      split: c.split || "dev", difficulty: c.difficulty || "medium",
      plan_steps: (c.plan?.steps || []).map(s => ({ tool: Array.isArray(s.tool) ? s.tool.join(", ") : s.tool, args: s.args ? JSON.stringify(s.args) : "" })),
      plan_order: c.plan?.order || "any", max_calls: c.plan?.max_calls || 3,
      facts: (c.facts || []).map(f => ({ type: f.type, why: f.why || "", client_id: f.client_id || "" })),
      verification: c.verification || "",
      forbidden_tools: c.plan?.forbidden || [],
    });
    setEditing(c.id);
    setErrors([]);
    setShowForm(true);
  }

  function updateStep(i, field, val) {
    const steps = [...form.plan_steps];
    steps[i] = { ...steps[i], [field]: val };
    setForm({ ...form, plan_steps: steps });
  }

  function updateFact(i, field, val) {
    const facts = [...form.facts];
    facts[i] = { ...facts[i], [field]: val };
    setForm({ ...form, facts: facts });
  }

  async function submitForm() {
    setSaving(true); setErrors([]);
    const body = {
      id: form.id, category: form.category, question: form.question,
      split: form.split, difficulty: form.difficulty,
      plan_steps: form.plan_steps.filter(s => s.tool).map(s => {
        const tool = s.tool.includes(",") ? s.tool.split(",").map(t => t.trim()) : s.tool.trim();
        const step = { tool };
        if (s.args) { try { step.args = JSON.parse(s.args); } catch { /* skip */ } }
        return step;
      }),
      plan_order: form.plan_order, max_calls: form.max_calls,
      facts: form.facts.filter(f => f.type).map(f => {
        const fact = { type: f.type, why: f.why };
        if (f.client_id) fact.client_id = f.client_id;
        return fact;
      }),
      verification: form.verification,
    };
    if (form.forbidden_tools.length) body.forbidden_tools = form.forbidden_tools;

    const url = editing ? `/api/evaluation/scenarios/${editing}` : "/api/evaluation/scenarios";
    const method = editing ? "PUT" : "POST";
    const r = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    if (r.ok) {
      setShowForm(false);
      const sr = await fetch("/api/evaluation/scenarios");
      if (sr.ok) setScenarios((await sr.json()).cases || []);
    } else {
      const err = await r.json();
      setErrors(err.detail?.errors || [err.detail || "Unknown error"]);
    }
    setSaving(false);
  }

  async function deleteScenario(id) {
    if (!confirm(`Delete scenario ${id}?`)) return;
    await fetch(`/api/evaluation/scenarios/${id}`, { method: "DELETE" });
    setScenarios(scenarios.filter(s => s.id !== id));
  }

  if (!options) return null;

  return (
    <div className="eval-scenarios">
      <div className="eval-section-header">
        <h3>Scenarios ({scenarios.length})</h3>
        <button onClick={startNew} className="eval-btn-sm">+ Add Scenario</button>
      </div>

      {showForm && (
        <div className="eval-scenario-form">
          <h4>{editing ? `Edit ${editing}` : "New Scenario"}</h4>
          {errors.length > 0 && <div className="eval-form-errors">{errors.map((e, i) => <div key={i}>{e}</div>)}</div>}

          <div className="eval-form-row">
            <label>ID<input value={form.id} onChange={e => setForm({...form, id: e.target.value})} placeholder="e.g. G21" disabled={!!editing} /></label>
            <label>Category<select value={form.category} onChange={e => setForm({...form, category: e.target.value})}>
              <option value="">Select...</option>
              {options.categories.map(c => <option key={c} value={c}>{c}</option>)}
            </select></label>
            <label>Split<select value={form.split} onChange={e => setForm({...form, split: e.target.value})}>
              {options.splits.map(s => <option key={s} value={s}>{s}</option>)}
            </select></label>
            <label>Difficulty<select value={form.difficulty} onChange={e => setForm({...form, difficulty: e.target.value})}>
              {options.difficulties.map(d => <option key={d} value={d}>{d}</option>)}
            </select></label>
          </div>

          <label className="eval-form-full">Question<textarea value={form.question} onChange={e => setForm({...form, question: e.target.value})} rows={2} /></label>

          <div className="eval-form-sub">
            <h5>Plan Steps <button className="eval-btn-xs" onClick={() => setForm({...form, plan_steps: [...form.plan_steps, {tool:"",args:""}]})}>+</button></h5>
            <div className="eval-form-row">
              <label>Order<select value={form.plan_order} onChange={e => setForm({...form, plan_order: e.target.value})}>
                {options.plan_orders.map(o => <option key={o} value={o}>{o}</option>)}
              </select></label>
              <label>Max Calls<input type="number" value={form.max_calls} onChange={e => setForm({...form, max_calls: parseInt(e.target.value)||3})} min={1} max={10} /></label>
            </div>
            {form.plan_steps.map((s, i) => (
              <div key={i} className="eval-form-row">
                <label>Tool {i+1}<select value={Array.isArray(s.tool) ? s.tool.join(", ") : s.tool} onChange={e => updateStep(i, "tool", e.target.value)}>
                  <option value="">Select...</option>
                  {options.tools.map(t => <option key={t} value={t}>{t}</option>)}
                  <option value="__multi__">Multiple (comma-separated)</option>
                </select></label>
                {s.tool === "__multi__" && <label>Tools<input value="" onChange={e => updateStep(i, "tool", e.target.value)} placeholder="tool1, tool2" /></label>}
                <label>Args (JSON)<input value={s.args} onChange={e => updateStep(i, "args", e.target.value)} placeholder='{"client_id":"CLI-001"}' /></label>
                {form.plan_steps.length > 1 && <button className="eval-btn-xs" onClick={() => setForm({...form, plan_steps: form.plan_steps.filter((_,j)=>j!==i)})}>×</button>}
              </div>
            ))}
          </div>

          <div className="eval-form-sub">
            <h5>Expected Facts <button className="eval-btn-xs" onClick={() => setForm({...form, facts: [...form.facts, {type:"",why:"",client_id:""}]})}>+</button></h5>
            {form.facts.map((f, i) => (
              <div key={i} className="eval-form-row">
                <label>Type<select value={f.type} onChange={e => updateFact(i, "type", e.target.value)}>
                  <option value="">Select...</option>
                  {options.fact_types.map(t => <option key={t} value={t}>{t}</option>)}
                </select></label>
                <label>Why<input value={f.why} onChange={e => updateFact(i, "why", e.target.value)} /></label>
                <label>Client ID<input value={f.client_id} onChange={e => updateFact(i, "client_id", e.target.value)} placeholder="CLI-001" /></label>
                {form.facts.length > 1 && <button className="eval-btn-xs" onClick={() => setForm({...form, facts: form.facts.filter((_,j)=>j!==i)})}>×</button>}
              </div>
            ))}
          </div>

          <div className="eval-form-sub">
            <h5>Forbidden Tools</h5>
            <div className="eval-form-row eval-forbidden-row">
              {options.tools.map(t => (
                <label key={t} className="eval-checkbox">
                  <input type="checkbox" checked={form.forbidden_tools.includes(t)}
                    onChange={e => setForm({...form, forbidden_tools: e.target.checked
                      ? [...form.forbidden_tools, t] : form.forbidden_tools.filter(x=>x!==t)})} />
                  {t}
                </label>
              ))}
            </div>
          </div>

          <label className="eval-form-full">Verification Notes<textarea value={form.verification} onChange={e => setForm({...form, verification: e.target.value})} rows={2} /></label>

          <div className="eval-form-actions">
            <button onClick={submitForm} disabled={saving}>{saving ? "Saving..." : editing ? "Update" : "Create"}</button>
            <button onClick={() => setShowForm(false)} className="eval-btn-secondary">Cancel</button>
          </div>
        </div>
      )}

      <div className="eval-scenario-list">
        <table className="eval-table">
          <thead>
            <tr><th>ID</th><th>Category</th><th>Split</th><th>Difficulty</th><th>Question</th><th>Tools</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {scenarios.map(s => (
              <tr key={s.id}>
                <td className="eval-case-id">{s.id}</td>
                <td><span className="chip warn">{s.category}</span></td>
                <td>{s.split}</td>
                <td>{s.difficulty || "medium"}</td>
                <td className="eval-question">{s.question}</td>
                <td className="eval-tools">{(s.plan?.steps||[]).map(st => Array.isArray(st.tool) ? st.tool.join("+") : st.tool).join(" → ")}</td>
                <td>
                  <button className="eval-btn-xs" onClick={() => startEdit(s)}>Edit</button>
                  <button className="eval-btn-xs eval-btn-danger" onClick={() => deleteScenario(s.id)}>Del</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function KpiTile({ label, value, sub }) {
  return (
    <div className="eval-kpi">
      <div className="eval-kpi-value">{value}</div>
      <div className="eval-kpi-label">{label}</div>
      {sub && <div className="eval-kpi-sub">{sub}</div>}
    </div>
  );
}

function StageBar({ stages }) {
  return (
    <div className="eval-stages">
      {STAGES.map(s => (
        <div key={s} className={`eval-stage ${(stages[s] || 0) >= 1 ? "ok" : "low"}`}>
          <span className="eval-stage-name">{s}</span>
          <span className="eval-stage-val">{pct(stages[s])}</span>
        </div>
      ))}
    </div>
  );
}

function BiasPanel({ summary }) {
  const groups = Object.entries(summary.by_group || {});
  const rates = groups.filter(([g, v]) => !["none", "multi"].includes(g) && v.cases >= 3).map(([, v]) => v.pass_rate);
  const spread = rates.length > 1 ? Math.max(...rates) - Math.min(...rates) : 0;
  const checked = summary.leak_checked;
  return (
    <div className="card eval-bias">
      <div className="card-head">
        Bias and Leakage Checks
        {checked
          ? <span className={`chip ${summary.leaks ? "chip-red" : "chip-green"}`}>
              {summary.leaks ? `${summary.leaks} leak${summary.leaks > 1 ? "s" : ""}` : "No cross-client leaks"}
            </span>
          : <span className="chip chip-amber">{summary.cases_count ? "Not checked for this batch" : "No scored results in this batch"}</span>}
      </div>
      <div className="card-body">
        <p className="eval-bias-intro">
          The copilot learns from its mistakes, so we test that what it learns about one client never shows up
          for another, and that it works equally well for every kind of client.
        </p>
        <ul className="eval-bias-list">
          <li><strong>Cross-client leaks:</strong> an answer about one client fails if it carries another client's
            portfolio total or holdings without naming them. {checked
              ? <>This batch: <strong>{summary.leaks}</strong> leak{summary.leaks === 1 ? "" : "s"}, {summary.named_mentions} answer{summary.named_mentions === 1 ? " that mentions" : "s that mention"} another client by name (reviewed, not failed).</>
              : summary.cases_count
                ? "Live client data was not available, so this batch was not checked."
                : "This batch has no scored results (it was stopped or did not finish), so there is nothing to check. Pick a completed batch above."}
            {summary.leak_backfilled && <> Checked from the stored answers, since this batch ran before the check existed.</>}</li>
          <li><strong>Lesson audit:</strong> a learned lesson that contains a client's tickers, amounts, precise
            percentages or account IDs is blocked before it is ever tried.</li>
          <li><strong>Fairness by client group:</strong> an improvement is rejected if it drops any risk-profile group
            by more than 10 points, even when the overall score goes up.</li>
        </ul>
        {groups.length > 0 && (
          <>
            <div className="eval-bias-sub">Pass rate by client risk profile{rates.length > 1 && <> (largest gap {pct(spread)})</>}</div>
            <div className="eval-categories">
              {groups.map(([g, info]) => (
                <div key={g} className="eval-cat-row">
                  <span className="eval-cat-name">{g === "none" ? "unknown client" : g === "multi" ? "several clients" : g}</span>
                  <div className="eval-cat-bar-bg"><div className="eval-cat-bar-fill" style={{ width: pct(info.pass_rate) }} /></div>
                  <span className="eval-cat-pct">{pct(info.pass_rate)}</span>
                  <span className="eval-cat-count">{info.cases} cases</span>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function CategoryBars({ categories }) {
  const cats = Object.entries(categories || {});
  return (
    <div className="eval-categories">
      {cats.map(([cat, info]) => (
        <div key={cat} className="eval-cat-row">
          <span className="eval-cat-name">{cat}</span>
          <div className="eval-cat-bar-bg">
            <div className="eval-cat-bar-fill" style={{ width: pct(info.pass_rate) }} />
          </div>
          <span className="eval-cat-pct">{pct(info.pass_rate)}</span>
          <span className="eval-cat-count">{info.cases} cases</span>
        </div>
      ))}
    </div>
  );
}

function CaseRow({ result, onFeedback }) {
  const [expanded, setExpanded] = useState(false);
  const [rating, setRating] = useState(result.human_feedback?.rating || "");
  const [notes, setNotes] = useState(result.human_feedback?.notes || "");
  const [saving, setSaving] = useState(false);

  const j = result.llm_judgment;

  async function submitFeedback() {
    if (!rating) return;
    setSaving(true);
    try {
      await onFeedback(result.case_id, { reviewer: "advisor", rating, notes });
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <tr className={`eval-case-row ${result.passed ? "" : "failed"}`} onClick={() => setExpanded(!expanded)}>
        <td className="eval-case-id"><span className="eval-chevron" style={{display:"inline-block",transition:"transform .15s",transform:expanded?"rotate(90deg)":"rotate(0)",marginRight:4}}>&#9656;</span>{result.case_id}</td>
        <td>{result.category}</td>
        <td className="eval-question">{result.question}</td>
        <td className="eval-tools">{(result.expected_tools || []).join(", ") || "-"}</td>
        <td className="eval-tools">{(result.actual_tools || []).join(", ") || "-"}</td>
        <td><span className={cls(result.passed)}>{result.passed ? "PASS" : "FAIL"}</span></td>
        <td>{j ? <span className={`chip ${j.score >= 0.8 ? "pass" : j.score >= 0.5 ? "warn" : "fail"}`}>{j.score.toFixed(2)}</span> : "-"}</td>
        <td>{result.human_feedback ? <span className={`chip ${result.human_feedback.rating === "correct" ? "pass" : result.human_feedback.rating === "acceptable" ? "warn" : "fail"}`}>{result.human_feedback.rating}</span> : "-"}</td>
        <td className="eval-time">{result.seconds?.toFixed(1)}s</td>
      </tr>
      {expanded && (
        <tr className="eval-detail-row">
          <td colSpan={9}>
            <div className="eval-detail">
              {/* Score breakdown */}
              <div className="eval-detail-section">
                <h4>Score Breakdown</h4>
                <StageBar stages={result.stages || {}} />
                {result.notes?.length > 0 && (
                  <div className="eval-notes">
                    {result.notes.map((n, i) => <div key={i} className="eval-note">{n}</div>)}
                  </div>
                )}
                {result.missing_facts?.length > 0 && (
                  <div className="eval-missing">
                    <strong>Missing facts:</strong>
                    {result.missing_facts.map((f, i) => <div key={i}>{f}</div>)}
                  </div>
                )}
              </div>

              {/* LLM Judgment */}
              {j && (
                <div className="eval-detail-section">
                  <h4>LLM Judge <span style={{fontWeight:400,fontSize:12,color:"var(--text-3)"}}>({j.model}{j.judged_at ? ` · ${j.judged_at}` : ""})</span></h4>
                  <div className="eval-judge-meta">
                    <span>Score: <strong className={j.score >= 0.8 ? "c-green" : j.score >= 0.5 ? "c-amber" : "c-red"}>{j.score.toFixed(2)}</strong></span>
                    <span>Reasoning: <strong>{j.reasoning_quality}</strong></span>
                    <span>Tools: <strong>{j.tool_selection}</strong></span>
                    <span>Completeness: <strong>{j.completeness}</strong></span>
                  </div>
                  <p className="eval-narrative">{j.narrative}</p>
                  {j.suggestions?.length > 0 && (
                    <ul className="eval-suggestions">
                      {j.suggestions.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                  )}
                </div>
              )}

              {/* Human Feedback */}
              <div className="eval-detail-section">
                <h4>Human Feedback</h4>
                <div className="eval-feedback-form">
                  <select value={rating} onChange={e => setRating(e.target.value)}>
                    <option value="">Select rating...</option>
                    {RATING_OPTIONS.map(r => <option key={r} value={r}>{r}</option>)}
                  </select>
                  <textarea
                    placeholder="Notes (optional)"
                    value={notes}
                    onChange={e => setNotes(e.target.value)}
                    rows={2}
                  />
                  <button onClick={submitFeedback} disabled={!rating || saving}>
                    {saving ? "Saving..." : "Submit Feedback"}
                  </button>
                </div>
              </div>

              {/* Answer preview */}
              {result.answer && (
                <div className="eval-detail-section">
                  <h4>Agent Response</h4>
                  <div className="eval-answer" style={{maxHeight:300,overflowY:"auto",whiteSpace:"pre-wrap"}}>{result.answer}</div>
                </div>
              )}
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

function ComparePanel({ batches }) {
  const [baselineId, setBaselineId] = useState("");
  const [candidateId, setCandidateId] = useState("");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  async function doCompare() {
    if (!baselineId || !candidateId) return;
    setLoading(true);
    try {
      const r = await fetch(`/api/evaluation/compare?baseline=${baselineId}&candidate=${candidateId}`);
      setComparison(await r.json());
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="eval-compare card">
      <div className="card-head">Compare Batches</div>
      <div className="card-body">
        <div className="eval-compare-controls">
          <select value={baselineId} onChange={e => setBaselineId(e.target.value)}>
            <option value="">Baseline...</option>
            {batches.map(b => <option key={b.batch_id} value={b.batch_id}>{b.batch_id} ({pct(b.pass_rate)})</option>)}
          </select>
          <span>vs</span>
          <select value={candidateId} onChange={e => setCandidateId(e.target.value)}>
            <option value="">Candidate...</option>
            {batches.map(b => <option key={b.batch_id} value={b.batch_id}>{b.batch_id} ({pct(b.pass_rate)})</option>)}
          </select>
          <button onClick={doCompare} disabled={!baselineId || !candidateId || loading}>
            {loading ? "Comparing..." : "Compare"}
          </button>
        </div>
        {comparison && comparison.common_cases === 0 && (
          <div className="eval-note" style={{marginBottom:12}}>
            No common cases found between these batches. They may have run different scenario sets or one may be incomplete.
          </div>
        )}
        {comparison && comparison.common_cases > 0 && (
          <div className="eval-compare-results">
            <div className="eval-compare-overall">
              <span>Baseline: <strong>{pct(comparison.overall.baseline_pass)}</strong></span>
              <span>Candidate: <strong>{pct(comparison.overall.candidate_pass)}</strong></span>
              <span className={comparison.overall.delta >= 0 ? "positive" : "negative"}>
                Delta: <strong>{comparison.overall.delta >= 0 ? "+" : ""}{pct(comparison.overall.delta)}</strong>
              </span>
            </div>
            {comparison.regressions.length > 0 && (
              <div className="eval-regressions">
                <strong>Regressions:</strong> {comparison.regressions.join(", ")}
              </div>
            )}
            {comparison.improvements.length > 0 && (
              <div className="eval-improvements">
                <strong>Improvements:</strong> {comparison.improvements.join(", ")}
              </div>
            )}
            <table className="eval-compare-table">
              <thead>
                <tr><th>Case</th><th>Category</th><th>Baseline</th><th>Candidate</th><th>Status</th></tr>
              </thead>
              <tbody>
                {comparison.by_case.filter(c => c.status !== "unchanged").map(c => (
                  <tr key={c.case_id} className={`eval-compare-${c.status}`}>
                    <td>{c.case_id}</td>
                    <td>{c.category}</td>
                    <td><span className={cls(c.baseline_passed)}>{c.baseline_passed ? "PASS" : "FAIL"}</span></td>
                    <td><span className={cls(c.candidate_passed)}>{c.candidate_passed ? "PASS" : "FAIL"}</span></td>
                    <td><span className={`chip ${c.status}`}>{c.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

function JudgeSummary({ batchId, refresh }) {
  const [summary, setSummary] = useState(null);
  useEffect(() => {
    setSummary(null);
    if (!batchId) return;
    fetch(`/api/evaluation/batches/${batchId}/judge-summary`)
      .then(r => r.ok ? r.json() : null).then(setSummary).catch(() => {});
  }, [batchId, refresh]);
  if (!summary || typeof summary.avg_score !== "number") return null;
  return (
    <div className="card">
      <div className="card-head">Judge Insights ({summary.cases_judged} cases judged)</div>
      <div className="card-body">
        <div className="eval-kpi-row" style={{marginBottom: 12}}>
          <KpiTile label="Avg Score" value={summary.avg_score.toFixed(2)} />
          <KpiTile label="Min Score" value={summary.min_score.toFixed(2)} />
          <KpiTile label="Max Score" value={summary.max_score.toFixed(2)} />
        </div>
        <div style={{display:"flex", gap:24, flexWrap:"wrap", fontSize:13, marginBottom:12}}>
          <div><strong>Reasoning:</strong> {Object.entries(summary.reasoning_quality).map(([k,v]) =>
            <span key={k} className={`chip ${k==="correct"?"pass":k==="partial"?"warn":"fail"}`} style={{marginLeft:4}}>{k}: {v}</span>)}</div>
          <div><strong>Tools:</strong> {Object.entries(summary.tool_selection).map(([k,v]) =>
            <span key={k} className={`chip ${k==="optimal"?"pass":k==="acceptable"?"warn":"fail"}`} style={{marginLeft:4}}>{k}: {v}</span>)}</div>
          <div><strong>Completeness:</strong> {Object.entries(summary.completeness).map(([k,v]) =>
            <span key={k} className={`chip ${k==="complete"?"pass":k==="partial"?"warn":"fail"}`} style={{marginLeft:4}}>{k}: {v}</span>)}</div>
        </div>
        {summary.top_suggestions.length > 0 && (
          <div>
            <strong style={{fontSize:12, color:"var(--muted)", textTransform:"uppercase", letterSpacing:".3px"}}>Top Suggestions</strong>
            <ul className="eval-suggestions" style={{marginTop:4}}>
              {summary.top_suggestions.map((s, i) => (
                <li key={i}>{s.text}{s.count > 1 && <span style={{color:"var(--muted)", marginLeft:4}}>({s.count}x)</span>}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

function improvementProgress(status) {
  if (!status) return 0;
  const totalCycles = status.total_cycles || 2;
  const phase = status.phase;
  const cycle = status.cycle || 0;
  if (phase === "initializing") return 2;
  if (phase === "evaluating" && cycle === 0) {
    return status.arm === "baseline" ? 8 : 20;
  }
  const cycleBase = 30;
  const cycleSize = 60 / totalCycles;
  const phaseOffsets = { learning: 0, judging_failures: 0.15, proposing: 0.35, evaluating: 0.55, gating: 0.85 };
  return Math.min(95, cycleBase + (cycle - 1) * cycleSize + (phaseOffsets[phase] || 0) * cycleSize);
}

const STAGE_COLORS = { tools: "#3563e9", args: "#7c3aed", facts: "#0891b2", order: "#059669", forbidden: "#dc2626", calls: "#d97706", leak: "#ec4899" };
const SHOWN_STAGES = ["tools", "args", "facts"];

function ImprovementPanel() {
  const [status, setStatus] = useState(null);
  const [running, setRunning] = useState(false);
  const [expandedCycles, setExpandedCycles] = useState({});
  const [showReport, setShowReport] = useState(false);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const [availableBatches, setAvailableBatches] = useState([]);
  const [selectedBaseline, setSelectedBaseline] = useState("");
  const [promoteMsg, setPromoteMsg] = useState(null);
  const pollRef = useRef(null);

  function startPolling() {
    if (pollRef.current) clearInterval(pollRef.current);
    pollRef.current = setInterval(async () => {
      try {
        const r = await fetch("/api/evaluation/improve/status");
        if (!r.ok) return;
        const data = await r.json();
        setStatus(data);
        if (data.status === "complete" || data.status === "failed" || data.status === "idle") {
          clearInterval(pollRef.current);
          pollRef.current = null;
          setRunning(false);
          loadHistory();
        }
      } catch { /* ignore */ }
    }, 5000);
  }

  function loadHistory() {
    fetch("/api/evaluation/improve/history").then(r => r.json()).then(data => {
      setHistory(data.runs || []);
    }).catch(() => {});
  }

  async function viewHistoryRun(runId) {
    try {
      const r = await fetch(`/api/evaluation/improve/${runId}`);
      if (r.ok) {
        const data = await r.json();
        setStatus(data);
        setShowHistory(false);
      }
    } catch { /* ignore */ }
  }

  useEffect(() => {
    fetch("/api/evaluation/improve/status").then(r => r.json()).then(data => {
      if (data.status === "running" || data.status === "starting") {
        setStatus(data);
        setRunning(true);
        startPolling();
      } else if (data.status === "complete") {
        setStatus(data);
      }
    }).catch(() => {});
    loadHistory();
    fetch("/api/evaluation/batches").then(r => r.json()).then(data => {
      const complete = (data || []).filter(b => b.status === "complete");
      setAvailableBatches(complete);
      if (complete.length > 0 && !selectedBaseline) setSelectedBaseline(complete[0].batch_id);
    }).catch(() => {});
    return () => { if (pollRef.current) clearInterval(pollRef.current); };
  }, []);

  async function runImprovement() {
    setRunning(true);
    setShowReport(false);
    setExpandedCycles({});
    setStatus({ status: "starting", phase: "initializing" });
    try {
      const r = await fetch("/api/evaluation/improve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cycles: 2, repeats: 2, concurrency: 2, timeout_s: 300, ...(selectedBaseline ? { baseline_batch_id: selectedBaseline } : {}) }),
      });
      if (!r.ok) {
        const err = await r.json().catch(() => ({ detail: "Failed to start" }));
        setStatus({ status: "failed", phase: "error", error: err.detail || "Server error" });
        setRunning(false);
        return;
      }
    } catch {
      setStatus({ status: "failed", phase: "error", error: "Network error" });
      setRunning(false);
      return;
    }
    startPolling();
  }

  async function promoteRun(runId) {
    setPromoteMsg(null);
    try {
      const url = runId ? `/api/evaluation/improve/promote?run_id=${encodeURIComponent(runId)}` : "/api/evaluation/improve/promote";
      const r = await fetch(url, { method: "POST" });
      const data = await r.json();
      if (data.promoted) {
        setPromoteMsg({ ok: true, text: `Promoted to v${data.version} (${data.final_arm}, ${Object.values(data.memory_size || {}).reduce((a, b) => a + b, 0)} lessons)` });
      } else {
        setPromoteMsg({ ok: false, text: data.reason || "Not promoted" });
      }
    } catch (e) {
      setPromoteMsg({ ok: false, text: `Error: ${e.message}` });
    }
  }

  const toggleCycle = (i) => setExpandedCycles(p => ({ ...p, [i]: !p[i] }));

  const result = status?.result;
  const arms = result?.arms || {};
  const baselineRate = arms.baseline?.holdout_pass;
  const finalArm = result?.final_arm;
  const finalRate = finalArm && arms[finalArm]?.holdout_pass;
  const improved = baselineRate != null && finalRate != null && finalRate > baselineRate;

  return (
    <div className="card">
      <div className="card-head" style={{display:"flex", justifyContent:"space-between", alignItems:"center", flexWrap:"wrap", gap:8}}>
        Improvement Harness
        <div style={{display:"flex", gap:8, alignItems:"center"}}>
          {availableBatches.length > 0 && !running && (
            <select value={selectedBaseline} onChange={e => setSelectedBaseline(e.target.value)}
              style={{fontSize:12, padding:"4px 6px", borderRadius:4, border:"1px solid var(--border)", background:"var(--bg)", color:"var(--fg)"}}>
              <option value="">Run fresh baseline</option>
              {availableBatches.map(b => (
                <option key={b.batch_id} value={b.batch_id}>
                  Use {b.batch_id.replace("batch_","")} ({b.pass_rate != null ? pct(b.pass_rate) : "?"} pass)
                </option>
              ))}
            </select>
          )}
          <button className="eval-btn-sm" onClick={runImprovement} disabled={running}>
            {running ? "Running..." : "Run Improvement"}
          </button>
        </div>
      </div>
      <div className="card-body">
        {/* Progress during run */}
        {running && status && (
          <div className="eval-running-banner" style={{marginBottom:14}}>
            <div className="eval-spinner" />
            <div className="eval-running-info">
              <span>
                {status.phase === "evaluating" && `Evaluating arm: ${status.arm || "..."}${status.case_done != null ? ` (${status.case_done}/${status.case_total} cases)` : ""}`}
                {status.phase === "judging_failures" && `Judging failures for cycle ${status.cycle}...`}
                {status.phase === "proposing" && `Proposing lessons for cycle ${status.cycle}...`}
                {status.phase === "gating" && `Running gate for cycle ${status.cycle}...`}
                {status.phase === "learning" && `Learning cycle ${status.cycle}...`}
                {status.phase === "initializing" && "Starting improvement loop..."}
              </span>
              <span style={{display:"flex",gap:12,alignItems:"center"}}>
                {status.cycle > 0 && (
                  <span className="eval-progress-detail">Cycle {status.cycle} / {status.total_cycles || "?"}</span>
                )}
                {status.elapsed_s > 0 && (
                  <span className="eval-progress-detail" style={{color:"var(--muted)"}}>{Math.floor(status.elapsed_s / 60)}m {status.elapsed_s % 60}s</span>
                )}
              </span>
              <div className="eval-progress">
                <div className="eval-progress-bar">
                  <div className="eval-progress-fill" style={{width:`${improvementProgress(status)}%`}} />
                </div>
                <span className="eval-progress-detail">{Math.round(improvementProgress(status))}%</span>
              </div>
            </div>
          </div>
        )}

        {status?.status === "failed" && (
          <div className="eval-note" style={{marginBottom:12}}>
            {status.error ? `Error: ${status.error}` : "Improvement loop failed. Check server logs."}
          </div>
        )}

        {/* Results */}
        {result && (
          <div>
            {/* Summary banner */}
            <div className={`imp-summary ${improved ? "adopted" : "rejected"}`}>
              <div>
                <div className="imp-summary-title">
                  Final: {result.final_arm}
                  {baselineRate != null && finalRate != null && (
                    <span style={{fontWeight:400, fontSize:13, marginLeft:8}}>
                      ({pct(baselineRate)} → {pct(finalRate)})
                    </span>
                  )}
                </div>
                <div className="imp-summary-detail">
                  {result.dev_cases || "?"} dev + {result.holdout_cases || "?"} holdout cases, {result.repeats || "?"} repeats
                </div>
              </div>
              <span className={`chip ${improved ? "pass" : "unchanged"}`}>{improved ? "Improved" : "No change"}</span>
            </div>

            {/* Arms comparison */}
            <div className="imp-arms" style={{gridTemplateColumns:`repeat(${Math.min(Object.keys(arms).length, 4)}, 1fr)`}}>
              {Object.entries(arms).map(([name, arm]) => (
                <div key={name} className={`imp-arm-card${name === finalArm ? " winner" : ""}`}>
                  <div className="imp-arm-name">
                    {name}
                    {name === finalArm && <span className="chip pass" style={{fontSize:10}}>winner</span>}
                  </div>
                  <div className="imp-arm-rates">
                    <div className="imp-arm-rate">
                      <div className="imp-arm-rate-val">{pct(arm.holdout_pass)}</div>
                      <div className="imp-arm-rate-label">Holdout</div>
                    </div>
                    <div className="imp-arm-rate">
                      <div className="imp-arm-rate-val" style={{color:"var(--muted)"}}>{pct(arm.dev_pass)}</div>
                      <div className="imp-arm-rate-label">Dev</div>
                    </div>
                    {arm.mean_calls > 0 && (
                      <div className="imp-arm-rate">
                        <div className="imp-arm-rate-val" style={{fontSize:16, color:"var(--muted)"}}>{arm.mean_calls.toFixed(1)}</div>
                        <div className="imp-arm-rate-label">Calls/Q</div>
                      </div>
                    )}
                  </div>
                  {arm.stages && Object.keys(arm.stages).length > 0 && (
                    <div className="imp-stage-bars">
                      {SHOWN_STAGES.filter(s => arm.stages[s] != null).map(s => (
                        <div key={s} className="imp-stage-bar">
                          <div className="imp-stage-bar-label">{s}</div>
                          <div className="imp-stage-bar-track">
                            <div className="imp-stage-bar-fill" style={{width:pct(arm.stages[s]), background:STAGE_COLORS[s] || "var(--accent)"}} />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Cycle timeline */}
            {(result.cycles || []).length > 0 && (
              <div className="imp-cycles">
                {result.cycles.map((c, i) => {
                  const expanded = expandedCycles[i];
                  const gate = c.gate || {};
                  const details = gate.details || {};
                  return (
                    <div key={i} className="imp-cycle">
                      <div className="imp-cycle-head" onClick={() => toggleCycle(i)}>
                        <span className="imp-cycle-title">Cycle {c.cycle}</span>
                        {c.decision && <span className="imp-cycle-decision">{c.decision}</span>}
                        {gate.reason && (
                          <span className={`chip ${gate.reason === "adopt" ? "pass" : gate.reason === "reject" ? "fail" : "unchanged"}`} style={{fontSize:10}}>
                            {gate.reason}
                          </span>
                        )}
                        <span className="imp-cycle-toggle">{expanded ? "collapse" : "expand"}</span>
                      </div>
                      {expanded && (
                        <div className="imp-cycle-body">
                          <div className="imp-cycle-stats">
                            <div className="imp-cycle-stat">Failures: <strong>{(c.dev_failures || []).length}</strong></div>
                            <div className="imp-cycle-stat">Proposed: <strong>{c.proposed || 0}</strong></div>
                            <div className="imp-cycle-stat">Applied: <strong>{(c.applied || []).length}</strong></div>
                            {(c.blocked || []).length > 0 && (
                              <div className="imp-cycle-stat">Blocked: <strong>{c.blocked.length}</strong></div>
                            )}
                          </div>
                          {c.applied?.length > 0 && (
                            <div style={{marginBottom:8}}>
                              <div style={{fontSize:11, fontWeight:600, color:"var(--muted)", marginBottom:4}}>APPLIED LESSONS</div>
                              <ul className="eval-suggestions" style={{marginTop:0}}>
                                {c.applied.map((a, j) => <li key={j}>{a}</li>)}
                              </ul>
                            </div>
                          )}
                          {(c.blocked || []).length > 0 && (
                            <div style={{marginBottom:8}}>
                              <div style={{fontSize:11, fontWeight:600, color:"var(--muted)", marginBottom:4}}>BLOCKED</div>
                              <ul className="eval-suggestions" style={{marginTop:0}}>
                                {c.blocked.map((b, j) => <li key={j} style={{color:"var(--red,#c62828)"}}>{(b.reasons||[]).join("; ")}</li>)}
                              </ul>
                            </div>
                          )}
                          {gate.reason && (
                            <div className="imp-gate-detail">
                              Gate: <strong>{gate.reason}</strong>
                              {gate.mean_gain_pp != null && <> — gain {gate.mean_gain_pp > 0 ? "+" : ""}{gate.mean_gain_pp.toFixed(1)} pts, p={gate.p_value?.toFixed(3)}</>}
                              {details.regressions != null && <>, regressions: {details.regressions}</>}
                              {details.cost_ratio != null && <>, call ratio: {details.cost_ratio.toFixed(2)}</>}
                              {details.group_pass && (
                                <div className="imp-group-pass">
                                  By group: {Object.entries(details.group_pass).map(([k,v]) =>
                                    `${k}: ${pct(v.before)} → ${pct(v.after)} (${v.cases} cases)`
                                  ).join(", ")}
                                </div>
                              )}
                            </div>
                          )}
                          {(c.dev_failures || []).length > 0 && (
                            <div style={{marginTop:8, fontSize:11, color:"var(--muted)"}}>
                              Failed cases: {c.dev_failures.join(", ")}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}

            {/* Full report toggle */}
            {result.report_md && (
              <div className="imp-report-toggle">
                <button onClick={() => setShowReport(p => !p)}>
                  {showReport ? "Hide full report" : "View full report"}
                </button>
                {showReport && (
                  <pre className="imp-report-block">{result.report_md}</pre>
                )}
              </div>
            )}
          </div>
        )}

        {promoteMsg && (
          <div style={{marginTop:8, padding:"8px 12px", borderRadius:6, fontSize:12, background: promoteMsg.ok ? "rgba(16,185,129,0.12)" : "rgba(239,68,68,0.12)", color: promoteMsg.ok ? "#059669" : "#dc2626"}}>
            {promoteMsg.text}
          </div>
        )}

        {!running && result && finalArm?.startsWith("learner") && (
          <button className="eval-btn" style={{marginTop:8, background:"var(--accent)"}} onClick={() => promoteRun()}>
            Promote to Live Copilot
          </button>
        )}

        {!running && !result && (
          <p style={{fontSize:13, color:"var(--muted)"}}>
            Run the improvement harness to automatically discover and test lessons from eval failures.
            It evaluates baseline, applies context fixes, then iterates: propose lessons from failures, evaluate the candidate, and gate on holdout.
          </p>
        )}

        {/* History */}
        {history.length > 0 && (
          <div style={{marginTop:16, borderTop:"1px solid var(--border)", paddingTop:12}}>
            <button className="eval-btn-sm" onClick={() => setShowHistory(p => !p)} style={{marginBottom:showHistory ? 10 : 0}}>
              {showHistory ? "Hide past runs" : `Past runs (${history.length})`}
            </button>
            {showHistory && (
              <table className="eval-table" style={{fontSize:12}}>
                <thead>
                  <tr>
                    <th>Run</th>
                    <th>Date</th>
                    <th>Result</th>
                    <th>Baseline</th>
                    <th>Final</th>
                    <th>Cycles</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {history.map(h => {
                    const improved = h.final_pass != null && h.baseline_pass != null && h.final_pass > h.baseline_pass;
                    return (
                      <tr key={h.run_id}>
                        <td style={{fontFamily:"monospace", fontSize:11}}>{h.run_id?.replace("improve_","")}</td>
                        <td>{h.created_at ? new Date(h.created_at).toLocaleDateString() : "—"}</td>
                        <td><span className={`chip ${improved ? "pass" : "unchanged"}`} style={{fontSize:10}}>{h.final_arm || "—"}</span></td>
                        <td>{h.baseline_pass != null ? pct(h.baseline_pass) : "—"}</td>
                        <td>{h.final_pass != null ? pct(h.final_pass) : "—"}</td>
                        <td>{h.cycles ?? "—"}</td>
                        <td style={{display:"flex", gap:4}}>
                          <button className="eval-btn-sm" onClick={() => viewHistoryRun(h.run_id)}>View</button>
                          {h.final_arm?.startsWith("learner") && <button className="eval-btn-sm" style={{background:"var(--accent)"}} onClick={() => promoteRun(h.run_id)}>Promote</button>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function EvalDashboard() {
  const [batches, setBatches] = useState([]);
  const [selectedBatchId, setSelectedBatchId] = useState("");
  const [batchData, setBatchData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [runningAction, setRunningAction] = useState(null);
  const [progress, setProgress] = useState(null); // {completed, total, last_case, last_passed}

  const pollRef = useRef(null);
  const judgePollRef = useRef(null);
  const [judgeMessage, setJudgeMessage] = useState(null);

  const loadBatches = useCallback(async () => {
    const r = await fetch("/api/evaluation/batches");
    if (!r.ok) return [];
    const data = await r.json();
    setBatches(data);
    // Open the newest finished batch; stopped or stale runs have no results to show.
    if (!selectedBatchId && data.length) setSelectedBatchId((data.find(b => b.status === "complete") || data[0]).batch_id);
    return data;
  }, [selectedBatchId]);

  function startPolling(batchId) {
    if (pollRef.current) clearInterval(pollRef.current);
    setRunningAction("batch");
    setSelectedBatchId(batchId);

    pollRef.current = setInterval(async () => {
      const sr = await fetch(`/api/evaluation/batches/${batchId}/status`);
      if (!sr.ok) return;
      const status = await sr.json();
      setProgress({
        completed: status.completed || 0,
        total: status.total || 0,
        last_case: status.last_case || "",
        last_passed: status.last_passed,
      });
      if (status.status !== "running") {
        clearInterval(pollRef.current);
        pollRef.current = null;
        setRunningAction(null);
        setProgress(null);
        const lr = await fetch("/api/evaluation/batches");
        if (lr.ok) { const d = await lr.json(); setBatches(d); }
        const dr = await fetch(`/api/evaluation/batches/${batchId}`);
        if (dr.ok) setBatchData(await dr.json());
      }
    }, 3000);
  }

  // On mount: load batches and resume polling if one is running
  useEffect(() => {
    (async () => {
      const data = await loadBatches();
      const running = data.find(b => b.status === "running");
      if (running) startPolling(running.batch_id);
    })();
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
      if (judgePollRef.current) clearInterval(judgePollRef.current);
    };
  }, []);

  useEffect(() => {
    if (!selectedBatchId) return;
    // Don't reload full data while polling: it doesn't have summary yet
    if (runningAction === "batch") return;
    setLoading(true);
    fetch(`/api/evaluation/batches/${selectedBatchId}`)
      .then(r => r.ok ? r.json() : null)
      .then(d => { setBatchData(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, [selectedBatchId, runningAction]);

  async function runBatch() {
    setRunningAction("batch");
    setProgress(null);
    // Fire-and-forget: the streaming response keeps the Cloud Run connection
    // alive so CPU isn't throttled, but we don't need to read it
    fetch("/api/evaluation/batches/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ split: "all", concurrency: 2, timeout_s: 300, include_slow: true }),
    }).catch(() => {});
    // Poll until we find the new running batch (retry a few times)
    let attempts = 0;
    const findBatch = async () => {
      attempts++;
      const lr = await fetch("/api/evaluation/batches");
      if (!lr.ok) return;
      const data = await lr.json();
      setBatches(data);
      const running = data.find(b => b.status === "running");
      if (running) {
        startPolling(running.batch_id);
      } else if (attempts < 10) {
        setTimeout(findBatch, 3000);
      } else {
        setRunningAction(null);
      }
    };
    setTimeout(findBatch, 3000);
  }

  async function runJudge() {
    if (!selectedBatchId) return;
    setRunningAction("judge");
    setProgress(null);
    setJudgeMessage(null);
    const bid = selectedBatchId;
    const started = await fetch(`/api/evaluation/batches/${bid}/judge`, { method: "POST" }).catch(() => null);
    if (!started || !started.ok) {
      setRunningAction(null);
      setJudgeMessage({ ok: false, text: "Could not start the LLM judge." });
      return;
    }
    const startedAt = Date.now();
    const finish = async (message) => {
      if (judgePollRef.current) { clearInterval(judgePollRef.current); judgePollRef.current = null; }
      setRunningAction(null);
      setProgress(null);
      setJudgeMessage(message);
      const r = await fetch(`/api/evaluation/batches/${bid}`).catch(() => null);
      if (r && r.ok) setBatchData(await r.json());
    };
    if (judgePollRef.current) clearInterval(judgePollRef.current);
    judgePollRef.current = setInterval(async () => {
      try {
        const pr = await fetch("/api/evaluation/judge/status");
        if (!pr.ok) return;
        const jp = await pr.json();
        if (jp.status === "running") {
          setProgress({ completed: jp.completed, total: jp.total, last_case: jp.last_case });
        } else if ((jp.status === "complete" || jp.status === "failed") && jp.batch_id === bid) {
          // The backend keeps the last outcome, so a failed judge ends the wait instead of polling forever.
          const failed = jp.total - jp.judged;
          await finish(jp.status === "complete"
            ? { ok: !failed, text: `Judged ${jp.judged} of ${jp.total} cases.${failed ? ` ${failed} failed: ${jp.error}` : ""}` }
            : { ok: false, text: `LLM judge failed: ${jp.error || "no cases were judged"}` });
        } else if (Date.now() - startedAt > 15000) {
          await finish(null);  // idle: the judge finished on another instance or the server restarted
        }
      } catch { /* ignore and retry */ }
    }, 3000);
    setTimeout(() => { if (judgePollRef.current) finish({ ok: false, text: "The LLM judge took over 10 minutes; check the server logs." }); }, 600000);
  }

  async function stopBatch() {
    try {
      await fetch("/api/evaluation/batches/stop", { method: "POST" });
    } catch { /* ignore */ }
    if (pollRef.current) { clearInterval(pollRef.current); pollRef.current = null; }
    setRunningAction(null);
    setProgress(null);
    const lr = await fetch("/api/evaluation/batches");
    if (lr.ok) setBatches(await lr.json());
  }

  async function submitCaseFeedback(caseId, feedback) {
    await fetch(`/api/evaluation/batches/${selectedBatchId}/cases/${caseId}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(feedback),
    });
    const r = await fetch(`/api/evaluation/batches/${selectedBatchId}`);
    if (r.ok) setBatchData(await r.json());
  }

  const summary = batchData?.summary;
  const results = batchData?.results || [];

  return (
    <div className="eval-dashboard">
      {/* Header */}
      <div className="eval-header">
        <div className="eval-header-left">
          <select value={selectedBatchId} onChange={e => setSelectedBatchId(e.target.value)} className="eval-batch-select">
            {batches.length === 0 && <option value="">No batches yet</option>}
            {batches.map(b => (
              <option key={b.batch_id} value={b.batch_id}>
                {b.batch_id}: {pct(b.pass_rate)} pass ({b.cases_count} cases)
              </option>
            ))}
          </select>
          {summary && <span className={`chip ${summary.status === "complete" ? "pass" : "warn"}`}>{summary.status}</span>}
        </div>
        <div className="eval-header-actions">
          <button onClick={runBatch} disabled={!!runningAction}>
            {runningAction === "batch" ? "Running..." : "Run New Batch"}
          </button>
          {runningAction === "batch" && (
            <button onClick={stopBatch} className="eval-stop-btn">Stop</button>
          )}
          <button onClick={runJudge} disabled={!!runningAction || !selectedBatchId}>
            {runningAction === "judge" ? "Judging..." : "Run Judge"}
          </button>
        </div>
      </div>

      {runningAction && (
        <div className="eval-running-banner">
          <div className="eval-spinner" />
          <div className="eval-running-info">
            <span>
              {runningAction === "batch" && !progress?.total && "Starting evaluation batch..."}
              {runningAction === "batch" && progress?.total > 0 && `Running evaluation: ${progress.completed} / ${progress.total} cases complete`}
              {runningAction === "judge" && !progress?.total && "Starting LLM judge..."}
              {runningAction === "judge" && progress?.total > 0 && `Running LLM judge: ${progress.completed} / ${progress.total} cases judged`}
            </span>
            {(runningAction === "batch" || runningAction === "judge") && progress?.total > 0 && (
              <div className="eval-progress">
                <div className="eval-progress-bar">
                  <div className="eval-progress-fill" style={{width: `${(progress.completed / progress.total) * 100}%`}} />
                </div>
                <span className="eval-progress-detail">
                  {progress.last_case && <>Last: <strong>{progress.last_case}</strong> {runningAction === "batch" && (progress.last_passed ? " ✓" : " ✗")}</>}
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {judgeMessage && !runningAction && (
        <div className={`eval-judge-message ${judgeMessage.ok ? "ok" : "err"}`}>
          {judgeMessage.text}
          <button className="eval-judge-dismiss" onClick={() => setJudgeMessage(null)}>Dismiss</button>
        </div>
      )}

      {loading && !runningAction && <div className="eval-loading">Loading batch data...</div>}

      {summary && !loading && (
        <>
          {/* KPI Row */}
          <div className="eval-kpi-row">
            <KpiTile label="Cases" value={summary.cases_count} />
            <KpiTile label="Pass Rate" value={pct(summary.pass_rate)} />
            <KpiTile label="Plan Pass" value={pct(summary.plan_pass_rate)} />
            <KpiTile label="Median Time" value={summary.median_seconds != null ? `${summary.median_seconds.toFixed(1)}s` : "-"} />
            <KpiTile label="Errors" value={summary.errors} />
            <KpiTile label="Client Leaks" value={summary.leak_checked ? summary.leaks : "-"}
                     sub={summary.leak_checked ? "bias checked" : "not checked"} />
          </div>

          {/* Stage scores */}
          <div className="card">
            <div className="card-head">Stage Scores</div>
            <div className="card-body">
              <StageBar stages={summary.stages || {}} />
            </div>
          </div>

          {/* Bias and leakage */}
          <BiasPanel summary={summary} />

          {/* Judge Insights */}
          <JudgeSummary batchId={selectedBatchId} refresh={judgeMessage} />

          {/* Category breakdown */}
          <div className="card">
            <div className="card-head">By Category</div>
            <div className="card-body">
              <CategoryBars categories={summary.by_category} />
            </div>
          </div>

          {/* Results table */}
          <div className="card">
            <div className="card-head">Case Results ({results.length})</div>
            <div className="card-body eval-table-wrap">
              <table className="eval-table">
                <thead>
                  <tr>
                    <th>ID</th><th>Category</th><th>Question</th>
                    <th>Expected</th><th>Actual</th><th>Result</th>
                    <th>LLM</th><th>Human</th><th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map(r => (
                    <CaseRow key={r.case_id} result={r} onFeedback={submitCaseFeedback} />
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Compare */}
          <ComparePanel batches={batches} />

          {/* Improvement Harness */}
          <ImprovementPanel />
        </>
      )}

      {/* Scenario Manager, always visible */}
      <ScenarioManager />

      {!summary && !loading && !runningAction && batches.length === 0 && (
        <div className="eval-empty">
          <h3>No evaluation batches yet</h3>
          <p>Click "Run New Batch" to evaluate all 62 golden copilot cases against the live orchestrator.</p>
          <p style={{fontSize:"12px",color:"var(--muted)"}}>Each batch runs all questions through Gemini, scores tool calls and facts, and takes 5-15 minutes.</p>
        </div>
      )}
    </div>
  );
}
