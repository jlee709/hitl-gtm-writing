---
name: gtm-baseline
description: Capture a rep's voice baseline. The rep answers 5 GTM prompts out loud (transcribed), then the same 5 in writing. Use when a rep is new to this repo, when rep-input/ is incomplete, or when they say "set up my voice", "baseline", or "record my answers".
---

# Voice baseline

The baseline is what every later check compares against. The rep answers 5 prompts twice,
first spoken and then written. The gap between the two shows how this rep sounds when they
talk versus when they write.

## Where things live

Run the CLI as `python3 ${CLAUDE_PLUGIN_ROOT}/hitl <command>`. Repo files (`config/`,
`protocols/`) sit next to it in `${CLAUDE_PLUGIN_ROOT}`. If the path still shows the literal
text `${CLAUDE_PLUGIN_ROOT}`, you are in a cloned repo: run `python3 hitl <command>` from the
repo root and read repo files from there. Rep data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) lives in the current folder. Add `--root <folder>` if it lives elsewhere.

## Rules

- Never write, draft, or improve an answer for the rep. Their raw words are the data.
- Do not clean transcripts by hand. The CLI removes "um", "uh" and stutters. Everything
  else stays, including slang and rambling.
- One prompt at a time. Spoken set first. If the rep writes first, the spoken answer turns
  into a reading of the written one.

## Steps

1. Run `hitl baseline`. If it says `complete: true`, skip to step 4.
2. Run `hitl ui` as a background command. It opens a page in the rep's browser and keeps
   running until the rep clicks Finish. Tell the rep:
   "A page just opened in your browser. For each of the 5 prompts, say your answer out loud
   into the first box with your dictation tool, then write it yourself in the second box.
   Click Finish when all 10 are saved." If no browser opens, give the rep the address the
   command prints.
3. When the command exits, it prints the baseline status. Fix each problem it reports:
   - Too short: ask the rep to add more in their own words.
   - Missing punctuation: ask them to turn on auto-punctuation and dictate again.
   - Generative tool: ask them to rewrite that answer themselves.
   To fix an answer, run `hitl ui` again. Saved answers load back in, and each one has a
   Redo button.
4. When it reports `complete: true`, tell the rep the baseline is done and run gtm-voice-profile.

## If the page cannot run

Some agents cannot open a browser or keep a command running. Then collect the answers in chat:

1. For each prompt in `config/prompts.md`, in order, show the prompt.
2. Ask the rep to dictate the answer in any tool with auto-punctuation and paste the
   transcript. Save it exactly as given to `rep-input/spoken/0N.md`:
   ```
   ---
   prompt: N
   mode: spoken
   tool: <their dictation tool>
   ---
   ```
3. Then ask for the written answer to the same prompt (no AI rewrite) and save it to
   `rep-input/written/0N.md` with `mode: written` and `tool:` set to `none`, `grammarly`,
   or `other`.
4. Run `hitl baseline` and fix problems as in step 3 above.

The rep's files are git-ignored. They stay on the rep's machine.
