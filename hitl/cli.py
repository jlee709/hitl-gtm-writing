"""Command line: python3 hitl <command> [--root DIR] [--json]."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from hitl.claims import claims
from hitl.rules import check
from hitl.stats import baseline_stats, gap
from hitl.text import clean_transcript, read_doc, sentences, words

MIN_WORDS = {"spoken": 150, "written": 120}
AI_TOOLS = ("chatgpt", "gpt", "claude", "gemini", "copilot", "jasper", "writer.com", "grammarly go", "grammarlygo")


def baseline_files(root: Path, mode: str) -> list[dict]:
    rows = []
    for n in range(1, 6):
        found = sorted((root / "rep-input" / mode).glob(f"0{n}*.md"))
        if not found:
            rows.append({"prompt": n, "file": None, "problems": ["missing"]})
            continue
        meta, body = read_doc(found[0])
        text = clean_transcript(body) if mode == "spoken" else body
        count, problems = len(words(text)), []
        if count < MIN_WORDS[mode]:
            problems.append(f"{count} words, need {MIN_WORDS[mode]}+")
        if mode == "written" and any(t in str(meta.get("tool", "")).lower() for t in AI_TOOLS):
            problems.append(f"tool '{meta['tool']}' is generative AI. Rewrite it yourself for a true baseline")
        if mode == "spoken" and count / max(len(sentences(text)), 1) > 60:
            problems.append("very long sentences. Transcript may be missing punctuation")
        rows.append({"prompt": n, "file": str(found[0]), "words": count, "text": text, "problems": problems})
    return rows


def cmd_baseline(a) -> dict:
    sets = {m: baseline_files(a.root, m) for m in MIN_WORDS}
    for rows in sets.values():
        for r in rows:
            r.pop("text", None)
    return {"complete": not any(r["problems"] == ["missing"] for rows in sets.values() for r in rows), **sets}


def cmd_ui(a) -> dict:
    from hitl.ui import serve  # local import: ui imports this module

    serve(a.root, a.port, not a.no_open)
    return cmd_baseline(a)


def cmd_stats(a) -> dict:
    texts = {m: "\n\n".join(r.get("text", "") for r in baseline_files(a.root, m)) for m in MIN_WORDS}
    result = baseline_stats(texts["spoken"], texts["written"])
    out = a.root / "voice" / "stats.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, indent=2))
    return {"saved": str(out), **{k: result[k] for k in ("spoken", "written", "target", "signature_phrases", "protected")}}


def load_profile(a) -> dict | None:
    path = Path(a.profile) if a.profile else a.root / "voice" / "stats.json"
    return json.loads(path.read_text()) if path.exists() else None


def cmd_check(a) -> dict:
    profile = load_profile(a) or {}
    flags = check(read_doc(a.file)[1], set(profile.get("protected", [])))
    return {"file": a.file, "profile": bool(profile), "tier1": sum(f["tier"] == 1 for f in flags), "tier2": sum(f["tier"] == 2 for f in flags), "flags": flags}


def cmd_gap(a) -> dict:
    profile = load_profile(a)
    if not profile:
        sys.exit("No voice/stats.json. Run: python3 hitl stats")
    return {"file": a.file, **gap(read_doc(a.file)[1], profile)}


def cmd_claims(a) -> dict:
    return {"file": a.file, "claims": claims(read_doc(a.file)[1])}


def log_path(a) -> Path:
    return a.root / "sessions" / "log.jsonl"


def cmd_log(a) -> dict:
    entry = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "draft": a.draft}
    entry |= {"gap_before": a.gap[0], "gap_after": a.gap[1]} if a.gap else {"rule": a.rule, "decision": a.decision}
    log_path(a).parent.mkdir(exist_ok=True)
    with log_path(a).open("a") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def cmd_report(a) -> dict:
    path = log_path(a)
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    decisions = [r["decision"] for r in rows if r.get("decision")]
    rates = {d: round(decisions.count(d) / max(len(decisions), 1), 2) for d in ("keep", "take", "edit")}
    gaps = [r["gap_before"] - r["gap_after"] for r in rows if "gap_before" in r]
    checked_out = len(decisions) >= 10 and rates["take"] > 0.7
    return {
        "decisions": len(decisions),
        "rates": rates,
        "avg_gap_drop": round(sum(gaps) / len(gaps), 1) if gaps else None,
        "warning": "Rep took over 70% of rewrites as-is. They may be rubber-stamping instead of writing." if checked_out else None,
    }


def show(result: dict) -> None:
    """Short human view. Use --json for the full result."""
    for f in result.get("flags", []):
        print(f"T{f['tier']}  {f['id']:<16} L{f['line']:<3} \"{f['quote']}\"\n    {f['message']} Fix: {f['hint']}")
    for c in result.get("claims", []):
        print(f"[{', '.join(c['types'])}] {c['sentence']}")
    for key in ("spoken", "written"):
        for r in result.get(key, []) if isinstance(result.get(key), list) else []:
            print(f"{key:<8} prompt {r['prompt']}: {'OK' if not r['problems'] else '; '.join(r['problems'])}")
    skip = {"flags", "claims", "spoken", "written"} if "complete" in result or "flags" in result else {"flags", "claims"}
    for k, v in result.items():
        if k not in skip:
            print(f"{k}: {json.dumps(v)}")


def main(argv: list[str] | None = None) -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path.cwd(), help="folder with rep-input/, voice/, sessions/")
    common.add_argument("--json", action="store_true", help="full result as JSON")
    p = argparse.ArgumentParser(prog="hitl", description="Human-in-the-loop GTM writing checks.")
    sub = p.add_subparsers(dest="cmd", required=True)
    add = lambda name, help=None: sub.add_parser(name, help=help, parents=[common])
    add("baseline", "check the 5 spoken + 5 written answers")
    add("stats", "build voice/stats.json from the baseline")
    ui = add("ui", "open the baseline page in your browser")
    ui.add_argument("--port", type=int, default=8765)
    ui.add_argument("--no-open", action="store_true", help="print the address instead of opening a browser")
    for name in ("check", "gap", "claims"):
        s = add(name)
        s.add_argument("file")
        s.add_argument("--profile", help="path to stats.json (default: <root>/voice/stats.json)")
    lg = add("log", "record a keep/take/edit decision or a before/after gap")
    lg.add_argument("--draft", required=True)
    lg.add_argument("--rule")
    lg.add_argument("--decision", choices=("keep", "take", "edit"))
    lg.add_argument("--gap", nargs=2, type=int, metavar=("BEFORE", "AFTER"))
    add("report", "decision rates and gap trend from sessions/log.jsonl")
    a = p.parse_args(argv)
    if a.cmd == "log" and not (a.gap or (a.rule and a.decision)):
        p.error("log needs --rule and --decision, or --gap BEFORE AFTER")
    result = globals()[f"cmd_{a.cmd}"](a)
    print(json.dumps(result, indent=2)) if a.json else show(result)
