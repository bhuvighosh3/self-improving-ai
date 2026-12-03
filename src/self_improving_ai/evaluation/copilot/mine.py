"""Turn failed or badly rated copilot runs into draft golden questions, with a person in the loop.

The learner fixes failures; this grows the test set from them, so the next round is tested on what
actually went wrong. A run can never write its own answer key, so every draft waits for a reviewer:

  propose   collect runs that failed, were rated wrong or partial, or blew the call budget, and
            write them to the review queue (golden_candidates.json) with a draft plan
  list      show the queue
  approve   a reviewer confirms the answer (facts) and how it was checked; the question joins the
            golden set in the DEV split only, so the holdout set that judges the learner stays untouched
  reject    drop a draft

Sources: eval traces (traces.jsonl from runner or improve), the dashboard's Firestore batches
(LLM judge and human ratings), or a JSONL file of real requests, one per line:
  {"question": ..., "calls": ["get_client_info", ...], "answer": ..., "rating": "wrong", "notes": ...}

  python -m self_improving_ai.evaluation.copilot.mine propose --traces results/copilot/x/*/traces.jsonl --reword
  python -m self_improving_ai.evaluation.copilot.mine list
  python -m self_improving_ai.evaluation.copilot.mine approve CAND-1a2b3c4d \\
      --text "moderate" --number 146750 --verification "Firestore clients CLI-001 profile"
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path

from self_improving_ai.evaluation.copilot.runner import GOLDEN_PATH

CANDIDATES_PATH = GOLDEN_PATH.with_name("golden_candidates.json")
_BUDGET = re.compile(r"(\d+) calls, budget (\d+)")
BAD_RATINGS = {"wrong", "acceptable"}
BAD_JUDGE = {"wrong", "partial"}


def _norm(q: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", q.lower()).strip()


def _cid(source: str, question: str) -> str:
    return "CAND-" + hashlib.sha1(f"{source}|{question}".encode()).hexdigest()[:8]


def reasons_for(rec: dict) -> list[str]:
    """Why a run is worth a new test question. Errors and timeouts are infrastructure, not behavior."""
    if rec.get("error"):
        return []
    out = []
    if rec.get("passed") is False:
        out.append("failed the golden check")
    rating = (rec.get("human_feedback") or {}).get("rating") or rec.get("rating")
    if rating in BAD_RATINGS:
        out.append(f"reviewer rated it {rating}")
    judge = rec.get("llm_judgment") or {}
    if judge.get("reasoning_quality") in BAD_JUDGE or judge.get("completeness") == "incomplete":
        out.append(f"judge: {judge.get('reasoning_quality', '')} reasoning, {judge.get('completeness', '')}")
    for note in rec.get("notes", []):
        m = _BUDGET.search(note)
        if m and int(m.group(1)) > 2 * int(m.group(2)):
            out.append(f"used {m.group(1)} calls for a budget of {m.group(2)}")
    return out


def records_from_traces(path: Path) -> list[dict]:
    recs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        s = r["score"]
        recs.append({"source": str(path), "case_id": r["case"]["id"], "question": r["case"]["question"],
                     "calls": s["calls"], "answer": s["answer"], "notes": s["notes"],
                     "missing_facts": s["missing_facts"], "passed": s["passed"], "error": r["run"].get("error")})
    return recs


def records_from_requests(path: Path) -> list[dict]:
    """Real requests logged outside the golden set. They have no answer key yet."""
    recs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            recs.append({"source": str(path), "case_id": None, "question": r["question"],
                         "calls": r.get("calls", []), "answer": r.get("answer", ""), "notes": [r["notes"]] if r.get("notes") else [],
                         "rating": r.get("rating"), "passed": None})
    return recs


def records_from_store(limit: int = 10, store=None) -> list[dict]:
    """Batches the dashboard ran, with the LLM judge's and human reviewers' verdicts."""
    from self_improving_ai.eval_store import EvalStore

    store = store or EvalStore()
    recs = []
    for batch in store.list_batches(limit=limit):
        if batch.get("status") != "complete":
            continue
        bid = batch["batch_id"]
        judgments, feedback = store.get_judgments(bid), store.get_feedback(bid)
        for r in store.get_results(bid):
            cid = r.get("case_id")
            recs.append({"source": f"batch:{bid}", "case_id": cid, "question": r.get("question", ""),
                         "calls": r.get("actual_tools", []), "answer": r.get("answer", ""), "notes": r.get("notes", []),
                         "missing_facts": r.get("missing_facts", []), "passed": r.get("passed"), "error": r.get("error"),
                         "llm_judgment": judgments.get(cid) or r.get("llm_judgment"),
                         "human_feedback": feedback.get(cid) or r.get("human_feedback")})
    return recs


def reword(question: str, client=None, model: str | None = None) -> str:
    """A new wording with the same meaning and client, so the draft tests the behavior, not the sentence."""
    from google.genai import Client

    from self_improving_ai.config import settings

    client = client or Client()
    resp = client.models.generate_content(
        model=model or settings.agent_model,
        contents=("Reword this request from a financial advisor to their assistant. Keep exactly the same "
                  "meaning, client names and numbers; change the wording. Reply with the new request only.\n\n"
                  f"{question}"))
    return (resp.text or "").strip().strip('"') or question


def draft_candidate(rec: dict, golden_by_id: dict, rewording=None) -> dict:
    origin = golden_by_id.get(rec.get("case_id") or "")
    question = rec["question"]
    if origin and rewording:
        question = rewording(question)
    if origin:
        draft = {"category": origin["category"], "plan": origin["plan"], "facts": origin["facts"]}
        guidance = ("Same intent as " + origin["id"] + ". Check the copied facts still hold for this wording."
                    if _norm(question) != _norm(origin["question"]) else
                    "Same wording as " + origin["id"] + ": reword it before approving, or it adds nothing.")
    else:
        tools = list(dict.fromkeys(rec.get("calls", [])))
        draft = {"category": "mined", "plan": {"steps": [{"tool": t} for t in tools], "order": "any",
                                                "max_calls": max(3, len(tools) + 1)}, "facts": []}
        guidance = "Plan was drafted from the calls the copilot made; fix it, and add the facts the answer must contain."
    return {"candidate_id": _cid(rec["source"], question), "status": "pending", "source": rec["source"],
            "origin_case": origin["id"] if origin else None, "reasons": reasons_for(rec), "question": question,
            "observed": {"calls": rec.get("calls", []), "answer": (rec.get("answer") or "")[:400],
                         "missing_facts": rec.get("missing_facts", [])},
            "draft": draft, "review_guidance": guidance, "proposed_on": date.today().isoformat()}


def _load(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["candidates"] if path.exists() else []


def _save(path: Path, cands: list[dict]) -> None:
    path.write_text(json.dumps({"schema_version": 1, "candidates": cands}, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def propose(records: list[dict], *, golden_path: Path = GOLDEN_PATH, cand_path: Path = CANDIDATES_PATH,
            rewording=None, limit: int = 20) -> list[dict]:
    golden = json.loads(golden_path.read_text(encoding="utf-8"))["cases"]
    by_id = {c["id"]: c for c in golden}
    queue = _load(cand_path)
    seen = {_norm(c["question"]) for c in golden} | {_norm(c["question"]) for c in queue}
    seen_origin = {c["origin_case"] for c in queue if c["origin_case"] and c["status"] == "pending"}
    added = []
    for rec in records:
        if len(added) >= limit or not reasons_for(rec):
            continue
        if rec.get("case_id") in seen_origin:
            continue
        cand = draft_candidate(rec, by_id, rewording)
        if _norm(cand["question"]) in seen and not cand["origin_case"]:
            continue
        seen.add(_norm(cand["question"]))
        if cand["origin_case"]:
            seen_origin.add(cand["origin_case"])
        queue.append(cand)
        added.append(cand)
    _save(cand_path, queue)
    return added


def approve(candidate_id: str, *, facts: list[dict] | None = None, verification: str, reviewer: str,
            question: str | None = None, golden_path: Path = GOLDEN_PATH, cand_path: Path = CANDIDATES_PATH) -> dict:
    """A reviewer signs off. The new case always goes to the dev split."""
    queue = _load(cand_path)
    cand = next((c for c in queue if c["candidate_id"] == candidate_id), None)
    if not cand or cand["status"] != "pending":
        raise ValueError(f"{candidate_id} is not a pending candidate")
    data = json.loads(golden_path.read_text(encoding="utf-8"))
    q = question or cand["question"]
    if _norm(q) in {_norm(c["question"]) for c in data["cases"]}:
        raise ValueError("This wording is already in the golden set; pass a reworded question")
    final_facts = facts if facts is not None else cand["draft"]["facts"]
    if not final_facts:
        raise ValueError("A mined question needs at least one fact the answer must contain")
    if not verification.strip():
        raise ValueError("Say how the answer was checked (verification)")
    nums = [int(c["id"][1:]) for c in data["cases"] if re.fullmatch(r"M\d+", c["id"])]
    case = {"id": f"M{(max(nums) + 1) if nums else 1:02d}", "category": cand["draft"]["category"],
            "question": q, "plan": cand["draft"]["plan"], "facts": final_facts, "verification": verification,
            "split": "dev", "source": "mined", "mined_from": cand["source"], "reviewed_by": reviewer,
            **({"variant_of": cand["origin_case"]} if cand["origin_case"] else {})}
    data["cases"].append(case)
    golden_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    cand.update({"status": "approved", "golden_id": case["id"], "reviewed_by": reviewer})
    _save(cand_path, queue)
    return case


def reject(candidate_id: str, *, reason: str, cand_path: Path = CANDIDATES_PATH) -> None:
    queue = _load(cand_path)
    for c in queue:
        if c["candidate_id"] == candidate_id and c["status"] == "pending":
            c.update({"status": "rejected", "reject_reason": reason})
            _save(cand_path, queue)
            return
    raise ValueError(f"{candidate_id} is not a pending candidate")


def _facts_from_args(texts: list[str], numbers: list[float]) -> list[dict] | None:
    facts = [{"type": "text", "any": [p.strip() for p in t.split("|") if p.strip()], "why": "Reviewer-confirmed"}
             for t in texts]
    facts += [{"type": "number", "value": n, "tol": 0.01, "why": "Reviewer-confirmed"} for n in numbers]
    return facts or None


def main() -> None:
    import argparse
    import getpass

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("propose", help="Queue draft questions from failed or badly rated runs")
    p.add_argument("--traces", nargs="*", type=Path, default=[])
    p.add_argument("--requests", nargs="*", type=Path, default=[])
    p.add_argument("--from-store", action="store_true", help="Read the dashboard's Firestore batches")
    p.add_argument("--reword", action="store_true", help="Reword failed golden questions with Gemini")
    p.add_argument("--limit", type=int, default=20)
    sub.add_parser("list", help="Show pending drafts")
    a = sub.add_parser("approve", help="Confirm a draft's answer and add it to the dev split")
    a.add_argument("candidate_id")
    a.add_argument("--text", action="append", default=[], help="Phrases the answer must contain, | separated")
    a.add_argument("--number", action="append", type=float, default=[], help="A number the answer must contain")
    a.add_argument("--question", help="Final wording, if you reworded it")
    a.add_argument("--verification", required=True, help="Where you checked the answer")
    a.add_argument("--reviewer", default=getpass.getuser())
    r = sub.add_parser("reject", help="Drop a draft")
    r.add_argument("candidate_id")
    r.add_argument("--reason", required=True)
    args = ap.parse_args()

    if args.cmd == "propose":
        from dotenv import load_dotenv
        load_dotenv()
        recs = [x for t in args.traces for x in records_from_traces(t)]
        recs += [x for f in args.requests for x in records_from_requests(f)]
        if args.from_store:
            recs += records_from_store()
        added = propose(recs, rewording=reword if args.reword else None, limit=args.limit)
        print(f"Queued {len(added)} drafts in {CANDIDATES_PATH}")
        for c in added:
            print(f"  {c['candidate_id']}  {c['question'][:70]}  ({'; '.join(c['reasons'])})")
    elif args.cmd == "list":
        for c in _load(CANDIDATES_PATH):
            if c["status"] == "pending":
                print(f"{c['candidate_id']}  from {c['origin_case'] or c['source']}: {c['question']}")
                print(f"    why: {'; '.join(c['reasons'])}\n    next: {c['review_guidance']}")
    elif args.cmd == "approve":
        case = approve(args.candidate_id, facts=_facts_from_args(args.text, args.number),
                       verification=args.verification, reviewer=args.reviewer, question=args.question)
        print(f"Added {case['id']} to the dev split: {case['question']}")
    else:
        reject(args.candidate_id, reason=args.reason)
        print(f"Rejected {args.candidate_id}")


if __name__ == "__main__":
    main()
