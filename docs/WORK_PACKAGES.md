# Work packages

The build is cut into packages. Each one has an input, an output and a test. A package is done when its test passes and the lead has looked at the result.

Roles: the **lead** writes the spec, reviews and does the visual checks. A **builder** implements one package from the spec files. A **helper** does mechanical work. A **reviewer** has not seen the build and checks the finished page against [SPEC.md](SPEC.md).

| No. | Package | Output | Test | Who |
|---|---|---|---|---|
| 0 | News file into the nightly zip, in the `current_state` repo | `news_data.json` inside each new zip | Zip built on the Pi lists the member. Done `2026-12-20`. | builder, lead |
| 1 | Fetch: Dropbox listing, zips, music, news | Files under `<year>/downloads/`, ignored by git | A second run downloads nothing new | builder |
| 2 | Derive: window, days, moods and roles, themes, totals | The matching parts of `data.json` | Unit tests on fixture days: a gap, a rare day, a day with 19 headlines | builder |
| 3 | Derive: regions and month words | `regions`, `months`, `days[].regions` | Unit tests with headlines in four languages. The 2026 numbers match [../2026/CONTEXT.md](../2026/CONTEXT.md) | builder, lead tunes the month words rule |
| 4 | Year audio with ffmpeg | `year.mp3` | Length equals days times seconds per day | builder |
| 5 | The `check` command | Pass or fail per line | It fails on three broken fixtures | builder |
| 6 | Page: structure, variables, year, day view, footer | `template/` renders `data.json` | Side by side with frames `1 default` and `3 day open` | builder, lead |
| 7 | Page: hover, click, filters, address | The states of the spec | Run through frames 2, 4, 5, 6 | builder, lead |
| 8 | Page: play row, keyboard, mobile | Audio follows the days | Frames 7 and 9. Keyboard only run | builder, lead |
| 9 | Print stylesheet | One A3 page | A PDF next to frame `10 export A3` | builder, lead |
| 10 | README runbook, completions for bash and zsh | Docs | A dry run of the "Next year" steps | helper |
| 11 | Final check against the spec | A short list of findings | Every state and every rule of the spec | reviewer |
| 12 | Tote print, drawn by every build | Files under `<year>/tote/`, ignored by git | Unit tests on a fixture of five days. The 2026 side next to the Figma frame `Tote A, calendar`. Done `2026-12-30`. | builder, lead |

Order: 1 to 5 first, then our look at the 2026 dataset, then 6 to 9, then 10 and 11. Package 12 came after the page was live.

> [!Note]
> A builder gets [../AGENTS.md](../AGENTS.md), [SPEC.md](SPEC.md), [TOOL.md](TOOL.md) and the schema. It does not get the chat history. Its report is at most 15 lines.
