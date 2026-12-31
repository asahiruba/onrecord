# Using onrecord with Paseo

[日本語](paseo.ja.md)

[Paseo](https://paseo.sh) runs several coding agents side by side, often each in its own git worktree. onrecord needs no plugin for it: the agents read `AGENTS.md` and `CLAUDE.md` in the repository, whichever app starts them. This page covers what changes when more than one agent writes the record.

## Set up

1. Run `init` in the repository you open in Paseo (see the [README](../README.md)).
2. Commit **and push** the result. A new worktree only has what is in the branch it starts from.

   ```sh
   git add -A && git commit -m "Add onrecord" && git push
   ```

3. Start a new agent session. Sessions that were already open have not read the rules.

## Handing work to another agent

Talk to one agent about decisions, and let that one record them. When it hands work over (`/paseo-handoff`, subagents), the other agent knows only what the briefing says. Ask for the handoff like this:

```text
/paseo-handoff Implement the filter in a new worktree. First commit and push the record
entries it builds on. In the briefing, give the onrecord topic and those entry ids, and say
that the request comes from you, an agent: the other agent uses --delegated-by and writes no
decision.
```

The other agent then writes its entry with:

```sh
python3 .onrecord/onrecord.py new work --topic sensor-filter --title "Add the filter" \
  --by "Codex/gpt" --refs 20260210T0915-k3p9 --delegated-by "Claude Code"
```

Questions only you can settle end up under `## Open` in that entry, and you decide them in the conversation with the first agent.

**Push before you hand over.** `paseo run --base main` prefers the remote branch, so entries you have not pushed are missing in the new worktree. To start from local commits, use `--base refs/heads/main`.

## Merging and archiving

- Agents commit only their entries. `status` does not write in a worktree, so `STATUS.md` does not conflict when branches are merged.
- After a merge you push to GitHub, the workflow updates `STATUS.md`. After a local merge, run `python3 .onrecord/onrecord.py status` in the main checkout and commit.
- Merge before you archive a workspace. Paseo refuses to archive while an entry is uncommitted. Do not answer that with `--force`: the entry would be deleted.

## Repeating work

For schedules and loops, add "write one entry when you finish, not one per round" to the prompt.

## What has been tried

On 2026-12-31, with the Paseo 0.23.2 daemon and CLI on Linux: a lead agent wrote and committed an entry, two agents in separate worktrees each wrote a delegated entry at the same time, both branches were merged, and the check passed. The missing unpushed entry and the refused archive above were seen in the same run.

The agents in that test were stand-ins that ran fixed commands. How well a particular model follows the rules in `AGENTS.md` was not tested, nor were the desktop and mobile apps, macOS or Windows.
