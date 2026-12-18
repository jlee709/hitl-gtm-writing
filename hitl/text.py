"""Read markdown files with front matter and split text into words and sentences."""

import re
from pathlib import Path

FILLER = re.compile(r"\b(?:um+|uh+|erm|er|ah|hmm+|mm+)\b[,.]?\s*", re.I)
REPEAT = re.compile(r"\b(\w+)(?:\s+\1\b)+", re.I)
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?|\d[\d,.]*%?")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")


def normalize(text: str) -> str:
    """Straighten curly quotes so rules match one form."""
    return text.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'}))


def read_doc(path: str | Path) -> tuple[dict, str]:
    """Return (front matter dict, body). Front matter is simple `key: value` lines between ---."""
    raw = normalize(Path(path).read_text(encoding="utf-8"))
    meta: dict = {}
    if raw.startswith("---"):
        head, _, raw = raw[3:].partition("\n---")
        for line in head.strip().splitlines():
            key, _, value = line.partition(":")
            value = value.split("#")[0].strip()
            meta[key.strip()] = [v.strip() for v in value.strip("[]").split(",") if v.strip()] if value.startswith("[") else value
    return meta, raw.strip()


def clean_transcript(text: str) -> str:
    """Drop spoken filler (um, uh) and stutter repeats. Keeps the rep's real words."""
    return re.sub(r"[ \t]+", " ", REPEAT.sub(r"\1", FILLER.sub("", text))).strip()


def words(text: str) -> list[str]:
    return WORD.findall(text)


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(text) if words(s)]
