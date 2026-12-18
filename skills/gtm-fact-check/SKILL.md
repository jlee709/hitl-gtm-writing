---
name: gtm-fact-check
description: Pull every checkable claim out of a rep's draft (numbers, customer results, names, comparisons, quotes) into a table the rep confirms line by line. Use before a rep posts or sends anything with numbers, customer names, or results, or when they say "fact check", "check my claims", or "can I say this".
---

# Fact check

Every number and customer result in a post is a promise. This skill lists each claim and
asks the rep to back it, soften it, or cut it. It does not decide for them.

## Where things live

Run the CLI as `python3 ${CLAUDE_PLUGIN_ROOT}/hitl <command>`. Repo files (`config/`,
`protocols/`) sit next to it in `${CLAUDE_PLUGIN_ROOT}`. If the path still shows the literal
text `${CLAUDE_PLUGIN_ROOT}`, you are in a cloned repo: run `python3 hitl <command>` from the
repo root and read repo files from there. Rep data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) lives in the current folder. Add `--root <folder>` if it lives elsewhere.

## Steps

1. Run `hitl claims <draft> --json`. It returns each sentence that holds a number, time
   frame, superlative, name, or quote.
2. Read the draft and add what the regex misses: product capability claims ("automates
   approvals"), implied comparisons ("faster than doing it by hand"), results tied to a
   customer, and anything said about a competitor. Drop rows with nothing to check.
3. Write `drafts/<name>.claims.md`:
   ```markdown
   | # | Claim | Type | Who can confirm | Status |
   |---|---|---|---|---|
   | 1 | "close went from eleven days to five" | customer result | you + customer | open |
   ```
   Who can confirm:
   - `you`: internal numbers, your own win rate, your own deals.
   - `you + customer`: a named customer or a result someone could trace to one. Most
     companies need the customer's OK before you post it publicly.
   - `public`: market stats, public company facts, published research.
4. Go through the rows one at a time. Ask the rep: source, soften, or cut?
   - Source: record the link or the note ("CRM report, Q3") in Status.
   - Soften: offer a version that claims less, in the rep's words. "The best tool" becomes
     "the tool we use". "Doubled pipeline" becomes the real number if the rep has it.
   - Cut: mark it and remove the claim from the draft only if the rep asks you to.
5. Web check only when the rep asks, and only for `public` rows. Put the URL in Status.
   Say plainly that you cannot verify private or customer claims. Only the rep can.
6. Report: total claims, how many are sourced, softened, cut, and still open. List any
   named-customer rows without customer approval first.
