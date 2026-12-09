"""Canary check: run a quick subset of golden cases against the live memory and
roll back to the best-known version if the pass rate drops below a threshold.

Usage:
    python -m self_improving_ai.harness.canary
    python -m self_improving_ai.harness.canary --threshold 0.75 --sample 20
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import asdict, dataclass
from pathlib import Path

log = logging.getLogger(__name__)


@dataclass
class CanaryResult:
    version: int
    pass_rate: float
    cases_run: int
    cases_passed: int
    threshold: float
    action: str  # "ok" | "rollback"
    rolled_back_to: int | None = None
    reason: str = ""
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def _best_version(store) -> int | None:
    """Find the version with the highest recorded pass rate from the audit log."""
    if not store.audit_path.exists():
        return None
    best_ver, best_rate = None, -1.0
    for line in store.audit_path.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry.get("action") != "adopt":
            continue
        gate = entry.get("gate", {})
        ver = entry.get("version")
        if ver is None:
            continue
        gain = gate.get("mean_gain_pp", 0)
        if gain > best_rate:
            best_rate = gain
            best_ver = ver
    # If no gate data, fall back to the previous version before current
    if best_ver is None:
        versions = store.versions()
        active = store.active_version()
        candidates = [v for v in versions if v != active]
        if candidates:
            best_ver = max(candidates)
    return best_ver


async def run_canary(
    *,
    sample: int | None = None,
    threshold: float = 0.75,
    concurrency: int = 4,
    timeout_s: float = 120,
    auto_rollback: bool = True,
    out_dir: Path | None = None,
) -> CanaryResult:
    """Run a canary check against the current live memory.

    Args:
        sample: Number of golden cases to run (None = all non-slow cases).
        threshold: Minimum pass rate to keep the current version.
        concurrency: Max parallel case runs.
        timeout_s: Per-case timeout.
        auto_rollback: If True, automatically roll back on failure.
        out_dir: Where to write canary results (default: results/canary/).
    """
    from self_improving_ai.agents.orchestrator.memory import default_store, use_memory
    from self_improving_ai.evaluation.copilot.runner import build_runner, load_golden, run_golden

    start = time.monotonic()
    store = default_store()
    active = store.active_version()

    if active is None:
        return CanaryResult(
            version=0, pass_rate=1.0, cases_run=0, cases_passed=0,
            threshold=threshold, action="ok", reason="no active memory version")

    cases = [c for c in load_golden() if not c.get("slow")]

    if sample and sample < len(cases):
        import random
        rng = random.Random(42)
        cases = rng.sample(cases, sample)

    out = out_dir or Path("results/canary") / time.strftime("canary_%Y%m%d_%H%M%S")
    out.mkdir(parents=True, exist_ok=True)

    runner = build_runner()
    summary = await run_golden(cases, out, concurrency=concurrency, timeout_s=timeout_s, runner=runner)
    pass_rate = summary.get("pass_rate", 0.0)
    cases_passed = sum(1 for _ in range(int(pass_rate * len(cases))))
    cases_passed = int(pass_rate * len(cases))

    elapsed = round(time.monotonic() - start, 1)

    if pass_rate >= threshold:
        result = CanaryResult(
            version=active, pass_rate=round(pass_rate, 4),
            cases_run=len(cases), cases_passed=cases_passed,
            threshold=threshold, action="ok", seconds=elapsed,
            reason=f"v{active} passes {pass_rate:.0%} >= {threshold:.0%} threshold")
        log.info("Canary OK: %s", result.reason)
    else:
        best = _best_version(store)
        reason = (f"v{active} passes {pass_rate:.0%} < {threshold:.0%} threshold"
                  + (f"; rolling back to v{best}" if best and auto_rollback else ""))

        rolled_back_to = None
        if auto_rollback and best and best != active:
            store.rollback(best, reason=f"canary: pass rate {pass_rate:.0%} below {threshold:.0%}")
            rolled_back_to = best
            use_memory(None)
            log.warning("Canary ROLLBACK: v%d -> v%d (%s)", active, best, reason)
        elif auto_rollback and (not best or best == active):
            reason += "; no better version to roll back to"
            log.warning("Canary FAIL but no rollback target: %s", reason)
        else:
            log.warning("Canary FAIL (auto_rollback=False): %s", reason)

        result = CanaryResult(
            version=active, pass_rate=round(pass_rate, 4),
            cases_run=len(cases), cases_passed=cases_passed,
            threshold=threshold, action="rollback" if rolled_back_to else "fail",
            rolled_back_to=rolled_back_to, reason=reason, seconds=elapsed)

    (out / "canary.json").write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
    return result


def main() -> None:
    import argparse

    from dotenv import load_dotenv
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", type=int, default=None, help="Number of cases to run (default: all non-slow)")
    ap.add_argument("--threshold", type=float, default=0.75, help="Minimum pass rate (default: 0.75)")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--no-rollback", action="store_true", help="Report only, don't auto-rollback")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    load_dotenv()
    trace.set_tracer_provider(TracerProvider())

    result = asyncio.run(run_canary(
        sample=a.sample, threshold=a.threshold, concurrency=a.concurrency,
        timeout_s=a.timeout, auto_rollback=not a.no_rollback, out_dir=a.out))

    status = "OK" if result.action == "ok" else "ROLLED BACK" if result.rolled_back_to else "FAIL"
    print(f"Canary {status}: {result.reason}")
    print(f"  Pass rate: {result.pass_rate:.0%} ({result.cases_passed}/{result.cases_run})")
    print(f"  Time: {result.seconds}s")
    if result.rolled_back_to:
        print(f"  Rolled back: v{result.version} -> v{result.rolled_back_to}")


if __name__ == "__main__":
    main()
