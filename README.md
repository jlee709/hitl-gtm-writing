# HITL GTM Writing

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

```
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

## Quick start (Claude Code, Codex, Cursor, or any coding agent)

You need Python 3.10 or newer. Macs and most dev machines have it. Check with
`python3 --version`.

1. Get the repo:
   ```
   git clone https://github.com/jlee709/hitl-gtm-writing.git
   cd hitl-gtm-writing
   ```
   Or tell your agent: "Clone https://github.com/jlee709/hitl-gtm-writing and set me up."
2. Open the folder in your agent and say: "Set up my voice baseline."
   The agent reads `AGENTS.md` and runs the right skill.
3. After the baseline, say: "I want to write a LinkedIn post about [topic]."
4. When your draft is ready, say: "Polish drafts/my-post.md."

Try it first on the fictional demo rep:

```
python3 hitl check examples/drafts/sloppy-post.md --root examples
python3 hitl gap examples/drafts/sloppy-post.md --root examples
```

### Install as a Claude Code plugin

```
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
| `gtm-baseline` | Walks you through the 5 prompts, spoken first, then written. Checks length and tools. |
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

Two things are never flagged: casual words you use when you talk ("kinda", "gonna", "got
smoked"), and humor or jokes at your own expense. If "kinda" shows up twice or more in your
spoken answers, the tool leaves it alone in your drafts.

Every rule lives in `config/rules.json`. Edit, add, or delete rules there.

## The CLI

Stdlib Python, no installs. Run from the repo root:

| Command | What it does |
|---|---|
| `python3 hitl baseline` | Checks that the 10 baseline files exist, are long enough, and name their tool. |
| `python3 hitl stats` | Builds `voice/stats.json` from your baseline. |
| `python3 hitl check FILE` | Lists slop flags, tier 1 first. |
| `python3 hitl gap FILE` | Scores 0 to 100 how far a draft is from your target voice (0 = sounds like you). |
| `python3 hitl claims FILE` | Starts a fact-check list. |
| `python3 hitl log ...` | Records each keep, take, or edit decision. |
| `python3 hitl report` | Shows how often you take fixes as-is. Warns over 70%, because at that rate you are rubber-stamping, not writing. |

Add `--json` to any command for the full output.

## Evals

```
python3 evals/run.py
```

| Eval | Pass condition |
|---|---|
| Slop recall | 10 sloppy GTM drafts. Every planted pattern gets flagged. |
| False alarms | 6 clean human drafts. Zero tier 1 flags, at most 2 tier 2 flags per 100 words. |
| Voice gap | Sam's hand-polished post scores at least 15 points closer to his voice than the sloppy one. |
| Edit rate | The report math is right, and the rubber-stamp warning fires only above 70%. |

## Repo layout

```
AGENTS.md            agent entry point: rules and which skill to run
config/              rules.json (slop rules), prompts.md (the 5 baseline prompts)
protocols/           LinkedIn post, cold email, DM/comment, strong opinions (placeholder)
skills/              the 5 skills
hitl/                the CLI (Python, stdlib only)
examples/            Sam, a complete fictional rep: baseline, profile, drafts
evals/               fixtures and the eval runner
rep-input/  voice/  drafts/  sessions/    your data, git-ignored
```

## Privacy

Your baseline answers, profile, drafts and decision log are git-ignored. Nothing leaves
your machine unless your agent sends it to its model provider as part of a normal
conversation.

## Roadmap

- A strong-opinions protocol (placeholder now in `protocols/strong-opinions.md`)
- Prompt sets by role: AE, SDR, marketer, leader
- A local web app on top of the same `hitl/` library
- A team view of decision logs for GTM leaders

## License

MIT. Free to use, fork and adapt for your team. Built by [Justin Wayne Lee](https://github.com/jlee709).
