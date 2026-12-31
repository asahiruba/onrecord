# Rules

What `onrecord check` reports, why, and how to fix it. Errors (`E`) make the command exit with status 1. Warnings (`W`) do not, unless you pass `--strict`.

## How to fix an entry

Entries are append-only once committed, so there are two cases.

- **Not committed yet:** edit the file.
- **Already committed:** write a new, correct entry and list the old id in its `supersedes`. A superseded entry is no longer checked for its content (it is still scanned for secrets), so this is how every committed mistake is fixed. Both versions stay readable, and the timeline shows the old one struck through.

## E01: the header is wrong

Every entry starts with front matter that has `id`, `type`, `title`, `by` and `date`.

- `id` matches the file name and looks like `20260131T0915-k3p9`.
- `type` is `work`, `decision`, `review`, `note` or `checkpoint`.
- `date` is ISO 8601, for example `2026-01-31T09:15+09:00`.
- `by` names the tool that wrote the content, for example `{tool: Claude Code, model: claude-opus}`. Use `{tool: human}` for entries you write yourself.
- No two entries share an id, and topic folders use lowercase letters, digits and hyphens.

A file whose header cannot be read at all, or whose name and `id` disagree, cannot be superseded by id. Ask the human: the fix is a commit that corrects or removes the file, accepted through `allowed_edits` (see E07).

## E02: a required section is missing or blank

| Type | Required sections |
|---|---|
| work | Request, Done, Verified, Unverified, Open |
| decision | Decision, Quote |
| review | Findings |
| note | Content, Sources |
| checkpoint | State, Open, Planned |

A section with nothing to state says `None`. A blank section is an error, because blank cannot be told apart from forgotten.

**Why Verified and Unverified are separate.** "It works" can mean "I ran it" or "it should". The next reader cannot tell which, so the writer has to. Under Verified goes what was run or observed, with the command or the number. Everything else that is asserted goes under Unverified, and `STATUS.md` keeps listing it until a later checkpoint.

## E03: a decision has no quote

A `decision` entry has a blockquote with the human's exact words under `## Quote`.

```markdown
## Quote
> Do the per-channel threshold. Leave dropped.csv as it is.
```

**Why.** "The user agreed" is the agent's reading of what happened. The quote is what happened. If there are no words to quote, there was no decision: write a `note` instead, or ask.

## E04: the quote is not in the transcript

If `<id>.transcript.md` exists next to a decision, every quote must appear in it. Whitespace and line breaks are ignored; wording is not.

**Fix:** quote the words that were said.

## E05: a planned item cites no decision

Each item under `## Planned` in a checkpoint contains the id of a `decision` entry.

```markdown
## Planned
- Make the threshold per-channel (20260210T1125-d4hz)
```

**Why.** A suggestion written into a plan becomes an instruction for the next agent. Items without a decision are listed in `STATUS.md` as not approved.

Only the latest checkpoint of each topic is checked, because that is the one `STATUS.md` shows.

**Fix:** get the decision and record it, then write a new checkpoint that cites it. If there is no decision, write a new checkpoint with the item under `## Open` as a fact ("the full run has not been done").

## E06: a reference points nowhere

Every id in `refs` and `supersedes` belongs to an existing entry.

## E07: an existing entry was modified or deleted

Entries and transcripts are append-only once committed. The checker reads git history and also flags uncommitted edits.

**Fix for an uncommitted edit:** `git checkout -- <file>`, then write a new entry with `supersedes: [<old id>]`.

**Fix for a committed edit:** the history cannot be unedited, so a human decides. Either restore the original content in a new commit and accept both commits, or accept the edit as it is. To accept a commit, add its hash to `allowed_edits` in `.onrecord/config.json`:

```json
{ "allowed_edits": ["7c10cf9"] }
```

That file is under `.onrecord/`, which agents are told not to touch, and `STATUS.md` shows when it last changed.

## E08: a secret is in the record

Private keys, cloud access keys, GitHub tokens, API keys and Slack tokens are errors. Remove the secret and rotate the credential: it is in git history now.

## E09: a review names no target

A `review` lists the entries it reviews in `refs`, or a path or URL in `target`.

## E10: a decision written by an agent that was working for another agent

An entry has `delegated_by` when an agent, not the human, handed over the task. Such an entry cannot be a `decision`, and it does not count as approval for a plan (E05) or a review.

**Why.** When a lead agent briefs another one, the briefing often has a "Decisions" list. The second agent never heard the human, so it cannot quote them.

**Fix:** write a `note` or `work` entry that supersedes it, with the question under `## Open`. The agent that talks to the human records the decision.

The checker only sees what the entry says. An agent that leaves out `delegated_by` is not caught, except that the quote may not be the human's.

## Warnings

| Code | Meaning |
|---|---|
| W01 | A hash in `commits` is not a commit in this repository. |
| W02 | An artifact has a `path` that does not exist, or has neither a `path` nor an https `url`. |
| W03 | A Markdown file in a topic folder is not named like an entry. It is ignored. |
| W04 | The git history is shallow, so E07 cannot see everything. In GitHub Actions, use `fetch-depth: 0`. |
| W05 | A line looks like `password: ...` or `token = ...` with a real value. Check it. |
| W06 | A planned item cites a decision that a later entry superseded. |

## What is not checked

- Whether a "Verified" item is true.
- Whether a transcript is the real conversation.
- Whether an agent acted on a review finding before a decision adopted it.

These are in the rules the agent reads (`AGENTS.md`), and the record makes them visible to you, but no script can settle them.
