---
name: gtm-protocol
description: Start a new LinkedIn post, cold email, or LinkedIn DM/comment the human-in-the-loop way. Asks the rep the format's 3-5 questions, has them answer out loud, and turns their answers into an outline in their own words. The rep then writes the draft. Use when a rep says "help me write a post", "I need a cold email", "what should I post", or starts any new piece.
---

# Writing protocol

Most lazy GTM writing starts with "write me a post about X". This skill starts with the
rep's own thinking instead. The rep talks, the skill organizes, the rep writes.

## Where things live

Run the CLI as `python3 ${CLAUDE_PLUGIN_ROOT}/hitl <command>`. Repo files (`config/`,
`protocols/`) sit next to it in `${CLAUDE_PLUGIN_ROOT}`. If the path still shows the literal
text `${CLAUDE_PLUGIN_ROOT}`, you are in a cloned repo: run `python3 hitl <command>` from the
repo root and read repo files from there. Rep data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) lives in the current folder. Add `--root <folder>` if it lives elsewhere.

## Steps

1. Ask which format: LinkedIn post, cold email, or LinkedIn DM/comment. Read the matching
   file: `protocols/linkedin-post.md`, `protocols/cold-email.md`, or `protocols/linkedin-dm.md`.
   For opinion posts, also read `protocols/strong-opinions.md`.
2. Ask the protocol's "Before you write" questions one at a time. Tell the rep to answer
   out loud in their dictation tool and paste the transcript, or type fast. No polish.
3. Save the questions and raw answers to `drafts/<short-name>.notes.md`.
4. Return an outline of 3 to 6 lines. Build each line from the rep's own words and quote
   them. Mark gaps plainly: "No proof yet", "No ask yet", "Two points here, pick one".
5. Tell the rep to write the draft themselves, in any tool, and save it to
   `drafts/<short-name>.md`. When it is ready, run gtm-polish, then gtm-fact-check.

## Rules

- Never write the draft. If the rep asks, say in one line that this repo keeps them as the
  writer. Offer the outline and one opening sentence built from their words, which they
  should change.
- Do not add facts, examples, or opinions the rep did not give you.
- If an answer is vague ("we help companies grow"), ask one follow-up for the specific
  version: a name, a number, or a moment.
