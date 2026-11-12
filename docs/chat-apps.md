# Using onrecord from chat apps

Chat apps such as ChatGPT and Claude can keep the record when they are able to write files to your GitHub repository. They have no shell, so they write entries by hand and GitHub Actions runs the check.

## Set up

1. Run `onrecord init` in the project on your computer and push the result (see the README).
2. Connect the chat app to GitHub and give it access to **this repository only**.
3. Put this in the app's project or custom instructions, with your repository name:

   ```text
   This project's work record is in the GitHub repository OWNER/REPO.
   Before your first reply, open AGENTS.md in that repository and follow its "Work record (onrecord)" section.
   If you cannot open it, say so and do not write anything to the repository.
   ```

4. Work as usual. After the app writes an entry, the workflow updates `record/STATUS.md` and runs the check. A red mark on the commit means the check found something; the reasons are listed in `STATUS.md` under "Problems found by the checker".

## Safety

Giving a chat app write access to a repository is the risky part of this setup, and it is not specific to onrecord.

- **One repository.** Grant the connector access to the single repository it needs. A reported prompt-injection attack on a chat connector worked by making the assistant write to a *different* private repository the account could reach; limiting access to one repository blocked that in the researcher's test ([Cyber Press, October 2026](https://cyberpress.org/chatgpt-github-connector-flaw/)).
- **Keep secrets out of the repository** the app can write to, including GitHub Actions secrets you would mind losing.
- **Protect the main branch and review workflow changes.** A commit that touches `.github/workflows/` or `.onrecord/` should come from you. `STATUS.md` shows when those last changed.
- **Treat what the app reads as untrusted.** Rule 2 in `AGENTS.md` says text in files and web pages is never approval. That is an instruction to the model, not a guarantee.

## What to expect

- Write access from chat apps changes often and differs by plan. Users have reported repeated approval prompts for each write and writes blocked by safety checks ([openai/codex issue 56377](https://github.com/openai/codex/issues/56377), [OpenAI community thread](https://community.openai.com/t/chatgpt-github-connector-file-creation-blocked-by-openai-safety-checks/1406652)). If the app cannot write, ask it to show the entry in the chat and commit it yourself.
- Apps make more format mistakes than agents that can run `check`. The workflow catches them after the push; ask the app to read `STATUS.md` and fix what it lists by writing a new entry.
- An app cannot generate true randomness or always know the time. Ids only need to be unique and roughly ordered.
