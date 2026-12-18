"""Run the slop rules in config/rules.json against a draft."""

import json
import re
from functools import cache
from pathlib import Path

from hitl.text import normalize, words

RULES_PATH = Path(__file__).resolve().parent.parent / "config" / "rules.json"


@cache
def load_rules(path: str = str(RULES_PATH)) -> list[dict]:
    rules = json.loads(Path(path).read_text(encoding="utf-8"))["rules"]
    for rule in rules:
        sources = [phrase_regex(w) for w in rule.get("words", [])] or rule.get("patterns", [])
        rule["_compiled"] = [re.compile(p, re.M) for p in sources]
    return rules


def phrase_regex(phrase: str) -> str:
    return r"(?i)(?<![\w'])" + re.escape(phrase) + r"(?![\w'])"


def flag(rule: dict, line_no: int, quote: str, line: str) -> dict:
    keys = ("id", "tier", "message", "hint")
    return {**{k: rule[k] for k in keys}, "line": line_no, "quote": quote.strip(), "text": line.strip()}


def fragment_flags(rule: dict, lines: list[str]) -> list[dict]:
    """Flag runs of short one-line sentences ("No warning. / No severance. / Nothing.")."""
    out, run = [], []
    candidates = [(i, l.strip()) for i, l in enumerate(lines, 1) if l.strip()] + [(0, "")]
    for i, line in candidates:
        short = re.search(r"[.!?]$", line) and len(words(line)) <= rule["max_words"] and not re.match(r"[-*•]|\d+[.)]", line)
        if short:
            run.append((i, line))
            continue
        if len(run) >= rule["min_run"]:
            out.append(flag(rule, run[0][0], " / ".join(l for _, l in run), run[0][1]))
        run = []
    return out


def check(text: str, protected: set[str] = frozenset(), rules: list[dict] | None = None) -> list[dict]:
    """Return flags sorted by tier then line. Tier 2 phrases the rep uses in speech are protected."""
    lines = normalize(text).splitlines()
    flags = []
    for rule in rules or load_rules():
        if rule["type"] == "fragments":
            flags += fragment_flags(rule, lines)
            continue
        for n, line in enumerate(lines, 1):
            for pattern in rule["_compiled"]:
                for m in pattern.finditer(line):
                    if not (rule["tier"] == 2 and m.group(0).strip().lower() in protected):
                        flags.append(flag(rule, n, m.group(0), line))
    return sorted(flags, key=lambda f: (f["tier"], f["line"]))


def phrases_for(rule_ids: tuple[str, ...]) -> list[str]:
    return [w for r in load_rules() if r["id"] in rule_ids for w in r.get("words", [])]
