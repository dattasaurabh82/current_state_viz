# current_state_viz

<div align="center">

[![Live](https://img.shields.io/badge/live-current--state--viz.onrender.com-4a9a6a?style=for-the-badge&logo=render&logoColor=white)](https://current-state-viz.onrender.com)
[![Python](https://img.shields.io/badge/python-3.11+_standard_library-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![JavaScript](https://img.shields.io/badge/page-plain_JS,_no_build_step-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](template/)
[![ffmpeg](https://img.shields.io/badge/audio-ffmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Render](https://img.shields.io/badge/deployed-Render_static_site-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com)
[![Dropbox](https://img.shields.io/badge/source-Dropbox-0061FF?style=for-the-badge&logo=dropbox&logoColor=white)](https://www.dropbox.com/)
[![uv](https://img.shields.io/badge/package_manager-uv-DE5FE9?style=for-the-badge)](https://docs.astral.sh/uv/)

</div>

<!-- ![The current_state year page for 2026](docs/assets/page.png) -->

https://github.com/user-attachments/assets/dac34315-1649-45e8-ad5f-7099e70c6bdd


This is the yearly report of [**current_state**, a Raspberry Pi](https://github.com/dattasaurabh82/current_state) that reads the news every night, lets a language model judge the mood of the day and generates 30 seconds of music from it.

A small Python tool fetches one year of that work from Dropbox and writes two files: `data.json` and `year.mp3`. A static page reads them and shows the year, one mark per day.

We run the tool by hand on the Mac, once or a few times a year. The result is the folder [site/](site/): plain files, one folder per year. Render serves it as a static site.

---

<p align="left">
  If you find this project in anyway insightful or useful, consider supporting its development <br><br>
  <a href="https://github.com/sponsors/dattasaurabh82">
    <img src="https://img.shields.io/badge/Sponsor-❤-ea4aaa?style=for-the-badge&logo=github" alt="Sponsor on GitHub">
  </a>
  <a href="https://buymeacoffee.com/dattasaurabh82">
    <img src="https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee">
  </a>
</p>

---

## Contents

- [current\_state\_viz](#current_state_viz)
  - [Contents](#contents)
  - [At a glance](#at-a-glance)
  - [How it fits together](#how-it-fits-together)
  - [What is in the folder](#what-is-in-the-folder)
  - [Set up once](#set-up-once)
    - [Install uv](#install-uv)
    - [Install ffmpeg](#install-ffmpeg)
    - [Add the Dropbox keys](#add-the-dropbox-keys)
    - [Switch on tab completion](#switch-on-tab-completion)
  - [Make a year](#make-a-year)
  - [All arguments](#all-arguments)
  - [Next year](#next-year)
  - [Publish](#publish)
  - [Tests](#tests)
  - [More to read](#more-to-read)

---

## At a glance

- **Goes in:** the music files, result zips and news files of one year, from a Dropbox folder, plus the year's config file [2026/report.toml](2026/report.toml).
- **Comes out:** the page of the year in [site/2026/](site/2026/): `index.html`, `data.json`, `year.mp3` and the page files. [site/index.html](site/index.html) forwards to the newest year.
- **Also comes out:** the print file of the year for a tote bag, in `2026/tote/`. It is not published. See [The tote print](docs/TOOL.md#the-tote-print).
- **Published on:** Render, as a static site that serves [site/](site/). See [Publish](#publish).
- **Needs:** [uv](https://docs.astral.sh/uv/), [ffmpeg](https://ffmpeg.org/), and the three Dropbox keys. For the tote print also Chrome, Chromium or Edge.
- **Runs with:** three commands, `build`, `check` and `preview`, through [main.py](main.py).
- **Has no dependencies:** the tool uses only the Python standard library, the page has no framework and no build step.

---

## How it fits together

```mermaid
flowchart LR
  A["Dropbox<br/>music, zips, news"] --> B["tool<br/>./main.py build"]
  B --> C["data.json"]
  B --> D["year.mp3"]
  B --> G["tote print<br/>year folder"]
  C --> E["page<br/>index.html"]
  D --> E
  E --> F["Render<br/>static site"]
```

The tool is described in [docs/TOOL.md](docs/TOOL.md). The page and its rules are in [docs/SPEC.md](docs/SPEC.md).

---

## What is in the folder

```text
current_state_viz/
  main.py              the tool: build, check, preview
  tool/                the modules behind main.py
    fetch.py           Dropbox listing, downloads, keys
    derive.py          window, days, moods, themes, totals
    regions.py         regions of the headlines
    words.py           words of each month
    audio.py           year.mp3 with ffmpeg
    tote.py            the tote print
    check.py           the checks of the check command
    config.py          reads report.toml
    data/              country list for the regions
    tests/             Python tests, and JavaScript tests in js/
  template/            the static page, copied into each year
  schema/              data.schema.json, the shape of data.json
  docs/                SPEC.md, TOOL.md, WORK_PACKAGES.md
  completions/         tab completion for bash and zsh
  .env.example         the names of the three Dropbox keys
  2026/                one year: report.toml, README.md, CONTEXT.md
    downloads/         files from Dropbox, ignored by git
    tote/              the tote print, ignored by git
  site/                what gets published
    index.html         forwards to the newest year
    2026/              the built page: index.html, css/, js/, data.json, year.mp3
  render.yaml          the Render static site
  AGENTS.md            rules for anyone who works in this repo
```

---

## Set up once

### Install uv

We run the tool through **uv**. Install it from the [uv install page](https://docs.astral.sh/uv/getting-started/installation/), then check it:

```bash
uv --version
```

The first line of [main.py](main.py) tells uv to run it, so `./main.py` works without `uv run`. Both forms are the same, and `uv run main.py` stays valid everywhere.

### Install ffmpeg

The year audio is made with **ffmpeg**. The tool looks for it on the path, and then at `/opt/homebrew/bin/ffmpeg`. If it finds none, the build stops and says `brew install ffmpeg`.

```bash
brew install ffmpeg
ffmpeg -version
```

### Add the Dropbox keys

The tool needs three Dropbox values. It reads them at run time from a file named `.env` in the repo folder. It never prints them. Git ignores the file, so it stays on this machine.

1. **Copy the example file.** [.env.example](.env.example) holds the three names with no values.

   ```bash
   cp .env.example .env
   chmod 600 .env
   ```

2. **Fill in the three values.** Open `.env` in an editor and put each value after its `=`, with no spaces and no quotes.

   ```text
   DROPBOX_CLIENT_ID=
   DROPBOX_CLIENT_SECRET=
   DROPBOX_REFRESH_TOKEN=
   ```

The names are the same as in the `.env` of the player. If the player repo sits next to this one, this line copies the three lines over without showing them:

```bash
grep -E '^DROPBOX_(CLIENT_ID|CLIENT_SECRET|REFRESH_TOKEN)=' ../current_state_browser/.env > .env
```

An environment variable with the same name wins over the file. A server or a scheduled job can set the three variables and needs no file.

If a key is in neither place, the build stops with a line that names the missing key.

> [!WARNING]
> Never commit `.env`. [.gitignore](.gitignore) lists it, and `./main.py check` looks for the key values inside the built page.

> [!TIP]
> A build with `--source-reuse-downloads` does not ask Dropbox, so it needs no keys.

### Switch on tab completion

This is optional. The lines to add to `~/.bashrc` or `~/.zshrc` are in [completions/README.md](completions/README.md).

---

## Make a year

The year needs a folder with a config file, for example [2026/report.toml](2026/report.toml). It holds the title, the intro, the footer credit and the links. Where a text says `{year}`, the tool puts in the year of the folder. In the intro, `[text](player)` or `[text](project)` turns the text into a link to that entry of `[links]`.

1. **Build.** We fetch the year, write `data.json` and `year.mp3`, and copy the page template into `site/2026/`. The same run draws the [tote print](docs/TOOL.md#the-tote-print) into `2026/tote/`.

   ```bash
   ./main.py build --year 2026
   ```

   The output has one fact per line, in six groups: `source`, `window`, `data`, `audio`, `page` and `tote`. Each line starts with a state word: `ok` is right, `look` works but deserves a look, `broken` stops the build with one line that says what to do. The last two lines are `done in` with the time, and `next:` with the check command.

2. **Check.** We test the built folder against the schema and the counting rules. The command changes nothing.

   ```bash
   ./main.py check --year 2026
   ```

   The output for `2026` today:

   ```text
   current_state_viz check 2026

   data
     ok      schema                 data.json matches
     ok      days in the window     329, 2026-02-06 to 2026-12-31
     ok      days with a mood       270
     look    days with no data      59
     ok      mood roles             5 moods, one strong, one light
     ok      names in the lists     32 themes, 7 regions
     ok      headlines              5347
     ok      regions                7
     ok      month words            11 months
     ok      audio start            day i starts at i x 1 s
   audio
     ok      year.mp3               5 min 29 s
   page
     ok      page files             28 present, same as template/
     ok      keys                   none inside the built page

   12 ok, 1 look, 0 broken
   ```

3. **Preview.** We serve `site/` on this Mac, the same way Render does, and open the address it prints. Ctrl-C stops it.

   ```bash
   ./main.py preview --year 2026
   ```

   ```text
   serving site/ at http://127.0.0.1:8000/2026/  (Ctrl-C stops)
   ```

> [!NOTE]
> The `days with no data` line says `look` because 59 days of the year have no data. The `keys` line says `look` when there is no key in `.env` or in the environment, and then the files are not scanned for the keys.

The checks are listed in [docs/TOOL.md](docs/TOOL.md#what-check-tests).

---

## All arguments

Every command takes `--year`. The prefix of the other arguments says which group they belong to. Each command also takes `-h` and `--help`.

- **All commands**
  - `--year YEAR`: the year to make, for example `2026`. It is required. The folder with that name has to exist.
- **build, window**
  - `--window-first-day YYYY-MM-DD`: first day shown. Default: the first day with a news file.
  - `--window-last-day YYYY-MM-DD`: last day shown. Default: the last day with data.
- **build, source**
  - `--source-reuse-downloads`: use the files already in `<year>/downloads/` and do not ask Dropbox again. Default: off.
- **build, audio**
  - `--audio-seconds-per-day SECONDS`: length of each day in the year audio. It must be above 0. Default: `1.0`.
  - `--audio-slice-from-second SECOND`: where in each 30 second piece the slice starts. It must not be below 0. Default: `10`.
  - `--audio-skip`: build without the year audio. The page hides the play row. It cannot be combined with the two arguments above.
- **preview**
  - `--preview-port PORT`: the port of the local preview. Default: `8000`.

The window, source and audio groups are independent and can be mixed. The full list of combinations is in [docs/TOOL.md](docs/TOOL.md#every-combination).

---

## Next year

1. **Make the folder and copy the config.** Copy [2026/report.toml](2026/report.toml) to `2027/report.toml`. The texts carry `{year}`, so nothing has to be changed unless the wording changes.

   ```bash
   mkdir 2027
   cp 2026/report.toml 2027/report.toml
   ```

2. **Build.** We fetch the year and make the page.

   ```bash
   ./main.py build --year 2027
   ```

3. **Check.** Every line has to be `ok`, or a `look` we understand.

   ```bash
   ./main.py check --year 2027
   ```

4. **Look.** We open the preview and click through the page.

   ```bash
   ./main.py preview --year 2027
   ```

5. **Publish.** We commit and push. Render publishes the new year, see [Publish](#publish).

The same steps are in [docs/TOOL.md](docs/TOOL.md#next-year).

---

## Publish

**Render** serves the page as a **static site** at [current-state-viz.onrender.com](https://current-state-viz.onrender.com). [render.yaml](render.yaml) describes it.

- Render publishes only the folder [site/](site/). The config, the READMEs, the working log and the downloads stay out.
- Nothing is built on Render. We build on our machine and commit the result, so Render needs no Dropbox keys.
- A push deploys only when it changes `site/` or [render.yaml](render.yaml). Render reaches the repo through its GitHub app, which has access to this repo.
- The root of the site forwards to the newest year. Every year keeps its own address: `/2026/`, `/2027/`.

To publish a year:

1. **Build and check.**

   ```bash
   ./main.py build --year 2027
   ./main.py check --year 2027
   ```

2. **Commit and push.** Render deploys within a minute or two.

3. **Look.** Open the address of the site and play the year once.

> [!WARNING]
> The `downloads/` folders hold article text and audio. Git ignores them, so they never get pushed. Do not remove that rule from [.gitignore](.gitignore).

---

## Tests

The Python tests:

```bash
uv run python -m unittest discover -s tool/tests -t .
```

The JavaScript tests of the page logic:

```bash
node --test tool/tests/js/*.test.mjs
```

---

## More to read

- [docs/SPEC.md](docs/SPEC.md): what the page must do, its views, states, copy and look, and the rules behind every number.
- [docs/TOOL.md](docs/TOOL.md): the commands, every argument combination, what a build prints and what check tests.
- [docs/WORK_PACKAGES.md](docs/WORK_PACKAGES.md): the build cut into packages, each with output and test.
- [schema/data.schema.json](schema/data.schema.json): the shape of `data.json`, the contract between the tool and the page.
- [AGENTS.md](AGENTS.md): the scope, code, secrets, git and writing rules for anyone who works in this repo.
- [completions/README.md](completions/README.md): how to switch on tab completion in bash and zsh.
- [2026/README.md](2026/README.md): what is true only for the year 2026. This file here says how any year is made, a year README never repeats that.
