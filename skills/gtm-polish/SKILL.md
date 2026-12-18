---
name: gtm-polish
description: Polish and trim a rep's own draft (LinkedIn post, cold email, DM or comment). Finds AI slop and voice drift, then walks the rep through the top 5 flags one at a time with a short rewrite in their own voice. The rep keeps, takes, or edits each one. Use when a rep has a draft and says "polish", "tighten", "trim", "de-slop", "review my post", or "does this sound like AI".
---

# Polish and trim

The rep wrote the draft. This skill finds the 5 weakest spots and offers a small fix for
each one. The rep decides every change. The skill never rewrites the whole draft.

## Where things live

Run the CLI as `python3 ${CLAUDE_PLUGIN_ROOT}/hitl <command>`. Repo files (`config/`,
`protocols/`) sit next to it in `${CLAUDE_PLUGIN_ROOT}`. If the path still shows the literal
text `${CLAUDE_PLUGIN_ROOT}`, you are in a cloned repo: run `python3 hitl <command>` from the
repo root and read repo files from there. Rep data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) lives in the current folder. Add `--root <folder>` if it lives elsewhere.

If you cannot run shell commands at all, read `config/rules.json` and apply the rules
yourself. Tell the rep the checks are less consistent in this mode.

## Steps

1. Get the draft path and the format: `linkedin-post`, `cold-email`, or `linkedin-dm`.
   If the draft is pasted, save it to `drafts/<short-name>.md` first.
2. Run `hitl check <draft> --json` and `hitl gap <draft> --json`. Note the gap `score` as
   BEFORE. If `voice/stats.json` does not exist, `gap` fails. Continue with `check` only
   and tell the rep that voice checks need a baseline (gtm-baseline).
3. Read `voice/profile.md`, `protocols/<format>.md`, and `protocols/strong-opinions.md`.
4. Build the candidate list:
   - Every tier 1 flag.
   - Each tier 2 flag, after you read its line. Drop it when the line is a real list of
     three things, a real statement of doubt, or a protected word or habit from the profile.
   - Protocol misses, such as no ask in a cold email or a generic first line in a post.
   - Tier 3 voice drift from `gap`: metrics in `off`, `long_sentences`, `drift_words`, and
     any line that matches the profile's Drop list.
   - Merge flags on the same line into one card.
5. Rank: tier 1, then protocol misses, then tier 2, then tier 3. Take the top 5.
6. Show one card at a time and wait for the rep's answer:
   ```
   Flag 2 of 5 | T1 not-x-its-y | line 3
   > It's not. It's just the beginning.
   Why: <one line. Name the rule or the profile trait it breaks.>
   Try: <1-2 sentence rewrite, or "(delete this line)">
   Your call: keep / take / edit
   ```
7. After each answer, run `hitl log --draft <draft> --rule <rule id> --decision <keep|take|edit>`.
   On `edit`, use the rep's words exactly.
8. After the last card, write `drafts/<name>.v2.md`: the original draft with only the taken
   or edited changes applied. Do not touch any other line. Run `hitl gap` on the v2 file to
   get AFTER, then run `hitl log --draft <draft> --gap BEFORE AFTER`.
9. Report in two lines: the gap score before and after, and how many tier 1 flags are left.
   Offer another round, or gtm-fact-check if the draft has numbers, names, or results.

## Rules for every rewrite

- Replace only the flagged span or line. 1 to 2 sentences at most.
- Reuse the rep's words. Pull from the profile's Keep list, signature phrases, and the
  spoken baseline. The spoken answers are the best source for how this rep would say it.
- Never add a fact. No new numbers, names, results, or claims. If the fix needs a fact,
  ask the rep for it ("What was the actual number?").
- Never touch protected words, jokes, self-roast, or opinion lines. Tier 1 wording inside
  an opinion line can still be flagged. The opinion itself stays.
- Professional means clear and specific. It does not mean corporate. Do not swap the rep's
  casual words for formal ones.
- Your own rewrite must pass the rules too: no em dashes, no "not X, it's Y", no triples.

## If the rep asks you to "just fix it all"

Say in one line that this repo keeps them as the writer, so the fixes stay one at a time.
They can answer "take" to move fast. Then continue with the next card.
