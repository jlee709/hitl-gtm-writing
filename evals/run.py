"""Run the tool evals. Exit 1 if any fail. Usage: python3 evals/run.py"""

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
from hitl.ui import prompts, save, state  # noqa: E402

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


def baseline_page() -> list[str]:
    """The page reads 5 prompts, saves an answer with front matter, and rejects bad input."""
    fails = [] if len(prompts()) == 5 else [f"found {len(prompts())} prompts"]
    with tempfile.TemporaryDirectory() as tmp:
        root, text = Path(tmp), "um so we lost it on price. " * 40
        saved = save(root, {"mode": "spoken", "prompt": 2, "text": text, "tool": "Wispr Flow"})
        meta, body = read_doc(root / "rep-input" / "spoken" / "02.md")
        if meta != {"prompt": "2", "mode": "spoken", "tool": "Wispr Flow"} or body != text.strip() or saved["problems"]:
            fails.append(f"bad save: {meta}, problems {saved['problems']}")
        if 2 not in state(root)["answers"]["spoken"]:
            fails.append("state did not read the saved answer back")
        for bad in ({"mode": "spoken", "prompt": 9, "text": "x"}, {"mode": "other", "prompt": 1, "text": "x"}, {"mode": "written", "prompt": 1, "text": " "}):
            try:
                save(root, bad)
                fails.append(f"accepted bad input {bad}")
            except ValueError:
                pass
    return fails


def main() -> None:
    failed = False
    for ev in (slop_recall, false_alarms, voice_gap, edit_rate, baseline_page):
        fails = ev()
        print(f"{'PASS' if not fails else 'FAIL'}  {ev.__name__}")
        for f in fails:
            print(f"    {f}")
        failed |= bool(fails)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
