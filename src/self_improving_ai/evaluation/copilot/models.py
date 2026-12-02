"""Data models for the copilot evaluation system."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Literal


@dataclass
class LLMJudgment:
    model: str
    score: float
    reasoning_quality: Literal["correct", "partial", "wrong"]
    tool_selection: Literal["optimal", "acceptable", "suboptimal", "wrong"]
    completeness: Literal["complete", "partial", "incomplete"]
    narrative: str
    suggestions: list[str] = field(default_factory=list)
    judged_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class HumanFeedback:
    reviewer: str
    rating: Literal["correct", "acceptable", "wrong"]
    notes: str = ""
    submitted_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class CaseResult:
    batch_id: str
    case_id: str
    category: str
    question: str
    passed: bool
    plan_passed: bool
    stages: dict[str, float] = field(default_factory=dict)
    expected_tools: list[str] = field(default_factory=list)
    actual_tools: list[str] = field(default_factory=list)
    answer: str = ""
    missing_facts: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    seconds: float = 0.0
    error: str | None = None
    llm_judgment: LLMJudgment | None = None
    human_feedback: HumanFeedback | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        if self.llm_judgment:
            d["llm_judgment"] = self.llm_judgment.to_dict()
        if self.human_feedback:
            d["human_feedback"] = self.human_feedback.to_dict()
        return d


@dataclass
class BatchRun:
    batch_id: str
    created_at: str
    status: Literal["running", "complete", "failed"]
    label: str = "baseline"
    cases_count: int = 0
    pass_rate: float = 0.0
    plan_pass_rate: float = 0.0
    stages: dict[str, float] = field(default_factory=dict)
    by_category: dict[str, dict] = field(default_factory=dict)
    median_seconds: float = 0.0
    errors: int = 0
    parent_batch_id: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_summary(cls, summary: dict, batch_id: str, **overrides) -> BatchRun:
        return cls(
            batch_id=batch_id,
            created_at=summary.get("created", datetime.now().isoformat(timespec="seconds")),
            status="complete",
            cases_count=summary.get("cases", 0),
            pass_rate=summary.get("pass_rate", 0.0),
            plan_pass_rate=summary.get("plan_pass_rate", 0.0),
            stages=summary.get("stages", {}),
            by_category=summary.get("by_category", {}),
            median_seconds=summary.get("median_seconds", 0.0),
            errors=summary.get("errors", 0),
            **overrides,
        )
