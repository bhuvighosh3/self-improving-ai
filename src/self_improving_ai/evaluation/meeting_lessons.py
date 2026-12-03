"""Mine checked revisions and replay candidate writing lessons on frozen evidence."""

import argparse
import asyncio
import json
import re
from copy import deepcopy
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from self_improving_ai.agents.briefing.checks import check_work
from self_improving_ai.agents.briefing.contract import SECTIONS
from self_improving_ai.agents.briefing.learning import LearningStore
from self_improving_ai.agents.briefing.lessons import LessonStore, choose_lesson, digest, mine_brief
from self_improving_ai.agents.briefing.runtime import semantic_check, write_content
from self_improving_ai.agents.briefing.store import DraftStore
from self_improving_ai.agents.briefing.workflow_models import StrictModel
from self_improving_ai.config import settings


class Assertion(StrictModel):
    section: str
    pattern: str = Field(min_length=1)
    present: bool = True

    @model_validator(mode="after")
    def valid_rule(self):
        if self.section not in SECTIONS or re.compile(self.pattern, re.IGNORECASE).search(""):
            raise ValueError("Choose an existing section and a nonempty matching pattern.")
        return self


class ReplayCase(StrictModel):
    id: str = Field(min_length=1)
    group: Literal["target", "contrast"]
    brief_id: str | None = None
    snapshot: dict | None = None
    assertions: list[Assertion] = Field(min_length=1)

    @model_validator(mode="after")
    def one_input(self):
        if (self.brief_id is None) == (self.snapshot is None):
            raise ValueError("Supply exactly one saved brief ID or frozen snapshot")
        return self


def freeze(case, drafts):
    if case.snapshot is not None:
        return case.snapshot
    brief = drafts.get(case.brief_id)["brief"]
    wf = brief["workflow"]
    task = wf.get("writer_task") or {
        k: brief[k] for k in ("client_id", "meeting_date", "meeting_time", "meeting_type", "focus")
    }
    return {
        "task": {**task, "meeting_type": wf["evidence"]["meeting_type"]},
        "evidence": wf["evidence"],
        "calculations": wf["calculations"],
        "metrics": wf.get("writer_metrics", {}),
        "preferences": wf.get("writer_preferences", ""),
    }


async def grade_first_draft(snapshot, lesson, assertions, model):
    task, evidence = snapshot["task"], snapshot["evidence"]
    state = {
        "meeting_content_mode": True,
        "meeting_evidence": deepcopy(evidence),
        "meeting_calculations": deepcopy(snapshot.get("calculations", [])),
        "meeting_metrics": snapshot.get("metrics", {}),
        "advisor_corrections": snapshot.get("preferences", ""),
        "meeting_writing_lesson": lesson["instruction"] if lesson else "",
    }
    work, _ = await write_content({"task": task}, state, [], model)
    objective = check_work(work, evidence, state["meeting_calculations"])
    semantic = {"verdict": "not_run"}
    if objective["verdict"] == "pass":
        semantic = await semantic_check(
            work, evidence, state["meeting_calculations"], [], model=model
        )
    sections = {
        s["id"]: " ".join(
            str(item.get(k, ""))
            for item in s["items"]
            for k in ("title", "text", "why", "question")
        )
        for s in work.get("sections", [])
    }
    checks = [
        bool(re.search(a.pattern, sections.get(a.section, ""), re.IGNORECASE)) == a.present
        for a in assertions
    ]
    return {
        "objective": objective["verdict"] == "pass",
        "semantic": semantic["verdict"] == "pass",
        "assertions": checks,
    }


async def replay(cases, candidate, active, drafts, model, repeats=2):
    if (
        repeats < 1
        or len({c.id for c in cases}) != len(cases)
        or {c.group for c in cases} != {"target", "contrast"}
    ):
        raise ValueError(
            "Use distinct cases, at least one target, one contrast, and a positive repeat count."
        )
    rows, seen = [], set()
    for case in cases:
        snap = freeze(case, drafts)
        task, evidence = snap["task"], snap["evidence"]
        if (
            task["client_id"] != evidence["client_id"]
            or task["client_id"] == candidate["source_client"]
        ):
            raise ValueError(
                "Each held-out case must be from another client and match its evidence."
            )
        if any(
            s.get("client_id") != task["client_id"]
            or max(s.get("date") or "", s.get("recorded_at") or "")[:10] > evidence["as_of"]
            for s in evidence["sources"]
        ):
            raise ValueError("A frozen source is outside the held-out client or cutoff")
        fingerprint = digest([task["focus"], evidence["sources"]])
        if fingerprint in seen or case.brief_id == candidate["source_brief"]:
            raise ValueError("Repeated case or training brief in replay")
        seen.add(fingerprint)
        base = choose_lesson(active, task, evidence)
        new = choose_lesson([*active, candidate], task, evidence)
        hit = new is not None and new["id"] == candidate["id"]
        if case.group == "target" and not hit:
            raise ValueError(f"Candidate does not match target {case.id}")
        for repeat in range(repeats):
            arms = [("baseline", base), ("candidate", new)]
            if repeat % 2:
                arms.reverse()
            scores = {}
            for name, lesson in arms:
                if not hit and scores:
                    scores[name] = next(iter(scores.values()))
                else:
                    scores[name] = await grade_first_draft(snap, lesson, case.assertions, model)
            rows.append(
                {
                    "case": case.id,
                    "group": case.group,
                    "repeat": repeat + 1,
                    "matched": hit,
                    **scores,
                }
            )

    def indicators(result):
        return [result["objective"], result["semantic"], *result["assertions"]]

    regressions, fixes = [], []
    for row in rows:
        old, new = (indicators(row[k]) for k in ("baseline", "candidate"))
        if any(a and not b for a, b in zip(old, new, strict=True)):
            regressions.append(row["case"])
        if row["group"] == "target" and all(new) and not all(old):
            fixes.append(row["case"])
    repeatable_fixes = sorted({case for case in fixes if fixes.count(case) == repeats})
    eligible = (
        repeats >= 2
        and bool(repeatable_fixes)
        and not regressions
        and any(r["matched"] and r["group"] == "contrast" for r in rows)
        and all(
            r["candidate"]["objective"] and r["candidate"]["semantic"] for r in rows if r["matched"]
        )
        and all(
            all(indicators(r["candidate"]))
            for r in rows
            if r["group"] == "contrast" and r["matched"]
        )
    )
    return {
        "candidate": candidate["id"],
        "baseline_ids": sorted(e["id"] for e in active),
        "suite_digest": digest([c.model_dump() for c in cases]),
        "input_digests": sorted(seen),
        "model": model,
        "repeats": repeats,
        "rows": rows,
        "target_fixes": fixes,
        "repeatable_target_fixes": repeatable_fixes,
        "regressions": regressions,
        "eligible": eligible,
    }


async def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    mine = sub.add_parser("mine")
    mine.add_argument(
        "--brief", action="append", help="Process only this brief (repeatable); default: all."
    )
    sub.add_parser("list")
    evaluate = sub.add_parser("replay")
    evaluate.add_argument("id")
    evaluate.add_argument("suite", type=Path)
    evaluate.add_argument("--repeats", type=int, default=2)
    evaluate.add_argument(
        "--promote-reviewed",
        action="store_true",
        help="I reviewed the candidate for generality, client privacy and safe scope. Activate only if replay passes.",
    )
    sub.add_parser("retire").add_argument("id")
    args = parser.parse_args(argv)
    store = LessonStore()
    if args.command == "list":
        return store.entries()
    if args.command == "retire":
        store.transition(args.id, "retire")
        return {"retired": args.id}
    drafts = DraftStore()
    if args.command == "mine":
        learning = LearningStore()
        keys = []
        for brief_id in args.brief or [b["id"] for b in drafts.summaries()]:
            keys.extend(
                await mine_brief(
                    drafts.get(brief_id)["brief"],
                    learning.events(brief_id=brief_id),
                    store,
                    settings.agent_model,
                )
            )
        return {"processed_reflections": keys}
    candidate = next((e for e in store.entries("candidate") if e["id"] == args.id), None)
    if candidate is None:
        raise ValueError("Unknown candidate lesson")
    suite = [ReplayCase.model_validate(case) for case in json.loads(args.suite.read_text())]
    report = await replay(
        suite, candidate, store.entries("active"), drafts, settings.agent_model, args.repeats
    )
    if args.promote_reviewed and report["eligible"]:
        store.transition(args.id, "promote", report)
        report["promoted"] = True
    return report


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main()), indent=2))
