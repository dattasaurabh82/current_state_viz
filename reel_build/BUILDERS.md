# Briefs for the builders

Each builder makes the clips of its sections with ffmpeg and checks them. The lead checks again and assembles. The film itself is described in [../REEL_SCRIPT.md](../REEL_SCRIPT.md).

All paths below are relative to `reel_build/` unless they start with `current_state_tote_instagram/`, which sits next to it in the repo folder.

---

## Rules for every builder

1. **Write only** into `sections/`, `qa/` and `tools/`. Read anything. No git, no installs, nothing deleted that you did not make.
2. **Every clip:** 1080 x 1920, 30 frames a second, H.264 (`libx264 -crf 16 -pix_fmt yuv420p`), no sound, and exactly the number of frames in its brief.
3. **The canvas is white**, `#ffffff`.
4. **Card rule.** Anything with text on it (screenshots that are not already 1080 x 1920, diagrams, the tote, the poster, news cuts) is never cropped. It is scaled to 1000 px wide and centred on the white canvas. News cuts are cards of the full 1080 px width.
5. **Cover rule.** Photos of the device with no text may fill the frame: `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920`.
6. **Full-frame stills.** Files in `assets/derived/grid_*.png` and `assets/screens/player_*_m.png` are already 1080 x 1920 and go in as they are.
7. **Cuts are hard.** No fades, no wipes unless the brief says so.
8. **A push** is a slow zoom. Build the still of the shot first, scale it to 2160 x 3840, then `zoompan` to 1080 x 1920, so it does not jitter. `z` goes linearly from 1 to the end value over the frames of the shot. The brief gives the point to zoom towards as a share of width and height.
9. **No text is added.** The ffmpeg here has no `drawtext` and no `subtitles`.
10. **The shell is fish.** Put the commands in `tools/build_<section>.sh` and run it with `bash`. The script starts with two comment lines that say what it makes.
11. **Check.** Count the frames with `ffprobe -count_frames`. Make a contact sheet `qa/<section>.jpg`: 16 frames spread evenly, each 216 x 384, tiled 8 x 2. Look at it. Fix what is wrong before reporting.
12. **Report** in at most 10 lines: frames, what each shot shows on the sheet, what still looks wrong.

---

## S1, the year in dots, 179 frames

Voice: "So this is 2026 (frame 53), the whole year (116), one dot (139), one day (171)."

1. Frames 0 to 52: the first 53 frames of `current_state_tote_instagram/mp4/tote_dots_4x5.mp4`, as a card.
2. Frames 53 to 135: `assets/derived/grid_all.png` revealed from top to bottom over the first 60 frames (white canvas first, then `xfade=transition=wipedown`), then held.
3. Frames 136 to 178: push on `grid_all.png` from 1 to 1.25 towards 45 % of the width, 40 % of the height.

## S6, the year as one picture, 331 frames

Voice: "now I'm turning that year into one picture (89). Two moods (124), gentle tension (158 to 200), cautious hope (202 to 244). Basically a tie (268 to 295)."

1. Frames 0 to 113: `assets/screens/viz_all_m.png`, push from 1 to 1.06 towards the centre.
2. Frames 114 to 157: `assets/derived/legend.png` as a card of the full 1080 width, centred.
3. Frames 158 to 201: `assets/derived/grid_tension.png`.
4. Frames 202 to 267: `assets/derived/grid_hope.png`.
5. Frames 268 to 330: the close view of the tie. Crop the first two rows of the mood list ("gentle tension 132", "cautious hope 131") out of `assets/screens/desk4_all.png` (5760 x 3600, the list is in the left column). Find the box by looking at the picture. Put the crop on white as a card 1000 px wide, push from 1 to 1.05.

## S2, the device, 320 frames

Voice: "Let me back up (40). Start of the year, I built this thing (108). It's kind of like a radio (157), like the one our grand-grands had in their kitchen (272), but weird (305)."

Look at everything in `assets/site_photos/` first (make yourself a contact sheet). The `PXL_20260123_*` files are the studio shots, the other `PXL_*` and `IMG_*` are square shots, the two `Current-State-*` files are drawings, `enclosure_*` and `Assembly_*` are renders. Also use `assets/repo/PCB_render.png`.

1. Frames 0 to 58: one studio shot, cover rule, push from 1 to 1.08.
2. Frames 59 to 121: four cuts of other studio or square shots of the whole device, cover rule.
3. Frames 122 to 178: the best single shot of the device on the speaker, cover rule, held, push from 1 to 1.05. This is "a radio".
4. Frames 179 to 288: nine or ten cuts that get faster, from 16 frames each down to 8: drawings and renders as cards, close photos by the cover rule, the PCB render as a card.
5. Frames 289 to 319: the strangest looking picture of the set, held.

Do not use the two GIF files. Do not use a photo twice.

## S5, the gaps, 305 frames

Voice: "I just let it run throughout the whole year (71). Some night it crashed (113), some night it lost Wi-Fi (173), and there were a few other things (205). Those are these little empty dots that you see (233 to 298)."

1. Frames 0 to 89: `assets/repo/current_state_header_img.001.png` is three photos side by side, each a third of the width. Cut it into its three photos and show each for 30 frames by the cover rule.
2. Frames 90 to 129: `assets/repo/opening_fornt_panel_to_access_inners.jpg`, cover rule.
3. Frames 130 to 178: `assets/repo/net-reset-base-img-blink-fast.jpg` then `net-reset-base-img-rst-btn-longpress.jpg`, as cards, about 24 frames each.
4. Frames 179 to 232: `assets/repo/radar_embedded_RCWL-0516.jpg` then `radar_embedded_RD-03D.jpg`, as cards, 27 frames each.
5. Frames 233 to 304: `assets/derived/grid_all.png`, push from 1 to 2 towards 38 % of the width, 51 % of the height. That is where the empty rings of May and July are.

## S3, what it does at night, 334 frames, two clips

Voice: "Every night at 3 a.m.-ish Berlin time (111), it reads the news (130 to 147) from all around the world (190), figures out the mood (198 to 223), and makes a little piece of music (267 to 298) out of it."

Make `sections/S3A.mp4` and `sections/S3B.mp4`. They differ only in shot 2.

1. Frames 0 to 127: `assets/repo/web-monitor-preview-1.png` as a card for 64 frames, then `web-monitor-preview-3.png` as a card for 64 frames. Each with a push from 1 to 1.06.
2. Frames 128 to 197, 70 frames.
   - **S3A:** the five flashes, 14 frames each, in this order: `news/n01_flash.mp4`, `n02_flash.mp4`, `n03_flash.mp4`, `n04_flash.mp4`, `n05_flash.mp4`. Each is 1920 x 1080, shown as a card of the full width (1080 x 608), centred on white. Use the first 14 frames of each.
   - **S3B:** `assets/site_photos/code_scrnshot_1856.png` as a card, push from 1 to 1.06.
3. Frames 198 to 266: `assets/repo/PipelineOverview.png` as a card, push from 1 to 1.15 towards the centre.
4. Frames 267 to 333: `assets/repo/PromptArchitecture.png` as a card for 33 frames, then `assets/repo/web-monitor-preview-2.png` as a card for 34 frames.

## S4, the player, 276 frames

Voice: "And you can actually listen to them (52). Every night, track is online (128). Pick a day (155 to 163), and you can just press play (193 to 201) and listen to what was generated."

All pictures are `assets/screens/player_<day>_m.png`, full frame.

1. Frames 0 to 72: `player_2026-02-08_m.png`, push from 1 to 1.05 towards the centre.
2. Frames 73 to 154: eight cuts, 10 frames each, then 2 more frames on the last: days `2026-03-02`, `2026-04-03`, `2026-06-16`, `2026-08-26`, `2026-10-17`, `2026-11-05`, `2026-12-24`, `2026-03-02`.
3. Frames 155 to 192: `player_2026-06-16_m.png`, push from 1 to 1.8 towards the date field. Find it by looking: it is near the top left, about 25 % of the width and 23 % of the height.
4. Frames 193 to 275: the same picture, push from 1 to 1.5 towards the play bar, about 50 % of the width and 85 % of the height. Check both points on the sheet and correct them.

## S7, why, 247 frames

Voice: "Which sounds about right, right? (55) Wars (73), ups (103), downs (125), stuff we have quite honestly just normalized in society (232)."

Five events, in this order, 49 frames each, the last one 51. Each event is one layout on white, held for its frames:

- Top: the news cut playing, as a card of the full width (1080 x 608), its top edge at y = 200.
- Under it: `assets/derived/dayline_<day>.png` (1080 x 300), its top edge at y = 880.
- Under that: a band of `assets/derived/grid_day_<day>.png`, 700 px high (`crop=1080:700:0:<offset>`), its top edge at y = 1220. The offset is in the table. It is chosen so that the ringed day is inside the band. Check on the sheet that the black ring is visible for every event.

| Event | News cut | Day | Offset |
|---|---|---|---|
| 1 | `news/n01_run_a.mp4` | `2026-03-02` | 0 |
| 2 | `news/n02_run_a.mp4` | `2026-04-03` | 0 |
| 3 | `news/n03_flash.mp4`, slowed to fill its frames | `2026-06-16` | 630 |
| 4 | `news/n04_run_b.mp4` | `2026-10-17` | 690 |
| 5 | `news/n05_run_a.mp4` | `2026-11-05` | 0 |

The news cuts are 1.6 s long, 48 frames. Hold the last frame where one is short.

## S8, poster and tote, 355 frames

Voice: "it's going to be a poster (64) and maybe a tote (119), so you can hang the year around your house or carry it around (292)."

A first version exists, `tools/build_S8.sh`. It broke the card rule: the title on the tote was cut off. Rebuild it.

1. Frames 0 to 104: `current_state_tote_instagram/poster.jpeg`. Crop its centre to 1900 x 1425, show it as a card, push from 1 to 1.06.
2. Frames 105 to 244: `current_state_tote_instagram/mp4/tote_punch_long_4x5.mp4` at double speed, as a card (1000 x 1250), exactly 140 frames.
3. Frames 245 to 354: `current_state_tote_instagram/stills/tote_still_4_4x5.jpg` as a card, push from 1 to 1.05. The whole title "current state: 2026" must be readable.

---

# Fix round 1

After the first cut. Each fix changes the script of its section and rebuilds the clip and its contact sheet. Frame counts stay the same. The rules above still hold, with one new move:

**A pan.** A picture that is too wide for the frame is scaled to the height the brief gives, placed on the white canvas centred vertically, and moved from its left edge to its right edge over the frames of the shot, at constant speed (`overlay` with `x` as an expression of `t`). Its text is allowed to enter and leave at the sides. This replaces the card for the pictures named below.

## Fix S7, so that "Wars" lands on Iran

Voice frames: "Which sounds about right, right? (55) Wars (73), ups (103), downs (125), stuff we have quite honestly just normalized (206) in society (232)."

The layout of each event stays (news card at y = 200, day line at y = 880, grid band at y = 1220 with the same offsets). Only the lengths and the news cuts change:

| Event | Frames | News cut in the card |
|---|---|---|
| Iran, `2026-03-02` | 0 to 102 | `news/n01_run_a.mp4` for frames 0 to 54 (hold its last frame), then `news/n01_run_b.mp4` for frames 55 to 102 |
| Artemis, `2026-04-03` | 103 to 124 | first 22 frames of `news/n02_run_a.mp4` |
| Peace deal, `2026-06-16` | 125 to 147 | first 23 frames of `news/n03_flash.mp4`, at normal speed |
| Oregon, `2026-10-17` | 148 to 205 | `news/n04_flash.mp4` for frames 148 to 171, then first 34 frames of `news/n04_run_b.mp4` |
| Midterms, `2026-11-05` | 206 to 246 | first 41 frames of `news/n05_run_a.mp4` |

## Fix S3, so that the screens can be read

Both clips, `S3A.mp4` and `S3B.mp4`. Shot 2 of S3A (the five flashes) stays as it is.

1. Frames 0 to 63: `assets/repo/web-monitor-preview-1.png`, pan, scaled to 1500 px high. Frames 64 to 127: `web-monitor-preview-3.png`, the same.
2. S3B only, frames 128 to 197: `assets/site_photos/code_scrnshot_1856.png`, pan, scaled to 1300 px high.
3. Frames 198 to 266: `assets/repo/PipelineOverview.png`, pan, scaled to 1400 px high.
4. Frames 267 to 299: `assets/repo/PromptArchitecture.png`, pan, scaled to 800 px high. Frames 300 to 333: `assets/repo/web-monitor-preview-2.png`, pan, scaled to 1500 px high.

## Fix S6, shot 2, the mood list

Frames 114 to 157. Crop the whole mood list (the six rows from "gentle tension" to "no data", with their numbers) out of `assets/screens/desk4_all.png`, the same way the two rows of the tie were cropped for shot 5. Show it as a card 1000 px wide. Check on the sheet that all six rows and their numbers are inside the crop.

## Fix S8, shot 2, the title must stay in the frame

Frames 105 to 244. Use only the first 7.0 seconds of `tote_punch_long_4x5.mp4`, at 1.5 times speed (`setpts=PTS/1.5`), exactly 140 frames, as a card. Then check: make an extra sheet `qa/S8_shot2.jpg` with every 8th frame of frames 105 to 244 and confirm that the title "current state: 2026" is in the frame wherever the bag is shown close. If it still leaves the frame, shorten the source further (6.5 s at 1.4 times speed) and say so.
