# Contributing

Thanks for looking. Issues and pull requests are welcome.

## Ground rules

- **One file, standard library only.** `onrecord.py` is copied into every project that uses it, so it has to run on a bare Python 3.9.
- **Both languages.** Messages, headings and the texts written by `init` exist in English and Japanese. A change to one needs the other.
- **Rules need a mechanical check.** A new rule code is added only when a script can decide it from the files and git history. Guidance that cannot be checked belongs in the `AGENTS.md` block, and that block should stay short.
- **Generated output is deterministic.** `status` must write the same bytes for the same input.

## Develop

```sh
python3 -m unittest discover -s tests        # all tests, no dependencies
python3 onrecord.py check                    # this repository's own record
```

Tests create temporary projects and git repositories, and need `git` on the path.

To regenerate the README image:

```sh
python3 onrecord.py check --root path/to/a/demo/project | python3 assets/render_terminal.py "onrecord check" > assets/check.svg
```

## This repository keeps its own record

Work on onrecord is recorded in `record/` with onrecord. If you use an AI agent here, it will read `AGENTS.md` and do the same. Pull requests from people do not need entries.
