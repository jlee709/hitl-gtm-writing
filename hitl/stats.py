"""Voice stats for a text, the baseline sets, and the gap between a draft and the target voice."""

import re
from collections import Counter
from statistics import mean, pstdev

from hitl.rules import check, phrases_for
from hitl.text import sentences, words

FIRST_PERSON = {"i", "i'm", "i've", "i'd", "i'll", "me", "my", "mine", "we", "we're", "we've", "our", "us"}
CONTRACTION = re.compile(r"[a-z]'(?:t|re|ve|ll|d|m|s)$", re.I)
STOP = set("a an the and or but so of to in on at for with is are was were be it i you we they he she that this my our your".split())
PROTECTABLE = ("hedge", "filler-adverb", "vague-claim", "corporate-filler")
# Gap metrics and the distance that counts as "fully off" (score 1.0 for that metric).
SCALES = {"sentence_mean": 12, "sentence_sd": 8, "grade": 5, "contractions": 4, "first_person": 6, "hedges": 3, "slop": 5}
# One-sided metrics: only a miss in this direction counts. More "I" or less slop is never a penalty.
ONLY = {"contractions": "below", "first_person": "below", "hedges": "above", "slop": "above"}


def syllables(word: str) -> int:
    groups = len(re.findall(r"[aeiouy]+", word.lower()))
    return max(1, groups - (word.lower().endswith("e") and groups > 1))


def per100(count: int, total: int) -> float:
    return round(100 * count / max(total, 1), 2)


def text_stats(text: str, protected: set[str] = frozenset()) -> dict:
    ws, ss = words(text), sentences(text)
    lengths = [len(words(s)) for s in ss] or [0]
    lower = [w.lower() for w in ws]
    flags = check(text, protected)
    count = lambda ids: sum(f["id"] in ids for f in flags)
    return {
        "words": len(ws),
        "sentences": len(ss),
        "sentence_mean": round(mean(lengths), 1),
        "sentence_sd": round(pstdev(lengths), 1),
        "grade": round(0.39 * mean(lengths) + 11.8 * sum(map(syllables, ws)) / max(len(ws), 1) - 15.59, 1),
        "contractions": per100(sum(bool(CONTRACTION.search(w)) for w in ws), len(ws)),
        "first_person": per100(sum(w in FIRST_PERSON for w in lower), len(ws)),
        "hedges": per100(count({"hedge"}), len(ws)),
        "filler": per100(count({"filler-adverb"}), len(ws)),
        "passive": per100(count({"passive"}), len(ws)),
        "specificity": per100(sum(any(c.isdigit() for c in w) for w in ws) + names(ss), len(ws)),
        "slop": per100(sum(f["tier"] == 1 for f in flags) + count(PROTECTABLE + ("rhythm-triple", "emoji")), len(ws)),
        "questions": per100(sum(s.endswith("?") for s in ss), len(ss)),
    }


def names(ss: list[str]) -> int:
    """Capitalized words that are not the first word of a sentence and not "I"."""
    return sum(w[0].isupper() and w != "I" for s in ss for w in words(s)[1:])


def signature_phrases(text: str, top: int = 15) -> list[str]:
    grams = Counter()
    for s in sentences(text):
        lower = [w.lower() for w in words(s)]
        grams.update(" ".join(lower[i:i + n]) for n in (2, 3) for i in range(len(lower) - n + 1))
    return [g for g, c in grams.most_common() if c >= 2 and not set(g.split()) <= STOP][:top]


def baseline_stats(spoken: str, written: str) -> dict:
    """Stats for both sets plus the target voice.

    Spoken sets the habits (rhythm, contractions, "I", plain words). Written sets the sentence
    length (more structure than speech). Slop target is zero. Hedges take the lower of the two.
    """
    s, w = text_stats(spoken), text_stats(written)
    spoken_lower = " ".join(words(spoken)).lower()
    target = {
        "sentence_mean": round((s["sentence_mean"] + w["sentence_mean"]) / 2, 1),
        "sentence_sd": s["sentence_sd"],
        "grade": s["grade"],
        "contractions": s["contractions"],
        "first_person": s["first_person"],
        "hedges": min(s["hedges"], w["hedges"]),
        "slop": 0,
    }
    return {
        "spoken": s,
        "written": w,
        "target": target,
        "signature_phrases": signature_phrases(spoken),
        "protected": [p for p in phrases_for(PROTECTABLE) if len(re.findall(rf"(?<![\w']){re.escape(p)}(?![\w'])", spoken_lower)) >= 2],
        "vocab": dict(Counter(w.lower() for w in words(spoken + " " + written) if w.isalpha())),
    }


def drift_words(text: str, vocab: dict) -> list[str]:
    """Words the rep never used in either baseline that look formal (long or Latinate)."""
    found = [w for s in sentences(text) for w in words(s)[1:] if w.isalpha() and w.islower()]
    formal = re.compile(r"(ize|ise|ization|ality|ility|ious|ative|ment|ance|ence)$")
    out = [w for w in dict.fromkeys(found) if w not in vocab and (len(w) >= 9 or formal.search(w))]
    return out[:15]


def distance(metric: str, value: float, target: float) -> float:
    diff = value - target
    if (ONLY.get(metric) == "below" and diff > 0) or (ONLY.get(metric) == "above" and diff < 0):
        return 0.0
    return min(1.0, abs(diff) / SCALES[metric])


def gap(text: str, profile: dict) -> dict:
    """0 = matches the target voice, 100 = far off. Lists the metrics that are off and why."""
    draft, target, spoken = text_stats(text, set(profile.get("protected", []))), profile["target"], profile["spoken"]
    dist = {m: distance(m, draft[m], target[m]) for m in SCALES}
    limit = spoken["sentence_mean"] + 2 * max(spoken["sentence_sd"], 4)
    t3 = [{"metric": m, "draft": draft[m], "target": target[m]} for m, d in dist.items() if d >= 0.5]
    if spoken["contractions"] >= 2 and draft["contractions"] == 0 and draft["words"] >= 50:
        t3.append({"metric": "no-contractions", "draft": 0, "target": spoken["contractions"]})
    return {
        "score": round(100 * mean(dist.values())),
        "draft": draft,
        "target": target,
        "off": t3,
        "long_sentences": [s for s in sentences(text) if len(words(s)) > limit],
        "drift_words": drift_words(text, profile.get("vocab", {})),
    }
