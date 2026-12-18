"""Seed a fact-check list: every sentence that makes a checkable claim."""

import re

from hitl.text import normalize, sentences

PATTERNS = {
    "number": r"\$?\d[\d,.]*\s?(?:%|x\b|k\b|m\b|b\b|percent|million|billion)?",
    "time": r"(?i)\b(?:last|this|next|past) (?:quarter|year|month|week)\b|\bQ[1-4]\b|\b20\d\d\b|\bin \d+ (?:days|weeks|months)\b",
    "superlative": r"(?i)\b(?:best|fastest|only|first|#1|number one|leading|largest|biggest|top \d+|guaranteed|always|never|every|no one|nobody|most \w+)\b",
    "name": r"(?<=\w )(?:[A-Z][a-z]+|[A-Z]{2,})(?: [A-Z][a-z]+)*",
    "quote": r'"[^"]{3,}"',
}


def claims(text: str) -> list[dict]:
    """One row per sentence with a claim: the sentence, claim types, and what matched."""
    rows = []
    for s in sentences(normalize(text)):
        hits = {t: re.findall(p, s) for t, p in PATTERNS.items()}
        hits = {t: [h.strip() for h in found if h.strip()] for t, found in hits.items()}
        hits = {t: found for t, found in hits.items() if found}
        if hits:
            rows.append({"sentence": s, "types": sorted(hits), "matches": sorted({h for f in hits.values() for h in f})})
    return rows
