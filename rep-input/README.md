# Rep input

Your voice baseline lives here. Everything in `spoken/` and `written/` is git-ignored, so
it stays on your machine.

## The easy way

Run `python3 hitl ui`. A page opens in your browser and saves every answer here for you.
The rest of this file explains the format, if you would rather make the files by hand.

## What goes here

Answer the 5 prompts in `config/prompts.md` twice:

1. `spoken/01.md` to `spoken/05.md`: say the answer out loud in any dictation tool, then
   paste the transcript. Do the spoken set first.
2. `written/01.md` to `written/05.md`: write the answer yourself. Spell check and Grammarly
   corrections are fine. No ChatGPT, Claude, or AI rewrite.

Minimum length: 150 words spoken, 120 words written.

## File format

```
---
prompt: 1
mode: spoken
tool: wispr-flow
---
Paste the transcript here, exactly as the tool gave it to you.
```

For written files, use `mode: written` and set `tool:` to `none` or `grammarly`.

## Dictation tools that work

Any tool that adds punctuation: Wispr Flow, macOS dictation, Otter, or a phone voice memo
with a transcript. Leave the "um"s in. The CLI strips them.

## Check your files

```
python3 hitl baseline
```

See `examples/rep-input/` for a complete fictional set.
