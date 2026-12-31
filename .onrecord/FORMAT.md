# onrecord format

Reference for writing entries by hand. `python3 onrecord.py new` writes these skeletons for you, and `python3 onrecord.py check` tells you what is wrong.

## Files

```text
record/
  STATUS.md                      generated: where things stand
  <topic>/
    INDEX.md                     generated: timeline of the topic
    <id>.md                      one entry
    <id>.transcript.md           optional: the raw exchange behind the entry
```

- `<topic>` is lowercase letters, digits and hyphens.
- `<id>` is `YYYYMMDDTHHMM-xxxx`: local date and time, then four random lowercase letters or digits. Entries sort by id.

## Front matter

```yaml
---
id: 20260131T0915-k3p9          # same as the file name
type: work                      # work | decision | review | note | checkpoint
title: Add outlier filter to the preprocessing script
by: {tool: Claude Code, model: claude-opus}   # who wrote the content
date: 2026-01-31T09:15+09:00    # ISO 8601 with offset
refs: []                        # entries this one builds on, reviews or decides
supersedes: []                  # entries this one corrects
commits: []                     # code commits made for this entry
artifacts: []                   # files produced: [{name: ..., path: ...}] or [{name: ..., url: https://...}]
delegated_by: Claude Code       # only when an agent, not the human, gave you the task
topic_title: Sensor log preprocessing   # first entry of a topic only
---
```

`id`, `type`, `title`, `by` and `date` are required. Leave the others out when empty. A review may use `target: <path or URL>` instead of `refs`.

## Sections by type

Use these `## ` headings. Write `None` when a section has nothing to state; do not leave it blank.

### work

```markdown
## Request
What the human asked for, in a sentence or two.
## Done
What you did.
## Verified
- What you ran or observed, and how (command, result, number).
## Unverified
- What you assert but did not check.
## Open
- Facts about what is left. Not suggestions.
```

Optional: `## Context` (how the request changed along the way) and `## Choices` (choices you made inside the task, and why).

### decision

```markdown
## Decision
What was decided.
## Quote
> The human's exact words.
```

Put the reviews or entries being decided in `refs`. If you save the exchange as `<id>.transcript.md`, the checker confirms the quote appears in it.

### review

```markdown
## Findings
1. [major] Finding, with the reason.
2. [minor] ...
```

Name the target in `refs` or `target`. Do not change the thing you review.

### note

```markdown
## Content
What you found out.
## Sources
- Where it comes from.
```

### checkpoint

```markdown
## State
Where the topic stands.
## Open
- What is left.
## Planned
- What will be done next, with the decision id: 20260131T0930-a1b2
```

STATUS.md shows the latest checkpoint of each topic, then what happened after it.

## Fixing an entry

Not committed yet: edit the file. Already committed: write a new entry and list the old id in `supersedes`. A superseded entry is no longer checked for its content.

## What the checker reports

| Code | Meaning |
|---|---|
| E01 | Front matter is missing or wrong (id, type, date, by, duplicate id, topic name) |
| E02 | A required section is missing or blank |
| E03 | A decision has no quote of the human |
| E04 | A quote does not appear in the transcript |
| E05 | A planned item cites no decision |
| E06 | `refs` or `supersedes` points to an entry that does not exist |
| E07 | An existing entry or transcript was modified or deleted |
| E08 | A secret (key, token, private key) is in a record |
| E09 | A review names no target |
| E10 | A decision was written by an agent working for another agent |
| W01-W06 | Warnings: unknown commit, missing artifact, stray file, shallow git history, possible secret, superseded decision |

Errors make `python3 onrecord.py check` exit with status 1. Warnings do not, unless you pass `--strict`.
