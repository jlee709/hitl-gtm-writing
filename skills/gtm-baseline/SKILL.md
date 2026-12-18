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

1. Run `hitl baseline`. It lists which of the 10 files exist and what is wrong with each.
2. For each missing spoken answer, in order:
   1. Show the prompt from `config/prompts.md`.
   2. Tell the rep to open any dictation tool with auto-punctuation (Wispr Flow, macOS
      dictation, Otter, a phone voice memo with transcript). Talk for 1 to 2 minutes. Do not
      stop to fix mistakes.
   3. Ask them to paste the transcript. Save it exactly as given to `rep-input/spoken/0N.md`
      with this front matter:
      ```
      ---
      prompt: N
      mode: spoken
      tool: <their dictation tool>
      ---
      ```
3. When all 5 spoken answers exist, do the written set with the same prompts. Tell the rep:
   write it yourself. Spell check and Grammarly corrections are fine. No ChatGPT, Claude, or
   AI rewrite. The rep can write in their own editor and save the file, or paste it here.
   Save to `rep-input/written/0N.md` with `mode: written` and `tool:` set to what they used
   (`none`, `grammarly`).
4. Run `hitl baseline` again and fix each problem it reports:
   - Too short: ask the rep to add more in their own words.
   - Missing punctuation: ask them to turn on auto-punctuation and dictate again.
   - Generative tool: ask them to rewrite that answer themselves.
5. When it reports `complete: true`, tell the rep the baseline is done and run gtm-voice-profile.

The rep's files are git-ignored. They stay on the rep's machine.
