# HITL GTM Writing: sales writing that sounds like you

Writing skills for sales and GTM teams. They flag AI slop in your LinkedIn posts, cold
emails and DMs, compare each draft with how you talk, and suggest one small fix at a time.
You decide every edit. HITL means human in the loop.

Free and MIT licensed. No API key, no account, and your writing stays on your machine.
Built and maintained by [Justin Wayne Lee](https://github.com/jlee709).

## Why this exists

GTM leaders are tired of the same post on repeat: an em dash, "It's not X. It's Y.", three
one-line fragments, a rocket emoji and "Agree?". Buyers skim past it. AI tools make that
post faster to produce. This repo makes it faster to write a better one yourself.

## How it works

```text
1. Baseline     Answer 5 prompts out loud, then the same 5 in writing.   (once, ~30 min)
2. Profile      The tool compares how you talk with how you write.       (once)
3. Protocol     Before a new piece, answer 3-5 questions out loud.       (each piece)
4. You write    Any tool you like. Grammarly is fine.                    (each piece)
5. Polish       Top 5 flags, one at a time. You decide each fix.         (each piece)
6. Fact check   Every number and customer claim, confirmed by you.       (each piece)
```

Most people write stiffer than they talk. The baseline catches that. When the demo rep
"Sam" talks, he says "we got smoked on price". When he writes, he says "pricing was cited
as the primary reason for the loss". The polish step pushes drafts back toward the spoken
version, while keeping the structure that writing adds.

## Quick start

You need two things:

- A coding agent: Claude Code, Codex, Cursor, or similar.
- Python 3.10 or newer. Check with `python3 --version`. Tested on Python 3.13 and macOS.
  On Windows, type `py` where this README says `python3`.

### Install with one prompt

Copy this prompt and paste it into your agent. It works in Claude Code, Codex, Cursor and
other coding agents.

```text
Set up HITL GTM Writing for me (https://github.com/jlee709/hitl-gtm-writing).

1. Clone the repo into ~/hitl-gtm-writing, unless I name another folder. If git is not
   installed, download and unzip
   https://github.com/jlee709/hitl-gtm-writing/archive/refs/heads/main.zip instead.
2. Check Python with `python3 --version` (on Windows, `py --version`). It must be 3.10 or
   newer. If it is missing or too old, tell me how to install it for my computer and stop.
3. In the repo folder, run `python3 evals/run.py`. Every line should say PASS. If one
   fails, show me the output and stop.
4. Read AGENTS.md and follow its rules for the rest of this session. Skills live in
   skills/<name>/SKILL.md.
5. Run the gtm-baseline skill. Start `python3 hitl ui` as a background command so the
   baseline page opens in my browser, then tell me what to do on the page.

Do not write or edit any of my answers. I am the writer.
```

To come back later, open your agent and paste:

```text
Open my ~/hitl-gtm-writing folder, read AGENTS.md, and help me with my next piece.
```

### Or set it up by hand

1. Get the repo:
   ```bash
   git clone https://github.com/jlee709/hitl-gtm-writing.git
   cd hitl-gtm-writing
   ```
2. Open the folder in your agent and say: "Set up my voice baseline."
   A page opens in your browser. Answer each prompt out loud, then in writing, and click
   Finish. You can also open the page yourself with `python3 hitl ui`.
3. After the baseline, say: "I want to write a LinkedIn post about [topic]."
4. When your draft is ready, say: "Polish drafts/my-post.md."

To see it work before you record anything, run the check on the fictional demo rep:

```bash
python3 hitl check examples/drafts/sloppy-post.md --root examples
```

You get one line per flag, tier 1 first, with a short fix under each one:

```text
T1  em-dash          L3   "—"
T1  not-x-its-y      L3   "It's not. It's"
T1  reveal           L5   "The secret? E"
T2  engagement-bait  L22  "Agree?"
```

### Install as a Claude Code plugin

```text
/plugin marketplace add jlee709/hitl-gtm-writing
/plugin install hitl-gtm-writing@hitl-gtm
```

The skills then work in any folder. Your data (`rep-input/`, `voice/`, `drafts/`,
`sessions/`) goes in the folder you work from.

### claude.ai or other chat apps (limited mode)

Upload a skill folder from `skills/` along with `config/rules.json` and the `protocols/`
files. Chat apps cannot run the CLI, so the model applies the rules by reading them. Flags
are less consistent in this mode. Use a coding agent for the full loop.

## The skills

| Skill | What it does |
|---|---|
| `gtm-baseline` | Opens the baseline page: each prompt spoken first, then written. Checks length and flags answers written with an AI tool. |
| `gtm-voice-profile` | Builds `voice/profile.md`: what to keep from how you talk, what to borrow from how you write, what to drop. |
| `gtm-protocol` | Asks the questions for a LinkedIn post, cold email, or DM. Turns your spoken answers into an outline. You write the draft. |
| `gtm-polish` | Top 5 flags, one card at a time, each with a short fix in your words. Saves a v2 with only the fixes you accepted. |
| `gtm-fact-check` | Lists every claim in a table. You mark each one: source, soften, or cut. |

## What gets flagged

Nothing is blocked. Every rule is a flag, and the tier says how sure the tool is.

| Tier | Meaning | Examples |
|---|---|---|
| 1 | Obvious AI tell. Always shown first. | em dash, "It's not X. It's Y.", "Here's the thing:", "Let that sink in.", "The secret? ...", emoji bullets, stacked one-line fragments, "game-changer", "hope this email finds you well" |
| 2 | Depends on context. Your agent reads the line before it shows the flag. | "faster, smarter, better" (but not a real list like "SDRs, AEs, and CSMs"), hedges, filler words, passive voice, "studies show", "Agree?" |
| 3 | Voice drift, measured against your own baseline. | words you never use when you talk, sentences far longer than yours, no contractions when you always use them |

Your own habits are protected. If a casual word like "kinda" shows up twice or more in your
spoken answers, the CLI stops flagging it in your drafts. The polish step also never raises
jokes or lines where you poke fun at yourself.

Every rule lives in `config/rules.json`. Edit, add, or delete rules there.

## What this is not

- It is not a grammar checker. Keep Grammarly for that.
- It is not an AI detector. It names patterns a person can check, and it never guesses who
  wrote the text.
- It works in English only.
- The rules are pattern matches. They miss some slop and flag some good lines, which is why
  your agent reviews tier 2 flags before showing them.
- The voice gap score is a rough guide, not a grade.

## Privacy

Your baseline answers, profile, drafts and decision log are git-ignored. Nothing leaves
your machine unless your agent sends it to its model provider as part of a normal
conversation.

## Help and contributing

- Questions or bugs: [open an issue](https://github.com/jlee709/hitl-gtm-writing/issues).
- Seen a slop pattern we miss? Open an issue with the line and where you saw it. You don't
  need to write code to help.
- Code changes: open a pull request. Run `python3 evals/run.py` first. All evals must pass.

## Roadmap

- A strong-opinions protocol (placeholder now in `protocols/strong-opinions.md`)
- Prompt sets by role: AE, SDR, marketer, leader
- A local web app on top of the same `hitl/` library
- A team view of decision logs for GTM leaders

## For developers

### The CLI

Stdlib Python, no installs. Run from the repo root:

| Command | What it does |
|---|---|
| `python3 hitl baseline` | Checks that the 10 baseline files exist and are long enough, and flags answers written with an AI tool. |
| `python3 hitl ui` | Opens the baseline page in your browser. Saves each answer to `rep-input/`. Stops when you click Finish. |
| `python3 hitl stats` | Builds `voice/stats.json` from your baseline. |
| `python3 hitl check FILE` | Lists slop flags, tier 1 first. |
| `python3 hitl gap FILE` | Scores 0 to 100 how far a draft is from your target voice (0 = sounds like you). |
| `python3 hitl claims FILE` | Starts a fact-check list. |
| `python3 hitl log ...` | Records each keep, take, or edit decision. |
| `python3 hitl report` | Shows how often you take fixes as-is. Warns over 70%, because at that rate you are rubber-stamping, not writing. |

Add `--json` to any command for the full output, and `--root DIR` when your data folders
live somewhere else.

### Evals

```bash
python3 evals/run.py
```

| Eval | Pass condition |
|---|---|
| Slop recall | 11 sloppy GTM drafts. Every planted pattern gets flagged. |
| False alarms | 7 clean human drafts. Zero tier 1 flags, at most 2 tier 2 flags per 100 words. |
| Voice gap | Sam's hand-polished post scores at least 15 points closer to his voice than the sloppy one. |
| Edit rate | The report math is right, and the rubber-stamp warning fires only above 70%. |
| Baseline page | The page reads all 5 prompts, saves an answer with the right front matter, and rejects bad input. |

### Repo layout

```text
AGENTS.md            agent entry point: rules and which skill to run
config/              rules.json (slop rules), prompts.md (the 5 baseline prompts)
protocols/           LinkedIn post, cold email, DM/comment, strong opinions (placeholder)
skills/              the 5 skills
hitl/                the CLI (Python, stdlib only)
examples/            Sam, a complete fictional rep: baseline, profile, drafts
evals/               fixtures and the eval runner
rep-input/  voice/  drafts/  sessions/    your data, git-ignored
```

## License

MIT. Free to use, fork and adapt for your team. Built by [Justin Wayne Lee](https://github.com/jlee709).
