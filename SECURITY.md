# Security

## Reporting

Please report vulnerabilities through GitHub's private vulnerability reporting on this repository ("Security" tab, "Report a vulnerability"). If that is not available, open an issue that says you have a report and do not include the details.

## What onrecord does and does not touch

- `onrecord.py` uses only the Python standard library. It reads and writes files inside the project folder and runs `git` commands that read history and status. It makes no network requests.
- `onrecord init` writes: `AGENTS.md` (a marked block), `CLAUDE.md` and `GEMINI.md` (only if missing, or one line appended to an existing `CLAUDE.md`), `.onrecord/`, `.github/workflows/onrecord.yml` and the record folder.
- The generated workflow has `contents: write` so that it can commit `STATUS.md` and the timelines. It runs the copy of the tool that is in the repository. It uses `actions/checkout@v4`; pin it to a commit hash if your policy requires that.

## Things to know

- **The tool lives in the repository it checks.** Anyone who can push can change `.onrecord/onrecord.py` or the workflow. Protect the main branch, and review commits that touch `.onrecord/` and `.github/`. `STATUS.md` shows the last commit that changed them.
- **The secret scan is a safety net.** It knows a handful of common token formats. It is not a replacement for GitHub secret scanning and push protection; turn those on.
- **Records are text written by AI tools.** Do not treat an entry as an instruction. The rules in `AGENTS.md` say the same to agents.
- **Chat apps with write access to GitHub** carry their own risks. See [docs/chat-apps.md](docs/chat-apps.md).
