# Reel script: current state, 2026

A short video about the year of current_state: the device, the player, the year page, and the poster and tote that come out of it.

This file lives on the temp branch `temp/reel-2026` only. We delete the branch when the video is done.

---

## The frame

- **Voice only.** My voice, no face.
- **Picture.** A collage of cuts: footage of the earlier work, plus the new things, which we do not have yet.
- **Length.** About 55 seconds, about 155 words of voice.
- **Where it goes.** Instagram Reels and YouTube Shorts. Later, not yet.
- **No end card.** The links go in the bio or in the comments, not in the video.

---

## How a section is tagged

Every section has the same four tags.

- `[CUT: ...]` what we see.
- `[Voice]:` what I say.
- `[Visual req]:` what footage or graphic we need for it. Empty for now.
- `[Cut notes]:` timing, transitions, sound. Empty for now.

---

## Section 1: The year in dots

[CUT: the year as dots, slow push in]

[Voice]: So this is 2026. The whole year. One dot, one day.

[Visual req]:

[Cut notes]:

---

## Section 2: The device

[CUT: old footage, the device sitting on the speaker]

[Voice]: Let me back up. Start of the year I built this thing. It's kind of a radio. Like the one our grand-grands had in the kitchen. But weird.

[Visual req]:

[Cut notes]:

---

## Section 3: What it does at night

[CUT: the device at night, headlines, a waveform]

[Voice]: Every night, 3 a.m.-ish Berlin time, it reads the news from all around the world, figures out the mood, and makes a little piece of music out of it.

[Visual req]:

[Cut notes]:

---

## Section 4: The player

[CUT: the player on a phone, scrolling days, tapping one]

[Voice]: And you can actually listen to them. Every night's track is online. Pick a day, press play.

[Visual req]:

[Cut notes]:

---

## Section 5: The gaps

[CUT: close on the empty rings]

[Voice]: I just let it run all year. Some nights it crashed. Some nights it lost Wi-Fi. Those are the empty ones.

[Visual req]:

[Cut notes]:

---

## Section 6: The year as one picture

[CUT: the year page, the legend]

[Voice]: So now I'm turning that year into one picture. Two moods, pretty much. Gentle tension. Cautious hope. Basically a tie.

[Visual req]:

[Cut notes]:

---

## Section 7: Why

[CUT: fast collage, headlines flickering]

[Voice]: Which sounds about right. Wars, ups, downs, stuff we've quite honestly just normalized.

[Visual req]:

[Cut notes]:

---

## Section 8: Poster and tote

[CUT: the poster on a wall, then the tote]

[Voice]: It's going to be a poster. And a tote. So you can hang the year. Or carry it around.

[Visual req]:

[Cut notes]:

---

## The threads

The video pulls from several projects and sites.

- **The device.** current_state, a Raspberry Pi that runs every night at 03:00. Project page: [dattasaurabh.com/Current-State](https://www.dattasaurabh.com/Current-State). Code: [github.com/dattasaurabh82/current_state](https://github.com/dattasaurabh82/current_state).
- **The player.** Every night's track, by day: [current-state-browser.onrender.com](https://current-state-browser.onrender.com).
- **The year page.** One dot per day, with the year audio at one second per day: [current-state-viz.onrender.com](https://current-state-viz.onrender.com). Made by this repo, see [README.md](README.md).
- **The tote.** Drawn by every build into `2026/tote/`, see [docs/TOOL.md](docs/TOOL.md#the-tote-print). Printed at Printful.
- **The poster.** Planned. The year page has an A3 print layout, see [docs/SPEC.md](docs/SPEC.md#export).
- **Figma.** File `[DRAFT Space] [Datta]`, page `current_state_year_recap_2026`: the page frames and the section "Tote print, Printful all-over tote".

---

## Left out of the voice

These are in my first spoken draft. They are out of the voice to keep it short. They can go in the caption.

- The speaker under the device comes from the Teenage Engineering and IKEA collaboration.
- The contraption that switches the speaker on and off.
- The models: Llama for the mood, MusicGen for the music, both from Meta.
- The references for the year page: Edward Tufte, and the Feltron reports.
- Optional line for section 4: "Or hear the whole year in five minutes."

---

## Open

- [ ] "Basically a tie" in section 6 is the count up to `2026-12-29`: gentle tension 132, cautious hope 131. Check it after the final build on `2026-12-31`.
- [ ] Fill in `[Visual req]` for every section.
- [ ] Fill in `[Cut notes]` for every section.
- [ ] Footage we do not have yet: the player on a phone, the poster, the tote.
- [ ] Caption and the links for the bio or the comments.
