"""
Run every scenario against a rule base and report pass/fail.

Usage:  python tests/run_tests.py rules_v1.json
        python tests/run_tests.py rules_v4.json --markdown results_v2.md
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import KnowledgeBase, Engine  # noqa: E402
from scenarios import SCENARIOS           # noqa: E402


def run_scenario(kb, scenario):
    facts = scenario["facts"]
    engine = Engine(kb, lambda fact, q, why: facts.get(fact, -1.0))
    results = engine.diagnose()
    found = set(engine.detected(results))
    cfs = {g: round(cf, 2) for g, cf in results if cf >= 0.2}
    return found, cfs, engine.questions_asked


def main():
    rules_file = sys.argv[1] if len(sys.argv) > 1 else "rules_v4.json"
    md_out = sys.argv[sys.argv.index("--markdown") + 1] if "--markdown" in sys.argv else None
    kb = KnowledgeBase(rules_file)

    rows, passed = [], 0
    for s in SCENARIOS:
        found, cfs, n_q = run_scenario(kb, s)
        ok = found == s["expected"]
        passed += ok
        rows.append((s["id"], s["name"], ", ".join(sorted(s["expected"])) or "none",
                     ", ".join(f"{g} ({cfs[g]})" for g in sorted(found)) or "none",
                     n_q, "PASS" if ok else "FAIL"))

    print(f"Rule base v{kb.version}: {passed}/{len(SCENARIOS)} scenarios passed\n")
    for r in rows:
        print(f"{r[5]:4}  {r[0]}  {r[1]}\n      expected: {r[2]}\n      got:      {r[3]}  [{r[4]} questions]")

    if md_out:
        lines = [f"# Test results - rule base v{kb.version}\n",
                 f"**{passed}/{len(SCENARIOS)} scenarios passed**\n",
                 "| ID | Scenario | Expected | System output (CF) | Questions | Result |",
                 "|---|---|---|---|---|---|"]
        lines += [f"| {' | '.join(str(c) for c in r)} |" for r in rows]
        Path(md_out).write_text("\n".join(lines) + "\n")
    return passed == len(SCENARIOS)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
