---
name: gtm-voice-profile
description: Build a rep's voice profile from their 5 spoken and 5 written baseline answers. Writes voice/profile.md with Keep, Borrow and Drop lists grounded in stats and quotes. Use after gtm-baseline is complete, or when the rep says "build my profile", "how do I sound", or re-records their baseline.
---

# Voice profile

The profile tells the polish skill what to protect and what to cut. The target voice is
the rep's spoken habits with the structure of their writing.

## Where things live

Run the CLI as `python3 ${CLAUDE_PLUGIN_ROOT}/hitl <command>`. Repo files (`config/`,
`protocols/`) sit next to it in `${CLAUDE_PLUGIN_ROOT}`. If the path still shows the literal
text `${CLAUDE_PLUGIN_ROOT}`, you are in a cloned repo: run `python3 hitl <command>` from the
repo root and read repo files from there. Rep data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) lives in the current folder. Add `--root <folder>` if it lives elsewhere.

## Steps

1. Run `hitl baseline`. If it does not say `complete: true`, stop and run gtm-baseline.
2. Run `hitl stats --json`. This saves `voice/stats.json` and prints spoken stats, written
   stats, the target, signature phrases, and protected words.
3. Read all 10 files in `rep-input/spoken/` and `rep-input/written/`.
4. Write `voice/profile.md` with the template below.
5. Show the profile to the rep. Ask: "Does this sound like you? What is wrong or missing?"
   Change it based on their answer. The rep owns the profile, not the tool.

## Rules for the profile

- Every bullet cites evidence: a short quote with its file (`spoken/03`), or a stat.
- 3 to 6 bullets per list. Use the rep's own words where you can.
- No flattery. "You tell stories with a turn in them" is useful. "You are a natural storyteller" is not.
- Always protect two traits when present: casual words the rep uses in speech, and humor or
  self-roast. Put them in Keep and in Protected.
- Opinions: follow `protocols/strong-opinions.md`.

## Template

```markdown
# Voice profile: <rep name>

Built <date> from 5 spoken and 5 written answers.

## Numbers

| Metric | Spoken | Written | Target |
|---|---|---|---|
| Words per sentence | | | |
| Sentence length spread | | | |
| Reading grade | | | |
| Contractions per 100 words | | | |
| "I/we" per 100 words | | | |
| Hedges per 100 words | | | |
| Passive per 100 words | | | |
| Numbers and names per 100 words | | | |
| Slop hits per 100 words | | | 0 |

## Keep (how you talk)

- <trait>. Evidence: "<quote>" (spoken/0N).

## Borrow (how you write)

- <structure habit worth keeping>. Evidence: ...

## Drop (what you add when you write)

- <tell>. Evidence: "<quote>" (written/0N). Spoken version: "<quote>" (spoken/0N).

## Protected

Words and habits the polish skill never flags: <list from stats.json `protected`, plus
casual words and humor you found>.

## Signature phrases

<from stats.json, keep only the ones that sound like the rep>
```
