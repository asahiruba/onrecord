# Changelog

## 0.2.0 (2026-12-31)

For several agents working at once, for example under Paseo or with git worktrees. To upgrade a project, run `init` again.

- `delegated_by` in an entry, and `new --delegated-by`: says that an agent, not the human, handed over the task.
- E10: a delegated entry cannot be a `decision`. It no longer counts as approval for a plan or a review either.
- `status` does not write in a linked git worktree, because generated files changed on two branches conflict when merged. `status --print` shows the current state there; `status --force` writes anyway.
- The rules block in `AGENTS.md` has a section on handing over work, loops and worktrees.
- The GitHub Actions workflow no longer fails when two merges land close together.
- New guide: [docs/paseo.md](docs/paseo.md) ([Japanese](docs/paseo.ja.md)).

## 0.1.0 (2026-11-13)

First version.

- `onrecord init`: sets up a project (rules block in `AGENTS.md`, a copy of the tool in `.onrecord/`, a GitHub Actions workflow). Safe to re-run; re-running upgrades.
- `onrecord new`: writes an entry skeleton with a valid id.
- `onrecord check`: rules E01 to E09 and warnings W01 to W06.
- `onrecord status`: generates `STATUS.md` and a timeline per topic.
- `onrecord report`: builds an AI use statement from the record.
- English and Japanese rules, headings and messages.
