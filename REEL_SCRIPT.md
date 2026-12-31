# Reel script: current state, 2026

A short video about the year of current_state: the device, the player, the year page, and the poster and tote that come out of it.

This file is the plan and the log of the reel. It lives on the temp branch `temp/reel-2026` only. We delete the branch when the video is done.

---

## The frame

- **Voice only.** My voice, no face, no human footage.
- **Picture.** A collage of hard, short cuts on a white canvas, in the look of the year page: black type, two blues, orange. The dot is the motif.
- **Format.** 9:16, 1080 x 1920, 30 frames a second.
- **Length.** 78 seconds. The voice take is 86 seconds, the pauses are tightened.
- **Where it goes.** Instagram Reels and YouTube Shorts. Later, not yet.
- **No end card.** The links go in the bio or in the comments, not in the video.
- **The data is frozen.** Everything shows the year up to `2026-12-29`. No new build of the year page for this film, so the tote clips stay valid.
- **Nothing new is drawn.** We reuse what exists: photos, diagrams, the tote clips, screenshots of the sites. We only crop, zoom, move and cut.

---

## Where things are

Both folders are ignored by git on this Mac, on every branch.

```text
reel_footage/            the five news videos, and voice_transcript.json
reel_build/
  tools/                 the throwaway scripts: voice.py, capture.sh
  audio/                 voice_tight.wav, voice_timeline.json, later the music
  assets/site_photos/    24 photos and drawings from the project page
  assets/repo/           14 photos and diagrams from the current_state repo
  assets/screens/        32 screenshots of the player and the year page
  news/                  the short cuts from the news videos
  sections/              one silent clip per section
  qa/                    contact sheets for checking
  out/                   the finished films
current_state_tote_instagram/   my tote clips, stills, poster and the voice take
```

---

## Steps

1. [x] **Plan.** This file.
2. [x] **Voice.** Transcribed with word timings, pauses tightened, cleaned and levelled. `reel_build/audio/voice_tight.wav`, 78.3 s.
3. [x] **Assets.** Photos pulled from the project page, repo photos copied, both sites captured in phone and desktop layout.
4. [x] **News cuts.** 15 cuts in `reel_build/news/`, made by `reel_build/tools/news_cuts.sh`. First frames on `reel_build/qa/news_cuts.jpg`.
5. [x] **Music.** Eight archive tracks in `reel_build/audio/music/`, and `reel_build/audio/music_sampler.m4a` to pick from by ear.
6. [x] **Sections.** Nine clips in `reel_build/sections/`, built by six builders from [reel_build/BUILDERS.md](reel_build/BUILDERS.md). One script per section in `reel_build/tools/`, one contact sheet per section in `reel_build/qa/`.
7. [x] **Assemble.** `reel_build/tools/assemble.py` joins the sections and mixes the sound. `reel_build/tools/captions.py` adds the captions.
8. [ ] **Review.** First cut of the four films is in `reel_build/out/`, see [The versions](#the-versions). What is known to be off is under [First cut](#first-cut).

---

## Who does what

- **The lead (Claude, this chat)** writes the briefs, picks the news moments, checks every clip frame by frame and assembles.
- **Builders (Sonnet agents)** each make one or two sections with ffmpeg, from a brief with exact files, frame counts and moves. A builder only writes into `reel_build/sections/` and `reel_build/qa/`.
- **Builder 1:** S1 and S6, the dots and the year page.
- **Builder 2:** S2 and S5, the device photos.
- **Builder 3:** S3, in two forms, with and without the news flashes.
- **Builder 4:** S4, the player.
- **Builder 5:** S7, the run of the five events.
- **Builder 6:** S8, poster and tote.

Every section is a silent clip, 1080 x 1920, 30 frames a second, H.264. Its length in frames is in `reel_build/audio/voice_timeline.json`.

---

## How a section is tagged

- `[Time]:` where it sits in the tight voice, and its length in frames.
- `[CUT: ...]` what we see.
- `[Voice]:` what I say, as recorded.
- `[Visual req]:` the files it is made from.
- `[Cut notes]:` pace, moves, sound.

---

## Section 1: The year in dots

[Time]: 0.00 to 5.98, 179 frames

[CUT: the dots build up, then the whole year]

[Voice]: So this is 2026, the whole year, one dot, one day.

[Visual req]: `current_state_tote_instagram/mp4/tote_dots_4x5.mp4` (the dots building up), `assets/screens/viz_all_m.png`.

[Cut notes]: The dots clip on white, scaled to the width. On "one dot, one day" a slow push into the grid of the year page.

---

## Section 2: The device

[Time]: 5.98 to 16.64, 320 frames

[CUT: fast cuts of the device]

[Voice]: Let me back up. Start of the year, I built this thing. It's kind of like a radio, like the one our grand-grands had in their kitchen, but weird.

[Visual req]: `assets/site_photos/` (the studio shots `PXL_20260123_*`, the square product shots, the two drawings, `back_poker`, the two renders), `assets/repo/current_state_header_img.001.png`, `assets/repo/PCB_render.png`.

[Cut notes]: About 20 cuts, 10 to 20 frames each, faster towards "but weird". Photos cropped to fill 9:16, drawings on white. Hold the hero studio shot on "radio".

---

## Section 3: What it does at night

[Time]: 16.64 to 27.78, 334 frames

[CUT: the machine reading, judging, composing]

[Voice]: Every night at 3 a.m.-ish Berlin time, it reads the news from all around the world, figures out the mood, and makes a little piece of music out of it.

[Visual req]: `assets/repo/web-monitor-preview-1.png` to `3.png`, `assets/site_photos/code_scrnshot_1856.png`, `assets/repo/How_It_Works.png`, `PipelineOverview.png`, `PromptArchitecture.png`, and for form A the five news cuts in `reel_build/news/`.

[Cut notes]: Two forms. **A:** on "reads the news" five flashes, 15 frames each, with their own sound. **B:** no flashes, the web monitor scrolls instead. Then a slow move across the pipeline diagram on "figures out the mood", ending on the prompt diagram on "music".

---

## Section 4: The player

[Time]: 27.78 to 36.98, 276 frames

[CUT: the player jumping between days]

[Voice]: And you can actually listen to them. Every night, track is online. Pick a day, and you can just press play and listen to what was generated.

[Visual req]: `assets/screens/player_*_m.png`, eight days.

[Cut notes]: Full-frame phone layout. Hard cuts between days so the colour of the page jumps. Push in on the date field on "pick a day", on the play bar on "press play". The music switches to the track of the day on screen.

---

## Section 5: The gaps

[Time]: 36.98 to 47.16, 305 frames

[CUT: the bench, the inside, then the empty rings]

[Voice]: I just let it run throughout the whole year. Some night it crashed, some night it lost Wi-Fi, and there were a few other things. Those are these little empty dots that you see.

[Visual req]: `assets/repo/net-reset-*.jpg`, `opening_fornt_panel_to_access_inners.jpg`, `radar_embedded_*.jpg`, the behind-the-scenes shots `IMG_2025*` in `assets/site_photos/`, `assets/screens/viz_all_m.png`.

[Cut notes]: Six to eight photo cuts on "crashed" and "Wi-Fi". On "empty dots" a close push into the empty rings of May and July on the year page.

---

## Section 6: The year as one picture

[Time]: 47.16 to 58.18, 331 frames

[CUT: the year page, the legend, the two blues]

[Voice]: So, now I'm turning that year into one picture. Two moods, pretty much gentle tension, cautious hope came out. Basically a tie, I would say.

[Visual req]: `assets/screens/viz_all_m.png`, `viz_tension_m.png`, `viz_hope_m.png`, and the desktop ones `*_d.png` for the wide view.

[Cut notes]: Whole page first. On "gentle tension" cut to the page filtered to that mood, on "cautious hope" to the other. On "a tie" close on 132 and 131 in the legend.

---

## Section 7: Why

[Time]: 58.18 to 66.42, 247 frames

[CUT: the five events, each landing on its dot]

[Voice]: Which sounds about right, right? Wars, ups, downs, stuff we have quite honestly just normalized in society.

[Visual req]: the five news cuts in `reel_build/news/`, `assets/screens/viz_day_*_m.png`.

[Cut notes]: In year order: Iran, Artemis, the peace deal, Oregon, the midterms. Each event is about 45 frames: the news cut with its sound, then the year page with that day ringed. Version B has all its news here.

---

## Section 8: Poster and tote

[Time]: 66.42 to 78.27, 355 frames

[CUT: the poster on a wall, then the tote]

[Voice]: Anyhow, it's going to be a poster and maybe a tote, so you can hang the year around your house or carry it around.

[Visual req]: `current_state_tote_instagram/poster.jpeg`, `mp4/tote_punch_long_4x5.mp4`, `mp4/tote_panels_4x5.mp4`, `stills/tote_still_*_4x5.jpg`.

[Cut notes]: Poster first with a slow push. Tote clips on "tote". End on the close tote still and hold it for the last 1.6 seconds, where the voice is over.

---

## The news cuts

| No. | Video | Dot | Used in |
|---|---|---|---|
| 01 | CBS Sunday Morning, the strikes on Iran | `2026-03-02`, orange | S3 form A, S7 |
| 02 | SciNews, Artemis II splashdown | `2026-04-03`, light blue | S3 form A, S7 |
| 03 | The History Goat, the peace deal | `2026-06-16`, orange | S3 form A, S7 |
| 04 | 6abc Philadelphia, the Oregon school | `2026-10-17`, orange | S3 form A, S7 |
| 05 | CBS New York, the midterms | `2026-11-05`, blue | S3 form A, S7 |

The cuts keep their own sound.

What was picked, each as a file in `reel_build/news/`:

| Event | Flash, half a second | Run, about a second, two choices |
|---|---|---|
| Iran | `n01_flash`: a ship fires a missile | `n01_run_a`: a jet leaves the carrier. `n01_run_b`: Khamenei |
| Artemis II | `n02_flash`: the three parachutes | `n02_run_a`: Orion and the Earth. `n02_run_b`: the parachutes |
| Peace deal | `n03_flash`: the slide "Final comprehensive agreement" | `n03_run_a`: the delegations. `n03_run_b`: soldiers with white flags |
| Oregon | `n04_flash`: the "Special report" title | `n04_run_a`: a shop sign. `n04_run_b`: police at the school, with the ticker |
| Midterms | `n05_flash`: the election studio | `n05_run_a`: the studio. `n05_run_b`: the hall |

> [!Important]
> Video 03 is not news footage. It is an explainer illustrated with generated pictures. Only its slide is used. A real clip of the deal would be better here.

No child is shown in the Oregon cuts.

---

## Sound

- **Voice.** `reel_build/audio/voice_tight.wav`: pauses cut to 0.4 s, noise reduced, levelled to -17 LUFS.
- **Music.** Only the machine's own tracks, from `2026/downloads/music/`. All of it is slow ambient, 62 to 74 BPM, so the pace comes from the cuts. First idea: the tracks of the five event days in year order.
- **News.** A blip of the original sound under each cut.
- **Effects.** One soft tick on the dots. Nothing else.

The sampler plays ten seconds of each track, in this order:

| At | Day | Why this day | The machine's own description |
|---|---|---|---|
| 0:00 | `2026-03-02` | Iran | Ambient orchestral, melancholic, 67 BPM |
| 0:11 | `2026-04-03` | Artemis II | Ambient electronic, hopeful, building, 71 BPM |
| 0:21 | `2026-06-16` | Peace deal | Ambient post-rock, calm and building, 70 BPM |
| 0:32 | `2026-10-17` | Oregon | Ambient orchestral, melancholic, 66 BPM |
| 0:42 | `2026-11-05` | Midterms | Cinematic ambient, hopeful, 74 BPM |
| 0:53 | `2026-02-08` | First days | Cinematic ambient, hopeful, 71 BPM |
| 1:04 | `2026-08-26` | The calm day | Ambient new age, contemplative, 62 BPM |
| 1:14 | `2026-12-24` | Late December | not looked up |

**Captions.** The ffmpeg on this Mac cannot draw text. The caption lines are drawn as pictures by Chrome, like the tote print, and laid over the film.

---

## The versions

Four films for the review, in `reel_build/out/`.

| File | News | Captions |
|---|---|---|
| `reel_A.mp4` | Two bursts: flashes in S3, the run in S7 | no |
| `reel_A_captions.mp4` | Two bursts | yes |
| `reel_B.mp4` | One burst, in S7 | no |
| `reel_B_captions.mp4` | One burst | yes |

---

## First cut

Made on `2026-12-31`. Each film is 78.2 s, 1080 x 1920, about 34 MB, sound at -15 LUFS.

Reel B is the favourite so far, nothing is final. The reel was posted and boosted on Instagram on `2026-12-31`. LinkedIn is next, then a plan for Instagram. The fixes of round 1 are briefed in [reel_build/BUILDERS.md](reel_build/BUILDERS.md).

Known to be off:

- [x] **Music.** The five event-day tracks in year order, each for a fifth of the film, 13 dB under the voice. Left as it is.
- [x] **Captions.** 64 lines. The last one reads "the year around yourself". Left as it is.
- [ ] **Numbers.** The tote and the poster show the counts of `2026-12-20` (126 and 129), the year page those of `2026-12-29` (132 and 131). Left as it is.
- [x] **Section 7.** "Wars" now lands on Iran, "ups" on Artemis, "downs" on the peace deal, the rest on Oregon and the midterms. Fixed in round 1.
- [x] **Section 3.** The web monitor, the code and the diagrams are now large and move sideways. Fixed in round 1. The prompt diagram moves fast.
- [x] **Section 6.** The mood list is a large card with all six rows. Fixed in round 1.
- [x] **Section 8.** The tote clip now uses its first 7 seconds at 1.5 times speed, the title stays in the frame. Fixed in round 1.

Rules that came out of the build: anything with text is a card on white and is never cropped. Site pictures come from the local preview of this branch, so they stay at `2026-12-29` although the live site moved on.

---

## The threads

- **The device.** current_state, a Raspberry Pi that runs every night at 03:00. Project page: [dattasaurabh.com/Current-State](https://www.dattasaurabh.com/Current-State). Code: [github.com/dattasaurabh82/current_state](https://github.com/dattasaurabh82/current_state).
- **The player.** Every night's track, by day: [current-state-browser.onrender.com](https://current-state-browser.onrender.com).
- **The year page.** One dot per day: [current-state-viz.onrender.com](https://current-state-viz.onrender.com). Made by this repo, see [README.md](README.md).
- **The tote.** Drawn by every build into `2026/tote/`, see [docs/TOOL.md](docs/TOOL.md#the-tote-print). Printed at Printful.
- **The poster.** Planned. The year page has an A3 print layout, see [docs/SPEC.md](docs/SPEC.md#export).
- **Figma.** File `[DRAFT Space] [Datta]`, page `current_state_year_recap_2026`.

---

## Decided

- No Ryoji Ikeda. The music is the archive.
- The two films on the project page are not used.
- The news videos are used with their sound. Sources can be named in the caption.
- The photos of the project page are used.
- No transcription service: the voice was transcribed on this Mac.

---

## Left out of the voice

They can go in the caption.

- The speaker under the device comes from the Teenage Engineering and IKEA collaboration.
- The models: Llama for the mood, MusicGen for the music, both from Meta.
- The references for the year page: Edward Tufte, and the Feltron reports.

---

## Open

- [ ] The last line was transcribed as "hang the ear around yourself". Written here as "hang the year around your house". Check by ear.
- [ ] Pick the music by ear from the sampler.
- [ ] Caption text, and the links for the bio or the comments.
- [ ] At the end: delete the transcription model from this Mac, and this branch.
