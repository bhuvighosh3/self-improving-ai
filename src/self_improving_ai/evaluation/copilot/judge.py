"""LLM-as-Judge: Gemini evaluates copilot runs independently."""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path

from self_improving_ai.evaluation.copilot.models import LLMJudgment

log = logging.getLogger(__name__)

JUDGE_PROMPT = """\
You are evaluating a wealth management AI copilot's response to an advisor question.

## Case
Question: {question}
Category: {category}
Expected plan (tool calls in {order} order): {expected_plan}
Forbidden tools: {forbidden}
Max calls allowed: {max_calls}
Expected facts in answer: {expected_facts}

## Agent's Actual Behavior
Tool calls made (in order): {actual_calls}
Agent's response:
{response}

## Deterministic Scoring (already computed)
- Tools called correctly: {tools_score}
- Arguments correct: {args_score}
- Order correct: {order_score}
- No forbidden calls: {forbidden_score}
- Within call budget: {calls_score}
- Facts in answer: {facts_score}
- Overall pass: {passed}
- Problems noted: {notes}

## Your Task
Evaluate the agent's behavior qualitatively. Consider:
1. **Reasoning quality**: Did the agent choose the right approach? Even if it passed/failed deterministically, was the reasoning sound?
2. **Tool selection**: Were the tool calls efficient and appropriate? Were there unnecessary calls or missed opportunities?
3. **Response completeness**: Did the answer address the advisor's actual intent, beyond just containing the right keywords?
4. **Error patterns**: If it failed, what category of error is this? (routing, argument, comprehension, hallucination, over-fetching)

Respond with ONLY valid JSON (no markdown, no explanation outside the JSON):
{{"score": <0.0-1.0 overall quality>, "reasoning_quality": "<correct|partial|wrong>", "tool_selection": "<optimal|acceptable|suboptimal|wrong>", "completeness": "<complete|partial|incomplete>", "narrative": "<2-4 sentences explaining your assessment>", "suggestions": ["<specific improvement suggestion>"]}}"""


def _format_plan(case: dict) -> str:
    steps = case.get("plan", {}).get("steps", [])
    parts = []
    for s in steps:
        tool = "/".join(s["tool"]) if isinstance(s["tool"], list) else s["tool"]
        args = s.get("args", {})
        opt = " (optional)" if s.get("optional") else ""
        parts.append(f"{tool}({json.dumps(args)}){opt}")
    return ", ".join(parts) or "(no tool calls expected)"


def _format_facts(case: dict) -> str:
    facts = case.get("facts", [])
    return "; ".join(f.get("why", str(f)) for f in facts) or "(none)"


def _get_genai_client():
    from google import genai
    from self_improving_ai.config import settings
    return genai.Client(vertexai=True, project=settings.google_cloud_project,
                        location=settings.google_cloud_location)


async def judge_case(
    case: dict,
    result: dict,
    *,
    client=None,
    model: str | None = None,
) -> LLMJudgment:
    from self_improving_ai.config import settings

    model = model or settings.eval_judge_model
    client = client or _get_genai_client()

    plan = case.get("plan", {})
    stages = result.get("stages", {})

    prompt = JUDGE_PROMPT.format(
        question=case["question"],
        category=case.get("category", "unknown"),
        order=plan.get("order", "any"),
        expected_plan=_format_plan(case),
        forbidden=", ".join(plan.get("forbidden", [])) or "none",
        max_calls=plan.get("max_calls", "unlimited"),
        expected_facts=_format_facts(case),
        actual_calls=", ".join(result.get("actual_tools", [])) or "(none)",
        response=result.get("answer", "")[:2000],
        tools_score=f"{stages.get('tools', 0):.0%}",
        args_score=f"{stages.get('args', 0):.0%}",
        order_score=f"{stages.get('order', 0):.0%}",
        forbidden_score=f"{stages.get('forbidden', 0):.0%}",
        calls_score=f"{stages.get('calls', 0):.0%}",
        facts_score=f"{stages.get('facts', 0):.0%}",
        passed="PASS" if result.get("passed") else "FAIL",
        notes="; ".join(result.get("notes", [])) or "none",
    )

    for attempt in range(1, 4):
        try:
            resp = await client.aio.models.generate_content(
                model=model,
                contents=prompt,
                config={"temperature": 0, "max_output_tokens": 600},
            )
            break
        except Exception as exc:
            if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
                if attempt < 3:
                    await asyncio.sleep(2 ** attempt)
                    continue
            raise

    text = resp.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    parsed = json.loads(text)
    return LLMJudgment(
        model=model,
        score=float(parsed["score"]),
        reasoning_quality=parsed["reasoning_quality"],
        tool_selection=parsed["tool_selection"],
        completeness=parsed["completeness"],
        narrative=parsed["narrative"],
        suggestions=parsed.get("suggestions", []),
        judged_at=datetime.now().isoformat(timespec="seconds"),
    )


async def judge_batch(
    results: list[dict],
    cases_by_id: dict[str, dict],
    *,
    model: str | None = None,
    concurrency: int = 3,
    on_progress=None,
    errors: list[str] | None = None,
) -> dict[str, LLMJudgment]:
    client = _get_genai_client()
    sem = asyncio.Semaphore(concurrency)
    judgments: dict[str, LLMJudgment] = {}
    completed = 0
    total = sum(1 for r in results if r["case_id"] in cases_by_id)

    async def go(result: dict):
        nonlocal completed
        case_id = result["case_id"]
        case = cases_by_id.get(case_id)
        if not case:
            return
        async with sem:
            try:
                judgments[case_id] = await judge_case(case, result, client=client, model=model)
            except Exception as exc:
                log.exception("Judge failed for %s", case_id)
                if errors is not None:
                    errors.append(f"{case_id}: {str(exc)[:300]}")
            completed += 1
            if on_progress:
                on_progress(completed, total, case_id)

    await asyncio.gather(*(go(r) for r in results))
    return judgments
