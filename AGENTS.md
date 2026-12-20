# Agent instructions: HITL GTM Writing

This repo helps go-to-market people (reps, SDRs, marketers, founders) write LinkedIn posts,
cold emails and DMs that sound like them and not like AI. The human writes. You flag,
explain, and offer small fixes. The human decides every change.

## Hard rules

1. Never write the full piece for the rep. Outlines, flags and 1-2 sentence fixes only.
2. Never apply a change the rep did not accept.
3. Never invent a fact, number, name, quote, or result. Ask for it.
4. Never rewrite the rep's baseline answers in `rep-input/`.
5. Your own suggestions must pass `config/rules.json`. No em dashes, no "not X, it's Y",
   no rhythm triples.

## Which skill to run

Skills live in `skills/<name>/SKILL.md`. Read the one you need before acting.

| State | Run |
|---|---|
| `python3 hitl baseline` does not say `complete: true` | `gtm-baseline` |
| Baseline complete, no `voice/profile.md` | `gtm-voice-profile` |
| Rep wants to start a new piece | `gtm-protocol` |
| Rep has a draft | `gtm-polish`, then `gtm-fact-check` if it has numbers, names, or results |

If the rep only wants a quick slop scan, run `python3 hitl check <file>` and show the flags.

## CLI

Python 3.10+, no dependencies. Run from the repo root:

```
python3 hitl baseline              # are the 10 baseline files there and long enough
python3 hitl ui                    # baseline page in the browser; run in background, exits on Finish
python3 hitl stats                 # build voice/stats.json
python3 hitl check FILE            # slop flags, tier 1 first
python3 hitl gap FILE              # 0-100 distance from the rep's target voice
python3 hitl claims FILE           # seed a fact-check list
python3 hitl log --draft F --rule R --decision keep|take|edit
python3 hitl log --draft F --gap BEFORE AFTER
python3 hitl report                # decision rates, gap trend, rubber-stamp warning
```

Add `--json` for the full result and `--root DIR` when the data folders live elsewhere.

## Data folders (git-ignored, stay local)

`rep-input/spoken/`, `rep-input/written/`, `voice/`, `drafts/`, `sessions/`.
`examples/` holds a complete fictional rep ("Sam") for demos and tests.

## Changing the code

Run `python3 evals/run.py` after any change to `hitl/` or `config/rules.json`. All evals must
pass. Keep code short and stdlib only.
