"""Run the 4 tool evals. Exit 1 if any fail. Usage: python3 evals/run.py"""

import json
import sys
import tempfile
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hitl.cli import cmd_report  # noqa: E402
from hitl.rules import check  # noqa: E402
from hitl.stats import gap  # noqa: E402
from hitl.text import read_doc, words  # noqa: E402

HERE = Path(__file__).resolve().parent
T2_BUDGET = 2.0  # max tier 2 flags per 100 words on clean copy
MIN_GAP_DROP = 15


def slop_recall() -> list[str]:
    """Every expected rule must fire on every sloppy fixture."""
    fails = []
    for path in sorted((HERE / "slop").glob("*.md")):
        meta, body = read_doc(path)
        missing = set(meta["expect"]) - {f["id"] for f in check(body)}
        fails += [f"{path.name}: missed {', '.join(sorted(missing))}"] if missing else []
    return fails


def false_alarms() -> list[str]:
    """Clean human copy: zero tier 1 flags and a small tier 2 budget."""
    fails = []
    for path in sorted((HERE / "clean").glob("*.md")):
        body = read_doc(path)[1]
        flags = check(body)
        t1 = [f"{f['id']} \"{f['quote']}\"" for f in flags if f["tier"] == 1]
        t2_rate = 100 * sum(f["tier"] == 2 for f in flags) / len(words(body))
        fails += [f"{path.name}: tier 1 {t1}"] if t1 else []
        fails += [f"{path.name}: {t2_rate:.1f} tier 2 per 100 words"] if t2_rate > T2_BUDGET else []
    return fails


def voice_gap() -> list[str]:
    """The hand-polished demo post must sit closer to Sam's target voice than the sloppy one."""
    ex = ROOT / "examples"
    profile = json.loads((ex / "voice" / "stats.json").read_text())
    sloppy, polished = (gap(read_doc(ex / "drafts" / f)[1], profile)["score"] for f in ("sloppy-post.md", "polished-post.md"))
    print(f"    gap sloppy={sloppy} polished={polished}")
    return [] if polished <= sloppy - MIN_GAP_DROP else [f"drop {sloppy - polished} < {MIN_GAP_DROP}"]


def edit_rate() -> list[str]:
    """report must compute rates and warn only when the rep rubber-stamps."""
    cases = [(["take"] * 8 + ["edit", "keep"], 0.8, True), (["take"] * 5 + ["edit"] * 3 + ["keep"] * 2, 0.5, False)]
    fails = []
    for decisions, take_rate, warns in cases:
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "sessions" / "log.jsonl"
            log.parent.mkdir()
            rows = [{"draft": "d.md", "rule": "em-dash", "decision": d} for d in decisions] + [{"draft": "d.md", "gap_before": 50, "gap_after": 30}]
            log.write_text("\n".join(map(json.dumps, rows)))
            r = cmd_report(Namespace(root=Path(tmp)))
        if r["rates"]["take"] != take_rate or bool(r["warning"]) != warns or r["avg_gap_drop"] != 20:
            fails.append(f"{decisions.count('take')}/10 take: got {r}")
    return fails


def main() -> None:
    failed = False
    for ev in (slop_recall, false_alarms, voice_gap, edit_rate):
        fails = ev()
        print(f"{'PASS' if not fails else 'FAIL'}  {ev.__name__}")
        for f in fails:
            print(f"    {f}")
        failed |= bool(fails)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
