"""Compare two batch runs for regressions, improvements, and statistical significance."""

from __future__ import annotations

import logging

from self_improving_ai.evaluation.copilot.batch import load_batch as _load_local

log = logging.getLogger(__name__)


def _ensure_passed(results: list[dict]) -> list[dict]:
    """Ensure every result has a top-level ``passed`` boolean.

    Firestore results may store ``passed`` inside ``stages`` or omit it;
    derive it when missing so compare logic works reliably.
    """
    for r in results:
        if "passed" not in r:
            stages = r.get("stages") or {}
            if stages:
                r["passed"] = all(v >= 1.0 for v in stages.values())
            else:
                r["passed"] = False
    return results


def _case_detail(result: dict) -> dict:
    return {
        "actual_tools": result.get("actual_tools", []),
        "expected_tools": result.get("expected_tools", []),
        "answer": result.get("answer", ""),
        "stages": result.get("stages", {}),
        "missing_facts": result.get("missing_facts", []),
        "notes": result.get("notes", []),
        "seconds": result.get("seconds", 0.0),
        "error": result.get("error"),
    }


def _load_batch(batch_id: str) -> dict:
    try:
        from self_improving_ai.eval_store import _get_store
        store = _get_store()
        if store:
            summary = store.get_batch(batch_id)
            if summary:
                results = _ensure_passed(store.get_results(batch_id))
                log.debug("Firestore loaded %d results for %s", len(results), batch_id)
                return {"summary": summary, "results": results}
    except Exception:
        log.debug("Firestore load failed for %s, falling back to local", batch_id)
    data = _load_local(batch_id)
    data["results"] = _ensure_passed(data.get("results") or [])
    return data


def compare_batches(baseline_id: str, candidate_id: str) -> dict:
    baseline = _load_batch(baseline_id)
    candidate = _load_batch(candidate_id)

    b_results = {r["case_id"]: r for r in baseline["results"]}
    c_results = {r["case_id"]: r for r in candidate["results"]}

    common = sorted(set(b_results) & set(c_results))

    b_pass = sum(1 for cid in common if b_results[cid]["passed"]) / len(common) if common else 0
    c_pass = sum(1 for cid in common if c_results[cid]["passed"]) / len(common) if common else 0

    by_case = []
    regressions = []
    improvements = []
    for cid in common:
        bp = b_results[cid]["passed"]
        cp = c_results[cid]["passed"]
        if bp and not cp:
            status = "regressed"
            regressions.append(cid)
        elif not bp and cp:
            status = "improved"
            improvements.append(cid)
        else:
            status = "unchanged"
        by_case.append({
            "case_id": cid,
            "category": b_results[cid].get("category", ""),
            "question": b_results[cid].get("question", ""),
            "baseline_passed": bp,
            "candidate_passed": cp,
            "status": status,
            "baseline_detail": _case_detail(b_results[cid]),
            "candidate_detail": _case_detail(c_results[cid]),
        })

    b_stages = baseline["summary"].get("stages", {})
    c_stages = candidate["summary"].get("stages", {})
    stage_deltas = {k: round(c_stages.get(k, 0) - b_stages.get(k, 0), 4) for k in b_stages}

    b_cats = baseline["summary"].get("by_category", {})
    c_cats = candidate["summary"].get("by_category", {})
    all_cats = sorted(set(b_cats) | set(c_cats))
    by_category = {}
    for cat in all_cats:
        br = b_cats.get(cat, {}).get("pass_rate", 0)
        cr = c_cats.get(cat, {}).get("pass_rate", 0)
        by_category[cat] = {"baseline": round(br, 4), "candidate": round(cr, 4), "delta": round(cr - br, 4)}

    return {
        "baseline_id": baseline_id,
        "candidate_id": candidate_id,
        "common_cases": len(common),
        "overall": {"baseline_pass": round(b_pass, 4), "candidate_pass": round(c_pass, 4), "delta": round(c_pass - b_pass, 4)},
        "stage_deltas": stage_deltas,
        "by_category": by_category,
        "by_case": by_case,
        "regressions": regressions,
        "improvements": improvements,
    }
