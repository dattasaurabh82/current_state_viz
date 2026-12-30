# Spec: the current_state year page

One page per year. It shows what the current_state system heard that year: one mark per day, the sentence it wrote, the headlines it read, and the music it made.

The design lives in Figma, file `[DRAFT Space] [Datta]`, page `current_state_year_recap_2026`. Frames `1 default` to `10 export A3` are the reference. Where this spec and the frames differ, the frames win and we fix the spec.

---

## How it fits together

```mermaid
flowchart LR
  A["Dropbox<br/>music, zips, news"] --> B["tool<br/>main.py build"]
  B --> C["data.json"]
  B --> D["year.mp3"]
  B --> G["tote print<br/>year folder"]
  C --> E["page<br/>index.html"]
  D --> E
  E --> F["Render<br/>static site"]
```

The **tool** is described in [TOOL.md](TOOL.md). The **page** is a static template in `template/`. It reads one file, `data.json`, and never talks to Dropbox or to the player's API.

---

## Data shape

The full contract is [../schema/data.schema.json](../schema/data.schema.json). This is one year, shortened.

```json
{
  "meta": {
    "year": 2026,
    "first_day": "2026-02-06",
    "last_day": "2026-12-17",
    "seconds_per_day": 1.0,
    "has_audio": true
  },
  "totals": {
    "days": 257,
    "days_no_data": 58,
    "headlines": 5095,
    "minutes_of_music": 128
  },
  "moods": [
    {
      "id": "gentle_tension",
      "label": "gentle tension",
      "days": 124,
      "role": "strong"
    }
  ],
  "themes": [
    {
      "id": "politics",
      "days": 234
    }
  ],
  "regions": [
    {
      "id": "middle_east_north_africa",
      "label": "Middle East and North Africa",
      "column": 1,
      "row": 1,
      "headlines": 375,
      "days": 156
    }
  ],
  "months": [
    {
      "month": "2026-03",
      "words": ["Moyen-Orient", "Khamenei", "Iran-Krieg"]
    }
  ],
  "days": [
    {
      "date": "2026-06-16",
      "mood": "serene_resilience",
      "sentence": "A day of mixed emotions with positive developments in politics and entertainment, but also tension in sports and international relations.",
      "themes": ["politics", "sports", "entertainment"],
      "regions": ["middle_east_north_africa", "europe"],
      "has_music": true,
      "audio_start": 130.0,
      "headlines": [
        {
          "lang": "es",
          "source": "DW (English)",
          "title": "EE.UU. e Irán logran esperado acuerdo de paz",
          "url": "https://example.org/article"
        }
      ]
    }
  ],
  "texts": {
    "title": "current state: 2026",
    "intro": "A slow archive. ...",
    "intro_parts": [
      {"text": "A slow archive. Every day "},
      {"text": "a system in Berlin", "url": "https://..."},
      {"text": " reads the news ..."}
    ],
    "place": "Berlin, daily",
    "footer_credit": "Saurabh Datta, Berlin, ...",
    "links": {
      "player": {"label": "current_state player", "url": "https://..."},
      "project": {"label": "About the project", "url": "https://..."}
    }
  }
}
```

> [!Important]
> Every day of the window is in `days`, also the days with no data. A day with no data has `mood` and `sentence` set to `null`, empty lists, and `has_music` set to `false`.

---

## Rules for the derived data

Nothing on the page is typed in by hand. Every number, list and label comes from these rules.

1. **Window.** `first_day` is the first day of the year that has a news file. `last_day` is the last day that has data, or the day given to the tool.
2. **Mood roles.** The two moods with the most days are the main moods. Of these two, the one with the higher mean `tension_level` gets the role `strong`, the other `light`. Every other mood gets the role `rare`.
3. **Mood labels.** The label is the mood id with underscores replaced by spaces.
4. **Themes.** `dominant_themes` of each day, lower case. A theme's `days` is the number of days that name it.
5. **Regions.** A headline counts for a region when its title names a country of that region, in German, English, Spanish or French, as a whole word. The country names, the country to region table and the place of each region tile (`column`, `row`) are in `tool/data/countries.json`. A region's `days` is the number of days with at least one such headline.
6. **Month words.** For each month, the three names its headline titles use most, compared with the other months. A name is a capitalised word of four letters or more that is never used as an ordinary lower case word in the year's titles. It must appear on at least three days of the month and in at least two of the four languages. Spellings that differ only by accents count as one name, shown the way that month spells it most. The score is `c / (1 + m) * sqrt(c)`, with `c` the month's count and `m` the mean count in the other months.
7. **Totals.** `days` counts days with a mood. `days_no_data` counts the rest of the window. `headlines` counts the headlines of the days with a mood: a day without a result keeps no headlines, also when a news file exists for it. `minutes_of_music` is the number of days with a music file times 30 seconds, in whole minutes.
8. **Year audio.** One slice per day of the window, in order, `seconds_per_day` long. A day without music is silence of the same length. `audio_start` of a day is its position in the window times `seconds_per_day`.

---

## Views

| View | Shows | Reads |
|---|---|---|
| Header | Title, intro, window, four numbers, Export | `meta`, `totals`, config |
| Play row | Play or Pause, progress, length or current day | `meta`, `days[].audio_start` |
| Mood | The moods with their day counts, plus "no data" | `moods`, `totals` |
| Regions | Seven tiles with the headline count, darker means more | `regions` |
| Themes | The eleven themes with the most days, as bars, then "N more" | `themes` |
| Year | Months as rows, days 1 to 31 as columns, one dot per day, month words at the row end | `days`, `months` |
| Day | Date, mood, sentence, themes, "Open in player", headlines by language | one entry of `days` |
| Footer | Credit line, link to the player, link to the project page | config |

---

## States

| State | Figma frame | What changes |
|---|---|---|
| Default | `1 default` | The last day of the window is open. |
| Day hovered | `2 day hovered` | A tooltip with date and sentence. A day with no data shows "no data". |
| Day open | `3 day open` | The day view shows the clicked day. The dot gets a ring. The address gets `?day=YYYY-MM-DD`. A click on the open day closes it: no ring, no day view, `?day=none`. |
| Theme selected | `4 theme selected` | Days without the theme fade. The caption reads "conflict: 87 days". |
| Region selected | `5 region selected` | Days without the region fade. The theme counts are those of the remaining days. |
| Region and theme | `6 region and theme` | Both conditions apply. A day must meet both. |
| Playing | `7 playing the year` | Days after the playing day fade. The day view follows the audio. |
| Mobile | `9 mobile` | Below 900 px. Days as rows, months as columns. Mood, Regions and Themes are tabs for one panel under the play row, Mood is open on load. Export sits in the same row of text buttons. A strip fixed to the bottom shows the open day while the day view is out of sight, a tap on it scrolls to the day view. No tooltip on touch devices. |
| Export | `10 export A3` | The print layout. |

Rules for the interactions:

1. **One selection per filter.** Clicking the selected theme, region or mood again clears it.
2. **Filters combine.** Mood, region and theme are joined with "and".
3. **Opening a day never clears a filter.**
4. **Clicking a day while the year plays** moves the audio to that day. Clicking or dragging on the progress track seeks too, playing or paused, and the left and right arrow keys on the track move one day.
5. **The address carries the open day,** so a day can be shared as a link.
6. **"Open in player"** links to the player with `?date=YYYY-MM-DD`.
7. **Keyboard.** Each day is a button and the year is one tab stop, the open day. Left and right move to the previous and next day, across month ends. Up and down move to the same day number in the previous and next month, or the nearest day that exists. Home and End go to the first and last day of the month. Below 900 px the calendar is turned, so up and down move between days and left and right between months. Enter opens the day, Space plays or pauses. The tooltip follows the focus.

---

## Copy

| Key | Text |
|---|---|
| Title | current state: 2026. The config holds `current state: {year}`, the tool fills in the year of the folder |
| Intro | A slow archive. Every day a system in Berlin reads the news, feels the weight of it, and makes a piece of music. The phrase "a system in Berlin" links to the project page, "music" links to the player |
| Window | Berlin, daily, 06.02.2026 to 17.12.2026 |
| Number labels | days, days with no data, headlines, minutes of music |
| Actions | Export, Play 2026, Pause, Open in player |
| Section labels | Mood, Regions, Themes, Headlines |
| Regions caption | Headlines naming a country, by region |
| Year caption | All days |
| Empty day | no data |
| Languages | German, English, Spanish, French |
| Footer credit | Saurabh Datta, Berlin, © 2026. All rights reserved. The year is filled in the same way |
| Footer links | current_state player, About the project |

In the intro, `[text](key)` makes a link, and the key names an entry of `[links]` in the config file. A key that is not there is an error. The tool writes the intro as plain text under `intro` and as a list of parts under `intro_parts`, each with `text` and, for a link, `url`.

Title, intro, place, footer and links come from the year's config file and are written into `data.json` under `texts`, so the page reads one file. Dates and numbers in the copy are filled from the data.

---

## Look

The Figma variables and the CSS variables carry the same names.

| Variable | Value | Used for |
|---|---|---|
| `color/canvas` | `#ffffff` | Page |
| `color/ink` | `#000000` | Text, rules, bars, region tiles |
| `color/muted` | `#767676` | Labels, month words. The lightest grey that still reads on white at small sizes (4.5 to 1) |
| `color/muted-strong` | `#666666` | Footer credit |
| `color/track` | `#e5e5e5` | Progress track |
| `color/footer` | `#f1f1f1` | Footer band |
| `mood/gentle-tension` | `#1f3fff` | Role `strong` |
| `mood/cautious-hope` | `#b9c5ff` | Role `light` |
| `mood/rare` | `#ff4d00` | Role `rare` |
| `mood/no-data` | `#c8c8c8` | Outline of an empty day |

> [!Note]
> The colours belong to the roles, not to the mood names. Next year the two main moods may have other names and still get the two blues.

Type is the system font of the device, at regular weight, medium for actions. No web font is loaded and no monospace is used.

```css
font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
```

Sizes in px: 44 title, 24 numbers, 20 date, 18 sentence, 14 intro, 13 caption, 12 body, 11 small, 10 labels, 9 day numbers.

The favicon is the current_state device in isometric, the same icon as on the player. Its design is the `favicon/player` component on the Figma page `current_state_year_recap_2026`. The files are in `template/icons/`: an SVG that switches to white lines in dark mode, PNGs at 16 and 32, an `.ico`, the 180 px icon for the iPhone home screen, 192 and 512 for Android, a maskable 512 and the web manifest.

Other details: one 2 px black rule under the header, no boxes, no shadows, square corners except the day dots, light theme only.

---

## Export

"Export" opens the browser's print dialog. A print stylesheet lays the page out as `10 export A3`: header, the year, the mood line, the days of the rare moods with their sentences under the label "Days outside the two main moods", the credit and the player address. Filters, play row and day view are not printed. Links in the intro print as plain underlined text.

---

## Tote

Every build also draws the year for a tote bag. It is the year view reduced to what reads on fabric: the title, one row of days per month, the moods with their day counts, and the address of the player. No sentence, no day numbers, no headlines.

The design is the frame `Tote A, calendar` in the Figma section "Tote print, Printful all-over tote", on the same page as the other frames. Where this spec and the frame differ, the frame wins.

- **Made for:** the All-Over Print Tote Bag of Printful. Its print file is 17 x 33 in: the front on top, the back below it turned by 180 degrees, the fold in the middle.
- **One side** is 2550 x 2475 px, 150 px to the inch. The print file has twice the pixels, 5100 x 9900 px at 300 to the inch.
- **Nothing is typed.** The title and the player address come from `texts`, the days from `days`, the legend from `moods` and `totals.days_no_data`, the colours and the font from `template/css/tokens.css`, the words "no data" from `template/js/copy.js`.
- **Colours** follow the roles, as on the page. A day with no data is a grey ring. A day outside the window is left out.
- **Legend:** three columns. The moods in the order of `moods`, each with its number of days in grey, then "no data" when the year has such days.
- **Place.** The drawing is centred on the bag face as it hangs, 1198 px from the top of a side. It has to stay inside the part Printful keeps clear of the seams, x 300 to 2250 and y 485 to 2135. If it does not fit, no file is written and the build says `look`.
- **Sizes in px:** 156 title, 49 for a day with a gap of 5, 32 month label, 56 legend text and legend dot, 30 address, 100 between the blocks.

The files go to `<year>/tote/`, see [TOOL.md](TOOL.md#the-tote-print). They are not part of the page and are not published.

---

## Not in this version

- Audio measures, tempo, prompt words.
- A real map. Regions are tiles.
- "Its sentence begins". The data keeps the sentences, the page shows no count of openings.
- Dark theme.
