# Design notes

## What this is for

When several AI tools and sessions work on the same project, they hand work to each other through notes. onrecord is about one property of those notes: whether a later reader can rely on them. It does not try to capture everything or to help recall. It keeps a small record and holds it to rules a script can check.

## Choices

**Plain Markdown in the repository.** The record is reviewed, diffed, branched and backed up with the code. Any tool that can write a file can take part, and nothing has to be running.

**One file, no dependencies, copied into the project.** An agent in a sandbox, a CI job and a person on a new laptop can all run `python3 .onrecord/onrecord.py check` without installing anything. The cost is that upgrades are a re-run of `init` in each project.

**Milestones, not transcripts.** An entry is written when something is decided, finished, reviewed or learned. Recording every turn makes the record long and makes the important entries hard to find. Transcripts are optional and only hold the exchange behind one entry.

**The human is the only source of approval.** Agents read a lot of text that looks like instructions: files, web pages, tool output, earlier entries. The record separates the one thing that carries authority (a quoted statement from the human in a `decision`) from everything else. A review is an opinion until a decision adopts it. A plan is a suggestion until it cites a decision.

**Verified and Unverified instead of a single summary.** The useful question about a piece of work is which claims were checked. Asking the writer to sort them at the time is cheap. Recovering it later is not possible.

**Append-only, checked through git.** Editing an entry is the easiest way for a record to drift, and it is invisible to a reader. Corrections are new entries that name what they supersede, so both versions stay readable. The checker reads git history for this, which means it works wherever the repository is cloned in full.

**A short rules block, a longer reference.** `AGENTS.md` gets a block of about 2,400 characters that an agent reads every session. Templates and field details are in `.onrecord/FORMAT.md` and are read only when an entry is written by hand.

**Generated status.** `STATUS.md` is rebuilt from the entries and is never edited. It puts the things that need a person at the top: reviews without a decision, plans without approval, and problems the checker found.

## Limits

The checker verifies form and consistency. It cannot tell whether a test really passed, whether a transcript is the real conversation, or whether an agent followed a rule that leaves no trace in the files. An agent with write access can also change the tool or the workflow; that shows in git and in `STATUS.md`, and a protected branch stops it, but onrecord does not.

The quote check (`E04`) is stronger than it looks for honest mistakes and weaker than it looks against deliberate ones. Most wrong decisions in practice are paraphrases that harden ("could we maybe" becoming "approved"). Requiring the exact words, and a second file that contains them, catches those.

## Where it came from

An earlier form of this format was used for two weeks on a research project, with ChatGPT and Claude writing 117 entries into one repository. Three things from that use shaped this version:

- The rules were about 34,000 characters, read at the start of every conversation. They are now a block of about 2,400.
- Setup took 16 manual steps across GitHub settings and each AI app. It is now one command.
- The part that paid for itself was the checker: it kept catching plans that cited no decision. That check is now the centre of the tool.
