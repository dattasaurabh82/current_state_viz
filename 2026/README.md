# current state: 2026

This folder is the year page for 2026 and the files that made it.

How a year is built is in the [main README](../README.md). This file only holds what is true for 2026 and for no other year.

---

## What is in here

```text
2026/
  report.toml     the texts of this year's page
  README.md       this file
  CONTEXT.md      the working log of how this year's page came about
  downloads/      the files from Dropbox, ignored by git
  tote/           the tote print of this year, ignored by git
```

The built page is in [../site/2026/](../site/2026/). That folder is what Render publishes.

> [!WARNING]
> Do not edit the files in `site/2026/`. Edit [../template/](../template/) or [report.toml](report.toml) and build again, the build writes them over.

---

## Only true for 2026

1. **The window starts on `2026-02-06`.** That is the first day with a news file.

2. **The news files are not in Dropbox.** Until `2026-12-20` the nightly backup carried no news file. We copied them once from the Pi into `downloads/news/`. From `2026-12-21` the nightly zip is set up to carry the news file.

3. **20 days have a news file but no result.** The machine read the news, but no mood and no music came out. The page shows them as "no data" without headlines, and they are not in the headline count. We decided to keep it that way.

4. **Two headlines have no title** (`2026-04-20`, `2026-04-22`). They are in the count, the page does not show them.

5. **`2026-12-22` was made a day late.** The Pi had no Wi-Fi that night. On `2026-12-23` we fetched the news that run would have read and ran the pipeline dated 22 Dec. The headlines are the real input, the sentence and the music were made a day late. How it was done is in [CONTEXT.md](CONTEXT.md).

> [!IMPORTANT]
> Keep `downloads/news/`. Git ignores it, so it exists only on this Mac and on the Pi. Without it a build of 2026 has no headlines before `2026-12-21`.

---

## The numbers

We do not write the numbers of the year into this file. They are in `data.json`, and this prints them:

```bash
./main.py check --year 2026
```

---

## The decisions

Why the page looks and works the way it does is in [CONTEXT.md](CONTEXT.md), round by round.
