# onrecord

**Put your AI's work on the record.** An append-only work log for AI agents, where nothing counts as approved until your own words are in it, and a checker that enforces that.

[日本語の README](README.ja.md)

![onrecord check catching an edited record, a quote that is not in the transcript, and a plan nobody approved](assets/check.svg)

## The problem

AI agents write notes for the next session: handoff files, memory, summaries. Those notes drift from what happened, in three ways.

- **"The user approved this."** The agent took a maybe, or a suggestion in a review, and wrote it down as a decision.
- **"Verified."** The agent wrote the code and assumed it works. Nobody ran it.
- **History gets tidied.** An earlier entry is edited to match the current story, and the reason for a past choice is gone.

The next agent, or the next AI tool, reads those notes as fact. Memory tools make this faster. They do not make it more true.

onrecord is a small format and a checker for it. It is plain Markdown in your repository, written by the agents and verified by a script.

## What it enforces

| | Rule | How the checker knows |
|---|---|---|
| 1 | **Append-only.** Entries are never edited or deleted; corrections are new entries that say what they supersede. | git history (`E07`) |
| 2 | **Only the human decides.** A decision quotes the human's exact words. | The quote must exist, and must appear in the saved transcript when there is one (`E03`, `E04`). An agent that got the task from another agent cannot write one (`E10`) |
| 3 | **Verified means checked.** Every piece of work lists what was actually run or observed, apart from what is only asserted. | Both sections must be present and filled in (`E02`) |
| 4 | **Plans need approval.** A planned item cites the decision behind it. | The id must point to a decision (`E05`) |
| 5 | **Reviews are opinions.** A review stays "waiting" until a decision takes it up. | Shown in `STATUS.md` |
| 6 | **No secrets.** | Keys and tokens are detected (`E08`) |

The same script writes `STATUS.md`: what is waiting for you, what is still unverified, and where each topic stands. That is the one file an agent reads at the start of a session.

## Quick start

You need Python 3.9 or later and git. Nothing else is installed.

```sh
git clone https://github.com/asahiruba/onrecord
python3 onrecord/onrecord.py init path/to/your/project
```

`init` adds these to your project, and changes nothing else:

```text
AGENTS.md                      a short rules block (about 3,200 characters), added to your file if you have one
CLAUDE.md, GEMINI.md           pointers to AGENTS.md, only if you have none
.onrecord/onrecord.py          a copy of the tool, so agents and CI need no install
.onrecord/FORMAT.md            the full format, read only when needed
.onrecord/config.json
.github/workflows/onrecord.yml checks every push and keeps STATUS.md current
record/STATUS.md
```

On Windows, use `python` or `py` where this page says `python3`, and pass `--cmd "python .onrecord/onrecord.py"` to `init`.

Commit them and work as usual. An agent that reads `AGENTS.md` will start keeping the record. For Japanese rules and headings, add `--lang ja`. To upgrade later, pull this repository and run `init` again.

## What an entry looks like

```markdown
---
id: 20260210T0915-k3p9
type: work
title: Add an outlier filter to the preprocessing script
by: {tool: Claude Code, model: claude-opus}
date: 2026-02-10T09:15+09:00
---
## Request
Remove obvious outliers from the temperature logs before averaging.
## Done
Added `filter_outliers()` to `src/preprocess.py`.
## Verified
- Ran it on `sample_100.csv`: 1 of 100 rows dropped, the 85 °C spike at 03:12.
- `pytest tests/test_preprocess.py`: 6 passed.
## Unverified
- Behaviour on the full 40-file data set.
## Open
- The filter has not been run on the full data set.
```

There are five types: `work`, `decision`, `review`, `note` and `checkpoint`. A decision looks like this:

```markdown
## Decision
Adopt finding 1 (per-channel threshold). Do not adopt finding 2.
## Quote
> Do the per-channel threshold. Leave dropped.csv as it is, I only ever look at the latest run.
```

## Commands

```sh
python3 .onrecord/onrecord.py new work --topic sensor-filter --title "Add an outlier filter" --by "Claude Code/claude-opus"
python3 .onrecord/onrecord.py check      # exit 1 on errors; --json for machines
python3 .onrecord/onrecord.py status     # regenerate record/STATUS.md and the timelines
python3 .onrecord/onrecord.py report     # an AI use statement, built from the record
```

`report` lists which tools were used, every decision with the human's words, and what is still unverified. It is meant for places that ask you to disclose how you used AI: a thesis, a paper, a client handover.

If you would rather have an `onrecord` command, `pip install git+https://github.com/asahiruba/onrecord` works too.

## Which agents

Agents with a shell (Claude Code, Codex, Gemini CLI and others that read `AGENTS.md`) can run `new` and `check` themselves.

Chat apps that can write to a GitHub repository can keep the record too: they write the files by hand from `.onrecord/FORMAT.md`, and the GitHub Actions workflow runs the check. See [docs/chat-apps.md](docs/chat-apps.md), including the safety notes.

Several agents at once, as in [Paseo](https://paseo.sh) or with git worktrees: see [docs/paseo.md](docs/paseo.md) for setup, handoffs and merging.

What has been tried so far: an earlier version of this format ran on a real research project for two weeks, with 117 entries written by ChatGPT and Claude. This version is covered by its test suite and is used to keep this repository's own record in [`record/`](record/STATUS.md). It has not yet been tried with every agent listed above.

## What it cannot do

- **It checks form and consistency, not truth.** It can tell that a "Verified" list exists, not that the test really passed.
- **A transcript is written by the agent too.** The quote check catches paraphrase and drift. It does not stop an agent that fabricates both files.
- **Append-only depends on git.** Someone who can rewrite history can get around it. Protect the main branch.
- **Agents can ignore instructions.** The checker catches the result afterwards, in CI. It does not prevent the write.

Details and the reasoning are in [docs/design.md](docs/design.md). Each rule, with examples and fixes, is in [docs/rules.md](docs/rules.md).

## How it differs from agent memory tools

Memory tools capture sessions automatically and help an agent recall them. onrecord does not do that. It records far less (milestones only) and holds it to rules, so that what is there can be relied on. The two work together: a memory tool for recall, onrecord for what was decided and what was proven.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). The tool is one file with no dependencies, and the tests run with `python3 -m unittest discover -s tests`.

## License

[MIT](LICENSE)
