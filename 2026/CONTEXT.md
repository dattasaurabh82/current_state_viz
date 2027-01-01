# current_state_viz / 2026

Yearly report of the world as heard by current_state. One-time view for 2026, repeated every year.

## The ask

- A Feltron Annual Report style piece (reference: https://feltron.com/FAR14.html) made from the current_state data.
- Format is open: poster, one page, several pages, or HTML with click-through and export.
- Data viz principles from Tufte, The Visual Display of Quantitative Information. No existing design system.
- Hosting: static, GitHub Pages, own subdomain later. No server.
- Status: tool and page are built. The rounds below tell how it got there, newest last.

## Where the data lives

- Dropbox folder `/currentStateMusicFilesBKP`: 319 WAV and 272 zip files, 1.2 GB. Flat folder, date in the file name.
- Dropbox keys: `current_state_browser/.env` (`DROPBOX_CLIENT_ID`, `DROPBOX_CLIENT_SECRET`, `DROPBOX_REFRESH_TOKEN`). Scripts read them at run time, they are never printed.
- Pi (`pi@newspoet.lan`, `~/current_state`): 277 `news_data_YYYY-MM-DD.json` files and the logs. These are not in Dropbox.

## What we have (checked `2026-12-17`)

Music, WAV, 30 s, stereo, 32 kHz:

- 2026: 297 files on 277 of 351 days (79 %). About 2.5 hours of music.
- 2025: 22 files (test runs in Sept, Oct, Nov).
- Long gaps in 2026: `01-25` to `02-05` (12 days), `05-06` to `05-26` (21 days), `07-10` to `07-27` (18 days). Plus 17 short gaps of 1 to 4 days.

Generation results, one zip per day, 272 days from `2026-01-09`:

- `pipeline_results.json`, `prompt.txt`, three SVGs (`mood_radar`, `archetype_wheel`, `prompt_dna`).
- Analysis: valence, tension, hope, energy, 3 dominant themes, a one sentence summary.
- Selection: primary and secondary archetype with scores, intensity, blend ratio.
- Prompt: genre, instruments, moods, tempo, texture words.

News, on the Pi only, `2026-02-06` to `2026-12-17`:

- 5,095 articles, 478 sources, 4 languages (en, de, fr, es), about 5 per language per day. Title, description, source, url, image url, publish time.
- 20 files are empty, 38 days have no file (the May and July gaps).
- Source is NewsAPI `/everything`. Top sources are tech and gaming blogs (Pro-Linux 358, BBC News 173, Journal du geek 170).

Logs on the Pi:

- `cron.log` and `world_theme_music_player.log` cover the whole year: 307 pipeline starts, 281 songs, error lines. This explains the gaps.
- `player_service.log` (radar motion, playback) keeps only about 5 days. No year of presence data.

## Findings that shape the design

> [!Important]
> The mood numbers are almost binary. Valence is `0.1` on 210 days and `-0.2` on 53 days. The primary archetype is `gentle_tension` on 136 days and `cautious_hope` on 130 days. Only 6 days are anything else. A mood line chart over the year would show precision that is not in the data.

- The six outlier days: `2026-10-17` (valence -0.7), `2026-01-16`, `2026-03-02`, `2026-06-04` (all `melancholic_beauty`), `2026-06-16` (the only `serene_resilience` day), `2026-08-26` (the only `reflective_calm` day).
- The variation is in the words: 33 themes (politics on 249 of 272 days, economy 168, technology 153, sports 109, conflict 99, entertainment 94, environment 10), 271 distinct summary sentences, 184 distinct prompts, texture words.
- Tempo moves between 62 and 75 BPM. Two genres cover 266 days.
- The audio itself is unmeasured so far. Analysing the 297 WAVs would add real numbers per day.

> [!Note]
> A scratch copy of the 272 zips and a flat `rows.json` is in `/tmp/cs_probe` on the Mac. It is not in any repo.

## Verified `2026-12-20`

- The news files are only on the Pi. The Dropbox token sees one folder, it holds only `world_theme_*.wav` and `generation_results_*.zip`, and a search for `news` finds nothing. `tools/bkp_gen_music.py` uploads only WAV files. The zips hold no news.
- The Pi does not delete news files. It has 280, from `2026-02-06`. News before that is gone, except `news_data_2026-01-10.json` on the Mac.
- How the machine listens: at 03:00 it asks NewsAPI `/everything` for the word `news` in en, de, fr, es and takes the 5 newest each. The articles are about one day old (median 26 hours) and mostly published between 21:00 and 02:00 UTC.
- Source bias per language: de is 28 % Pro-Linux, the top 6 sources carry 60 % of de and es, 51 % of fr, 30 % of en.
- Models: Llama 3 70B for the reading, MusicGen for the sound, both on Replicate.
- The player (`current_state_browser`) has no date link yet. Routes are `/api/dates`, `/api/entry/{date}`, `/api/audio/{date}`. A `?date=` link needs a small change there.
- Audio can be measured by a script with no reading by Claude. Test on 46 files: 21 s, so about 2 minutes for the year. The sound varies far more than the mood scores (brightness 143 to 938 Hz). Hope days look somewhat brighter than tension days in the sample.

## Decided `2026-12-20`

- Subject: a machine listening to the world, bias and outages included.
- Medium: print-first pages in HTML/SVG with PDF export.
- Audio is not embedded. Days link to the archive player, which opens on that date.
- The last day is a build parameter. Default is the last day with data.
- Gaps stay empty with one short word. No log reading.
- Real headlines and source names are shown.
- No presence data. No pipeline logs.
- Directions A (the year as a ledger) and B (the compression) are in. C (sound as its own page) is out for now.

## Decided and done `2026-12-20`, second round

- The report window starts on `2026-02-06`, the first day with news. Days before that are left out.
- No page for method, models or outages. The query and the field names sit where the data is.
- No text written by us on the pages. Labels are field names and counts. Sentences are the machine's own. Headlines are shown as they are, in their language.
- Nothing is hard coded. The two days on the "one day" page are picked by rule: lowest `emotional_valence` and highest `hope_factor`.
- Gaps carry the words `no data`.
- Player link is live: `https://current-state-browser.onrender.com/?date=YYYY-MM-DD`. The address follows the date picker. Render deploys on push to `main`, no login needed. Checked in a browser for `2026-10-17` and `2026-06-16`.
- News backup: 280 files copied from the Pi to `2026/data/raw/news/`. The folder is gitignored because the files carry article text.
- Audio: all 297 WAVs measured by script in 2 minutes, one per day. The two main archetypes differ only a little in sound (hope days have somewhat more high frequency content). The numbers are in `/tmp/cs_probe/audio_all.json` until the dataset script exists.
- Rough mockup in Figma, file `[DRAFT Space] [Datta]`, page `current_state_year_recap_2026`: seven A4 frames, `01 days` to `07 sentences`. Data to `2026-12-17`. Headlines are cut at 62 characters and `07 sentences` shows 12 real sentences, the rest as bars of the real length.

## Review and restart `2026-12-20`, third round

> [!Important]
> The seven A4 frames are deleted. They were static charts with field names as labels. The piece is now one interactive web page, with details on demand. Export of a view comes second.

His feedback, as rules for this project:

- People read this, not machines. Plain words, no field names.
- One page. Hover and click bring up the detail. No separate chart pages.
- Cut what a person can do nothing with: audio measures, tempo, prompt words, hour chart.
- How the machine works and what it reads sit in a pop-up, not on the main view.
- The themes are kept, as a filter.
- No verdicts written by us. The reader compares headlines and sentence.
- Decide and show in Figma. Do not hand decisions back.

Decisions taken:

- Main view: the year as a calendar, months as rows, days 1 to 31 as columns, one square per day, colour is the mood of the day. Days with no data are empty outlines.
- Three colours: gentle tension, cautious hope, and one for the five rare days (drawn as a circle so they stand out without colour).
- Hover a day: date and the sentence the machine wrote.
- Click a day: the sentence, the mood, the themes, the 20 headlines by language with their source, and "Listen to this day", which opens the player on that date.
- Left column, all clickable as filters: mood of the day, how its sentence begins (251 of 257 start one of four ways), themes it named.
- "How it listens" pop-up: four plain steps and the most read sources per language.
- Header: title, one sentence from the current_state README, the window, four numbers.
- Rule based picks only. Counts and lists come from the data.

Figma, page `current_state_year_recap_2026`: component set `day` and five frames, `1 default`, `2 day hovered`, `3 day open`, `4 theme selected`, `5 how it listens`. Data to `2026-12-17`.

## Designed `2026-12-20`, fourth round

Figma, page `current_state_year_recap_2026`: component set `day` and eight frames: `1 default`, `2 day hovered`, `3 day open`, `4 theme selected`, `5 region selected`, `6 region and theme`, `7 playing the year`, `8 how it listens`.

Applied:

- **Play the year.** A button and a progress line under the header. One second per day, silence for days with no data, about 5 minutes. Full pieces stay in the player. This replaces the earlier decision that the page carries no audio.
- **Month words.** Beside each month, the names its headlines used most, picked by rule. The rule is rough: it still lets "Days" and "Après" through and splits Ormuz and Hormus. It needs one tuning pass in the tool.
- **Never empty.** The page opens with the last day open.
- **Where it looked.** Seven region tiles with the number of headlines that name a country there. Clickable, and it combines with the theme filter.
- **Pop-up.** Four steps and three links (player, `dattasaurabh.com/Current-State`, GitHub). The source lists are out.
- "Its sentence begins" is off the page. The data stays in the dataset.

What the region probe showed:

- 1,010 of 5,095 headlines name a country (20 %). 96 countries are named at least once.
- United States 315 headlines, Iran 312. The next is China with 39.
- By region: Middle East and North Africa 375, North America 328, Europe 207, Latin America 143, Asia 104, Sub-Saharan Africa 33, Oceania 14.

> [!Important]
> Themes belong to a day, not to a headline. So "themes in a region" means "themes on days when that region was named", and they look alike for every region. Only the Middle East and North Africa stands out: conflict on 73 of its 156 days. The region lens is strong as a picture of where the machine looked, weak as a theme breakdown.

Stack and structure (decided, not built):

- One static page per year: HTML, `tokens.css` (Figma variables), `style.css`, small JS modules, one per view. No framework, no build step, no chart library.
- One contract between tool and page: `data.json` with a JSON schema. A new lens is one derive function and one view module.
- Tool in Python with uv, `main.py` with commands to build, preview and check a year. ffmpeg for the year audio. Dropbox keys from the macOS Keychain.
- Vendored tables: country names in four languages, country to region.
- `README.md` as the runbook for a year, `AGENTS.md` with the rules for agents, `docs/SPEC.md` for what the page shows and the data shape, tests on the derive step.
- GitHub Pages, one folder per year.

## Copy, footer and visual directions `2026-12-20`, fifth round

Copy, now on all eight frames:

- Labels are short nouns, like in the player: Mood, Regions, Themes, Headlines, About, Export, Play 2026, Open in player.
- The intro is the player's own line: "A slow archive. Every day a system in Berlin reads the news, feels the weight of it, and makes a piece of music."
- The window reads "Berlin, daily, 06.02.2026 to 17.12.2026".
- The About steps say "the system", not "it".

Footer, on all eight frames: credit line, data and model line, links to the player, `dattasaurabh.com/Current-State` and the code. The About pop-up keeps only the four steps.

His constraints for the look: light theme, system fonts only, nothing to install, no monospace.

Figma section `Visual directions`, three restyles of `1 default`, each with its own `day` component set:

- **A Index.** White, black, one 2 px rule under the masthead, no boxes. System sans at regular weight. Days are dots. One blue in two strengths for the two moods, orange for the rare days, hollow for no data. Grey footer band. Reference: V-A-C Foundation, with the dot grid from Visitors.
- **B Print.** System serif for title, sentence and headlines, system sans for controls. Black and grey squares, red for the rare days and the small section labels, blue links, dark footer. Reference: The New Yorker.
- **C Voltage.** Bold system sans, uppercase violet labels, violet and mint squares, black for the rare days, filled button, dark footer. Reference: The Verge.

> [!Note]
> System fonts differ by device. Apple shows SF Pro and New York, Windows shows Segoe UI and Georgia, Android shows Roboto. B changes most between devices because the serif fallback is a different typeface.

Mobbin could not be used: its MCP needs a paid plan. Research ran on Refero only.

## Direction picked and build plan `2026-12-20`, sixth round

> [!Important]
> Direction A (Index) is picked and applied to all eight frames. The footer carries only the credit line and two links: current_state player, About the project.

How the build runs:

- **Spec first.** `docs/SPEC.md` (states, interactions, copy table), `schema/data.schema.json` (the contract between tool and page), `docs/TOOL.md` (commands and arguments), `AGENTS.md` (rules for agents). He reviews these once, before any code.
- **Work packages.** Each one names its inputs, its outputs and the test that proves it. An agent gets the spec files, not this chat, and reports back in a few lines.
- **Who does what.** Spec, design, review and visual checks stay with the lead model. Implementation goes to a mid-size model. Mechanical work (moving files, running commands, docs formatting) goes to the smallest model. One fresh agent that has not seen the build checks the finished page against the spec.
- **Tests.** Unit tests on the derive step with fixture days. A `check` command that validates `data.json` against the schema and the counts. A page run-through of all eight states against the Figma frames at desktop and mobile width. A link check for the player. A PDF export check.
- **Deploy.** Build locally, commit the year folder, push, GitHub Pages serves it. Preview locally before the push. Subdomain through a CNAME once the page is right.
- **Gates for him.** Spec. Then the 2026 dataset with its numbers. Then the page on a preview address. Then the final build after 31 Dec.

## Spec written, design finished, Pi backup changed `2026-12-20`, seventh round

Pi backup, package 0:

- `lib/generation_backup.py` in `current_state` now adds the day's news file to the nightly zip as `news_data.json`. If the file is missing the backup carries on.
- Prepared and tested by a builder agent, reviewed, committed as `3779025`, pushed, pulled on the Pi.
- A zip built on the Pi lists `news_data.json`. The player reads only `pipeline_results.json` from a zip, so it is not affected.
- The real proof is the 03:00 run of `2026-12-21`. A check is scheduled for 10:00 that day.
- Agents can reach the Mac through Desktop Commander.

Figma:

- Variable collection `current_state_viz` (colours, a few sizes), bound on all frames. Text styles `type/display/...` and `type/text/...`.
- New frames `9 mobile` (days as rows, months as columns) and `10 export A3` (the year, the mood line, the five rare days with their sentences).
- Not drawn: the mobile sheets for Mood, Regions and Themes. The frames are not a clickable prototype.

Spec files, for his review before any build:

- `docs/SPEC.md`: data shape, the rules behind every number, views, states, copy, look, export.
- `docs/TOOL.md`: commands `build`, `check`, `preview`, the arguments and every combination, a mock of the build output, what check tests, the steps for next year.
- `docs/WORK_PACKAGES.md`: twelve packages with output, test and role.
- `schema/data.schema.json`: the contract between tool and page.
- `AGENTS.md`: the rules every agent reads first.

> [!Note]
> The raw news copied on `2026-12-20` sits in `2026/data/raw/news/`. The tool will download into `<year>/downloads/`. Both are ignored by git.

## Tool built `2026-12-20`, eighth round

He could not review the spec files and wants to judge the outcome on a preview. So the build started without the spec gate.

Tool, packages 1 to 5, built by builder agents, reviewed and run by the lead:

- `main.py` with `build`, `check` and `preview`. Modules in `tool/`: `config`, `fetch`, `derive`, `regions`, `words`, `audio`, `check`. Tests in `tool/tests/`, 38 pass.
- Build of 2026 up to `2026-12-20`: 318 days, 260 with a mood, 58 with no data, 5,154 headlines, 32 themes, 7 regions, month words for 11 months, `year.mp3` of 5 min 18 s (5 MB).
- `check`: 10 ok, 3 look, 0 broken. The looks: 58 days with no data, no template yet, keys not readable for the scan.
- Downloads sit in `2026/downloads/` (`zips`, `music`, `news`, `listing.json`), ignored by git. Music is 256 files, 1 GB, fetched in 75 s with 8 threads.
- A run with `--source-reuse-downloads` makes no network call and gives a byte-identical `data.json`.
- The Dropbox keys come from environment variables for now, read from the player's `.env` at run time. The Keychain items do not exist yet.

Decided on the way:

- **Headlines with no title.** Two exist (`2026-04-20`, `2026-04-22`). They stay in the count. The page does not show them.
- **Month words.** The rule is written out in `docs/SPEC.md`, rule 6. A name is shown the way that month spells it most (Iran in March, Irán in April). Name fragments such as "York" or "Donald" can still come up, the rule does not join names.
- **Regions.** With the country table in `tool/data/countries.json`, the Middle East and North Africa has 378 headlines on 157 days up to `2026-12-17`. The earlier probe said 375 on 156, the table is the one that counts.
- **Year audio.** One second per day from second 10 of the day's music, silence for a day without music, 30 ms ramps. A slice that runs past the end of a file stops the build.
- **Default last day.** The last day that has a result file.
- **Texts.** The texts of `report.toml` go into `data.json` as `texts`, so the page still reads one file.
- **Address.** Besides the open day, the filters go into the address (`mood`, `region`, `theme`), so a view can be shared.
- **Selected region.** Ink outline, the other tiles fade. No orange, orange belongs to the rare moods. The Figma frames 5 and 6 still show the orange edge.

## Page built and reviewed `2026-12-20`, ninth round

Built by builder agents from the spec and the Figma frames, checked by the lead in headless Chrome, then reviewed by one fresh agent against the spec.

- **Template.** `template/` holds `index.html`, three stylesheets in `css/` (tokens, page, print), the modules in `js/` (main, copy, format, logic, state, dom) and one file per view in `js/views/` (header, play, filters, year, day, about, footer, mobilenav, strip, print). 20 files, no framework, no build step, nothing loaded from another host.
- **Desktop.** Year, day view, hover, filters for mood, region and theme, the address, About. Matches frames 1 to 8 within a few pixels.
- **Play.** `year.mp3` plays, the open day follows, later days fade, a click on a day or on the track seeks.
- **Keyboard.** The year is one tab stop. Arrows move, Enter opens, Space plays or pauses.
- **Below 900 px.** Calendar turned (months as columns). Mood, Regions and Themes are tabs for one panel. A strip at the bottom shows the open day and scrolls to the day view.
- **Print.** One A3 landscape page as frame 10, whatever the screen shows.
- **Docs.** Root `README.md` as the runbook, `completions/` for bash and zsh, `./main.py` runs directly through uv.
- **Tests.** 43 Python tests, 17 page logic tests (`node --test tool/tests/js/*.test.mjs`), `check` says 11 ok, 2 look, 0 broken.

Fixed after the review:

- A headline address becomes a link only when it is `http` or `https`.
- `color/muted` is now `#767676` instead of `#999999`, in the page, the spec and the Figma variable. The old grey was too light for 9 to 12 px text on white (2.85 to 1, the new one 4.5 to 1).
- `has_music` is set for every day with a music file. `check` also tells when the year folder differs from `template/`.
- Frames 5 and 6 in Figma: the selected region has the ink outline.

Left as it is, for him to decide:

- **20 of the 58 days with no data have a news file.** The machine read the news, but no mood and no music came out. The page shows them as "no data" without headlines, and they are not in the headline count. Showing their headlines would be a small change in `tool/derive.py`.
- **Month words** still show name fragments (York, Donald, Katie).

Not tested in a real browser: mouse hover, touch, Safari and Firefox. Play was tested in headless Chrome only.

A local preview runs from `2026-12-20`: `./main.py preview --year 2026`, address `http://127.0.0.1:8000/`.

## His first look and the changes `2026-12-20`, tenth round

He looked at the preview: "it looks good". What he asked for, all done and checked:

- **Title.** "current state: 2026", no underscore. The config holds `current state: {year}`. `{year}` works in every text of `report.toml`, so the config can be copied to the next year unchanged.
- **Closing a day.** A click on the open day closes it: no ring, no day view, `?day=none` in the address. While the year plays or waits paused, the click seeks instead.
- **Export.** One page for the whole year, never month by month. It ignores every selection. Checked with a closed day and two filters in the address: same page.
- **Keys.** No Keychain for now. The tool reads the file `.env` in the repo folder, with the same three names as the player (`DROPBOX_CLIENT_ID`, `DROPBOX_CLIENT_SECRET`, `DROPBOX_REFRESH_TOKEN`). An environment variable wins over the file. `.env.example` is in the repo, `.env` is ignored by git. The `.env` on this Mac was filled from the player's `.env` with one grep line, the values were never shown.
- **Hosting.** Not GitHub Pages. Render (where the player runs) or a VPS, to be decided after this commit. The docs now say "static host, not decided". The subdomain comes after the hosting.
- **READMEs.** The root `README.md` says how any year is made. `2026/README.md` holds only what is true for 2026. This file is the working log.

Also changed: the Figma title texts (13 nodes), the hero image `docs/assets/page.png`.

Tests: 46 Python, 19 page logic. `check`: 12 ok, 1 look, 0 broken.

## Hosting on Render `2026-12-20`, eleventh round

He picked Render, where the player already runs. The repo is public.

- **Cost.** The workspace is on the Pro plan. A static site has no instance charge. Custom domains 0 of 15 used, bandwidth 6 MB of 25 GB, build minutes 0 of 1,000. This site adds nothing to the bill.
- **What gets published.** The build now writes the page into `site/<year>/` and a `site/index.html` that forwards to the newest year. Render publishes only `site/`. `2026/` keeps the config, the READMEs, this log and the downloads.
- **No keys on Render.** Nothing is built there. We build on the Mac and commit the result.
- **render.yaml** describes the static site: publish `./site`, build command `true`, deploy on a push that changes `site/` or `render.yaml`.
- **Print.** The five blocks under the mood line are the days of the three rare moods. They got the label "Days outside the two main moods", he did not know what they were.
- His own commits on GitHub (README header and contents, sponsorship section, `FUNDING.yml`) stay as they are.

Done the same evening:

- Render's GitHub app got access to `current_state_viz`, on his yes. It now sees three repos: `current_state_viz`, `current_state_browser`, the license server.
- The Blueprint `current-state-viz` created the static site `current-state-viz` in the workspace "Datta Personal". First deploy of `2649d39` took 7 s.
- Live at `https://current-state-viz.onrender.com`. The root forwards to `/2026/`. Page, `data.json` and `year.mp3` answer 200, the audio answers range requests (206), so seeking works. `README.md`, `render.yaml`, `.env.example` and `2026/CONTEXT.md` answer 404, they are not published.
- The player `current_state_browser` already deploys on every commit (Auto-Deploy: On Commit).

## About removed, intro links, favicons `2026-12-20`, twelfth round

- **Render.** He renamed the project to `current_state` and moved the player and the viz into it. Nothing else to set: the viz deploys on a push that changes `site/`, the player on every commit.
- **No subdomain.** Like the player, the page stays on its `onrender.com` address. Off the list until he brings it back.
- **About is gone**, with its dialog, its config section and `about_steps` in the data. The footer already links to the player and the project page.
- **Intro links.** "a system in Berlin" goes to the project page, "music" to the player. The config writes them as `[text](project)` and `[text](player)`. The data carries `texts.intro` as plain text and `texts.intro_parts` for the page.
- **Stale page files.** The build now deletes files in `site/<year>/` that the template no longer has, so a removed file does not stay online.
- **Badges** in the root README, in the style of the player's README.
- **Favicons**, for review in Figma on the page `current_state_favicons`. Isometric, drawn from scratch, colours bound to the page variables. The player: the device (cabinet with woofer, white collar, dark head with grille and the blue light). The viz: a plate with days as dots. Each in light and dark, `full` (180 and up) and `small` (16 and 32, simplified, thicker lines). Sizes: 16, 32, apple 180, android 192, 512, maskable 512. Not in code until he approves.
- **Final build** on `2026-12-31`, he sets an alarm for it.

## Favicon chosen and deployed `2026-12-20`, thirteenth round

- He moved the favicon sheet onto `current_state_year_recap_2026`, where it belongs. I had wrongly made a new page for it, he deleted that page.
- He chose the player direction, the isometric device, for **both** sites. A green frame with the tag "Chosen for both sites" marks it on the sheet. The viz plate stays on the sheet as the direction not taken.
- Files made from the Figma components: `favicon.svg` (small detail, black lines, white lines in dark mode), `favicon.ico` (16, 32, 48), `favicon-16.png`, `favicon-32.png`, `apple-touch-icon.png` (180, full detail on white), `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `site.webmanifest`.
- In this repo: `template/icons/`, linked from `template/index.html`. The build copies `favicon.ico` to the root of `site/` and links the icon from the forward page.
- In `current_state_browser`: `static/icons/` with its own manifest, linked from `static/index.html`, and a `/favicon.ico` route in `main.py`. Tested locally: every icon answers 200.

Decided the same evening: the 20 days with a news file but no result stay as they are, "no data" without headlines and outside the headline count.

Figma frames brought up to date the same evening: the new title, the two intro links underlined, About gone (frame `8 about` deleted), numbers, month words, mood and theme order and captions as of `2026-12-20`, days 18 to 20 Dec added, 20 Dec as the open day with its sentence and headlines, and the label "Days outside the two main moods" on the export frame.

In the Figma section "Visual directions", direction A carries a green frame and the reason it was chosen: white page and system type, so the days carry all the colour, two blues for the main moods, orange for the rare days, quiet enough to read the headlines, plain enough to print.

## Nightly zip checked `2026-12-21`

- `generation_results_2026-12-21.zip` (written 03:00) holds `news_data.json` next to `pipeline_results.json`: four languages, 19 articles.
- The player serves `2026-12-20`, whose zip also went through the changed backup, so the extra file does not disturb it.
- `2026-12-21` is not on the player yet. That is by design: the player lists a day once its music file is in Dropbox too, and the music of a day is backed up the next night at 02:40. It will appear after the run of `2026-12-22`.

## Rebuilt up to 21 Dec `2026-12-23`

- Built from Dropbox at 00:30 on `2026-12-23`: 319 days, 261 with a mood, 5,173 headlines, year audio 5 min 19 s. The 21 Dec headlines come from the zip's `news_data.json`, the first day that needs no copy from the Pi.
- 21 Dec has no music yet, so its day view has no "Open in player" link.
- **The Pi sent nothing on `2026-12-22`.** No `generation_results_2026-12-22.zip`, and no music for 21 Dec, which the 02:40 backup of that night should have uploaded. The Mac could not reach `newspoet.lan` at the time of the build.

Found the same night: the Pi had lost its Wi-Fi. The 02:40 backup of `2026-12-22` failed with an SSL error on the upload, and the 03:00 run fetched no articles (`news_data_2026-12-22.json` has four empty lists), so it made no music and no zip. He put it back on the network through its setup access point (`RPI_NET_SETUP`, page `http://10.10.1.1:4000`). We ran the backup by hand: the 21 Dec music is in Dropbox now, and the rebuild gives 21 Dec its music and its "Open in player" link. 22 Dec was then redone, see the next section.

## 22 Dec redone on the Pi `2026-12-23`

He asked whether the lost day could be made after all. It could, and it was done at about 01:00 on `2026-12-23`:

1. **News.** The Pi always reads news that is about a day old. NewsAPI was asked for the newest articles up to `2026-12-21T02:00:00Z`, which is what the 03:00 run of 22 Dec would have read: 5 articles in each of the four languages. They replaced the empty `news_data_2026-12-22.json` on the Pi. The empty file is kept as `news_data_2026-12-22.empty.json`.
2. **Mood and prompt.** The pipeline ran once under `faketime` set to `2026-12-22 03:00:00`, so the date in the seed, in the file names and in the zip is 22 Dec. No code on the Pi was changed. The zip `generation_results_2026-12-22.zip` went to Dropbox with the news file inside.
3. **Music.** The wait for the music failed under the faked clock. The generation itself had started, so its result was fetched with the real clock, saved as `world_theme_2026-12-22_03-01-00.wav`, run through the usual fade step and uploaded by the usual backup script. The time in the file name is set by hand.
4. **Page.** Rebuilt: 320 days, 262 with a mood, 5,193 headlines, year audio 5 min 20 s. 22 Dec is a "cautious hope" day.

> [!Note]
> The news of 22 Dec is the real input. The sentence and the music were made a day late, so they are not what the 03:00 run would have produced word for word.

Next time, for the music step: run the generation without `faketime` and rename the file, or wait for the result by its ID as done here.

## Rebuilt up to 29 Dec, tote print in the build `2026-12-30`

He is in France. The Pi is at home and not on Tailscale, so it cannot be reached. That does not matter: the build reads Dropbox, and the Pi had uploaded every night.

- **Build** with `--window-last-day 2026-12-29`: 327 days, 268 with a mood, 59 with no data, 5,309 headlines, year audio 5 min 27 s. `check` says 12 ok, 1 look, 0 broken.
- **Moods.** gentle tension 132, cautious hope 131, the three rare moods as before.
- **25 Dec has no data.** No result zip and no music for that day. Not looked into, the Pi is out of reach.
- **Tote.** He had two bags printed at Printful on `2026-12-23` from a file made by hand out of the Figma frame `Tote A, calendar`. Now every build draws that frame from `data.json`: [../tool/tote.py](../tool/tote.py), rules in [../docs/SPEC.md](../docs/SPEC.md#tote), files in `tote/`, see [../docs/TOOL.md](../docs/TOOL.md#the-tote-print).
- **Decided by me, his to change:** the tote files are ignored by git, the build has no argument to skip the tote, `check` does not test the tote files.
- **Tests.** 60 Python tests, 11 of them for the tote.
- **Figma.** The build does not write to Figma. The frame `Tote A, calendar` keeps the days up to 20 Dec, as printed. Under it, in the same section, the copy `Tote A, calendar, to 29 Dec` has the days up to 29 Dec, all 327 checked against `data.json`.

## Final build `2026-12-31`

- Built from Dropbox at about 12:20, still from France: 329 days, 270 with a mood, 59 with no data, 5,347 headlines, year audio 5 min 29 s. `check` says 12 ok, 1 look, 0 broken.
- **Moods at the end of the year.** gentle tension 133, cautious hope 132, melancholic beauty 3, reflective calm 1, serene resilience 1.
- **31 Dec has its mood but no music yet.** The Pi backs up the music of a day the next night at 02:40. A build after that, on `2027-01-01`, gives 31 Dec its music in the year audio and its "Open in player" link.
- **The tote files in `tote/` now show the year up to 31 Dec.** The ones up to 29 Dec, which the tote clips for the reel were made from, are kept in `reel_build/assets/tote_2026-12-29/` on this Mac.

## Last build of the year, `2027-01-01`

- Built again at about 14:45. The music of 31 Dec was in Dropbox, so 269 days have music now and 31 Dec plays in the year audio. Everything else is the same as on 31 Dec: 329 days, 270 with a mood, 59 with no data, 5,347 headlines. `check` says 12 ok, 1 look, 0 broken.
- **Tote in Printful.** The product template "Tote bag" with the black handle now has the print file of this build, uploaded there as `current_state_2026_tote_print_full_year.png`. It shows 133, 132 and 59. The older file `current_state_2026_tote_print.png` stays in the file library.
- **The order `PF198504287` has the new print too.** Its two black totes were changed to the same file with "Change order". Nothing was charged, the order was already paid. It is still on hold, the hold is his own note to ship after `2027-01-05`. The two yellow Datta+Baum totes in it were not touched.

## Open

- [ ] Why 25 Dec has no data, once the Pi can be reached.
- [ ] Remove the hold on the order `PF198504287` when he is back in Berlin.

## Done

- [x] Put the new print into the order on hold.
- [x] Build once more on or after `2027-01-01`, for the music of 31 Dec.
- [x] Upload `tote/current_state_2026_tote_print.png` to Printful.
