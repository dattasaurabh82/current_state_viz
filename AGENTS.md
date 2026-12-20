# Rules for agents working in this repo

Read this first, then [docs/SPEC.md](docs/SPEC.md), [docs/TOOL.md](docs/TOOL.md) and [schema/data.schema.json](schema/data.schema.json). Your package is one row in [docs/WORK_PACKAGES.md](docs/WORK_PACKAGES.md).

## Scope

1. **Do one package.** Touch only the files your package names.
2. **The spec decides.** If the spec is unclear or wrong, stop and say so. Do not guess and do not change the spec.
3. **Nothing by hand.** No number, date, mood name or year is typed into the page or the tool. Everything comes from the data or from the year's config file.
4. **The template knows no year.** `template/` must work for any year without edits.

## Code

1. **Python runs through uv.** Standard library only. Do not run `uv init` or `uv add`, and write no version pins. The entry point is `main.py` in the repo root, the modules live in `tool/`. There is no `pyproject.toml` yet, so run with `uv run main.py`.
2. **The page has no build step.** Plain HTML, CSS and JavaScript modules. No framework, no package manager, no chart library, no web font.
3. **CSS variables carry the names of the Figma variables** listed in the spec.
4. **Tests come with the code.** A package without its test is not done.

## Secrets

1. **Never print, log or commit a key or a token.**
2. **Read the Dropbox keys at run time** from the environment or from the file `.env` in the repo folder, through `tool/keys.py`.
3. **Do not open `.env` files** to look at them. Code may read them, you may not show them.

## Git

1. **Do not commit, push, pull or reset** unless the lead tells you to.
2. **Commit messages are one plain line** about the change. No tool names, no co-author lines.
3. **Delete what you made for testing.** No scratch files stay in the repo.

## Writing

1. **No em dashes and no middle dots,** in code, comments, docs and page text.
2. **Plain short sentences.** Explain as you would to a person.
3. **Docs follow the house style:** one line per paragraph, every code fence has a language, file names are real relative links, diagrams are Mermaid, open items are checkboxes.

## Report

At most 15 lines: what you changed, the test result, and anything you were unsure about. Include the output of `git diff --stat`.
