# Tool: making a year

The tool turns one year of current_state into a folder of plain files, `site/<year>/`, that Render serves as a static site. It runs on the Mac, by hand, once or a few times a year. What it has to produce is defined in [SPEC.md](SPEC.md) and [../schema/data.schema.json](../schema/data.schema.json).

---

## What it needs

- **Python** through uv, standard library only.
- **ffmpeg** on the path, for the year audio.
- **Chrome, Chromium or Edge** installed, for the PNG files of the tote print. Without one the build still writes the SVG and says `look`.
- **Dropbox keys** in the file `.env` in the repo folder, read at run time and never printed. Git ignores the file.
- **The year's config file**, `<year>/report.toml`: title, intro, footer credit, links. In the intro, `[text](key)` makes a link, the key names an entry of `[links]`.

The file holds three lines: `DROPBOX_CLIENT_ID`, `DROPBOX_CLIENT_SECRET` and `DROPBOX_REFRESH_TOKEN`, the same names as in the player. [../.env.example](../.env.example) is the empty form. An environment variable with the same name wins over the file.

Downloads go to `<year>/downloads/`, with the folders `zips/`, `music/` and `news/`. Git ignores them.

---

## Commands

Three commands. Each takes the year.

```bash
./main.py build --year 2026
./main.py check --year 2026
./main.py preview --year 2026
```

`uv run main.py build --year 2026` is the same command. The first line of [main.py](../main.py) lets uv run it directly.

1. **build** fetches the year, writes `data.json` and `year.mp3`, and copies the page template into `site/<year>/`. It also writes `site/index.html`, which forwards to the newest year, and draws [the tote print](#the-tote-print) into `<year>/tote/`.
2. **check** reads the built folder and tests it against the schema and the counting rules. It changes nothing.
3. **preview** serves `site/` on this Mac, as Render does, so we can look at it before pushing.

---

## Arguments

The arguments are grouped by what they apply to. The prefix says which group.

| Argument | Applies to | Default | What it does |
|---|---|---|---|
| `--year` | all commands | none, required | The year to make, for example `2026`. |
| `--window-first-day` | build | first day with a news file | First day shown, as `YYYY-MM-DD`. |
| `--window-last-day` | build | last day with data | Last day shown, as `YYYY-MM-DD`. |
| `--source-reuse-downloads` | build | off | Use the files already downloaded for this year. Do not ask Dropbox again. |
| `--audio-seconds-per-day` | build | `1.0` | Length of each day in the year audio. |
| `--audio-slice-from-second` | build | `10` | Where in each 30 second piece the slice starts. |
| `--audio-skip` | build | off | Build without the year audio. The page hides the play row. |
| `--preview-port` | preview | `8000` | Port of the local preview. |

---

## Every combination

```text
build
  --year 2026
      the whole year up to the last day with data, with audio, fresh from Dropbox
  --year 2026 --window-last-day 2026-12-17
      stop at a given day
  --year 2026 --window-first-day 2026-03-01
      start at a given day
  --year 2026 --window-first-day 2026-03-01 --window-last-day 2026-06-30
      any window inside the year
  --year 2026 --source-reuse-downloads
      rebuild without Dropbox, for work on the page or the rules
  --year 2026 --audio-skip
      data and page only
  --year 2026 --audio-seconds-per-day 0.5
      a shorter year audio
  --year 2026 --audio-slice-from-second 0
      take the start of each piece
  --year 2026 --audio-seconds-per-day 2 --audio-slice-from-second 5
      both audio settings together

  the window, source and audio groups are independent and can be mixed freely
  --audio-skip cannot be combined with the other two audio arguments

check
  --year 2026
      the only form

preview
  --year 2026
  --year 2026 --preview-port 8010
```

---

## What a build prints

One fact per line, with a state word. This is the build of `2026-12-20`, with all files already downloaded.

```text
current_state_viz build 2026

source
  ok      dropbox                reached
  ok      music files            258
  ok      result files           275
  look    news files             0 from zips, 280 from the local folder
window
  ok      first day              2026-02-06
  ok      last day               2026-12-20
  ok      days in the window     318
data
  ok      days with a mood       260
  look    days with no data      58
  ok      headlines              5154
  ok      mood                   cautious hope: 129 days, light
  ok      mood                   gentle tension: 126 days, strong
  ok      mood                   melancholic beauty: 3 days, rare
  ok      mood                   reflective calm: 1 day, rare
  ok      mood                   serene resilience: 1 day, rare
  ok      themes                 32
  ok      regions                7
  ok      month words            11 months
audio
  ok      music downloaded       0
  ok      slices                 318 x 1 s, 258 with music
  ok      year.mp3               5 min 18 s
page
  ok      template copied        site/2026/ (20 files)
  ok      data.json              written to site/2026/
  ok      site/index.html        forwards to 2026/

done in 4 s
next: ./main.py check --year 2026
```

State words: `ok` is right, `look` works but deserves a look, `broken` stops the build with one line that says what to do.

Since `2026-12-30` a build ends with one more group, `tote`:

```text
tote
  ok      drawing                2026/tote/current_state_2026_tote_side.svg
  ok      one side               2026/tote/current_state_2026_tote_side.png
  ok      print file             2026/tote/current_state_2026_tote_print.png, 17 x 33 in
```

---

## The tote print

Every build draws the year for a tote bag, from the same data as the page. What it shows and where each part sits is in [SPEC.md](SPEC.md#tote). The code is [../tool/tote.py](../tool/tote.py).

The files go to `<year>/tote/`. Git ignores the folder, every build writes it again.

- `current_state_<year>_tote_side.svg`: one side of the bag as a drawing, 2550 x 2475.
- `current_state_<year>_tote_side.png`: the same side as a picture, to look at.
- `current_state_<year>_tote_print.png`: the print file, 5100 x 9900 px at 300 to the inch. The front is on top, the back is below it, turned by 180 degrees.

1. **Build.** There is no extra command and no extra argument.

   ```bash
   ./main.py build --year 2026
   ```

2. **Look.** We open the picture of one side.

   ```bash
   open 2026/tote/current_state_2026_tote_side.png
   ```

3. **Upload.** In Printful we take the All-Over Print Tote Bag, choose "Advanced" in the design maker and upload the print file. One file covers both sides.

> [!Note]
> The SVG is written by Python alone. The two PNG files are drawn by a browser without a window, because the standard library cannot draw text. The text is in the system font of the Mac, as on the page.

> [!Tip]
> If the `print file` line says `look`, the line names the reason. With no browser installed, install Chrome and build again.

A tote problem never stops the build. The page is written first, the tote lines say `look`.

---

## What check tests

- `data.json` matches the schema.
- `days` has one entry per day of the window, in order, with no day twice.
- The mood counts add up to `totals.days`.
- Every mood has exactly one role, and exactly one mood is `strong` and one is `light`.
- Every theme, region and mood named by a day exists in the lists.
- `totals.headlines` equals the number of headlines in `days`.
- `year.mp3` exists and its length is the number of days times `seconds_per_day`, within one second.
- The page files from the template are all present and the same as in `template/`. If one differs, the line says `look` and names it: build again.
- No file in `site/<year>/` contains a key or a token.

---

## Next year

1. **Make the folder and copy the config.** Make the folder `2027`, copy `2026/report.toml` to `2027/report.toml`. The texts carry `{year}`, so nothing has to be changed unless the wording changes.
2. **Build.** `./main.py build --year 2027`
3. **Check.** `./main.py check --year 2027`
4. **Look.** `./main.py preview --year 2027`
5. **Publish.** Commit and push. Render publishes `site/`, see [Publish](../README.md#publish).

Tab completion for bash and zsh ships in [../completions/](../completions/README.md). It completes the commands, their own arguments and the year folders.
