// The play row: one audio element for the whole year, a button, a track that seeks, and a label.
import { copy } from "../copy.js";
import { h } from "../dom.js";
import { dateShort, duration } from "../format.js";
import { audioStarts, dayIndexAt } from "../logic.js";

const idle = { toggle() {}, seekDate() {}, isActive: () => false };

export function mountPlay(root, data, { state, onPlayhead }) {
  const { meta, days } = data;
  if (!meta.has_audio) {
    root.hidden = true;
    return idle;
  }
  const starts = audioStarts(days, meta.seconds_per_day);
  const total = days.length * meta.seconds_per_day;
  const indexOf = new Map(days.map((d, i) => [d.date, i]));

  const audio = h("audio", { preload: "none", src: "year.mp3" });
  const button = h("button", { type: "button", class: "action", id: "play-button" });
  const fill = h("div", { id: "play-fill" });
  const track = h("div", {
    id: "play-track", role: "slider", tabindex: "0", "aria-label": copy.play.track,
    "aria-valuemin": "0", "aria-valuemax": String(days.length - 1),
  }, fill);
  const time = h("span", { id: "play-time" });
  root.append(button, track, time, audio);

  let head;
  let frame = 0;

  const active = () => !audio.paused || audio.currentTime > 0;

  // Bring the row, the open day and the fade in line with the audio position.
  function sync() {
    const t = audio.currentTime || 0;
    const on = active();
    const index = dayIndexAt(t, starts);
    const date = days[index].date;
    fill.style.width = on ? `${Math.min(100, (t / total) * 100)}%` : "0%";
    button.textContent = audio.paused ? `${copy.actions.play} ${meta.year}` : copy.actions.pause;
    time.textContent = on ? dateShort(date) : duration(total);
    track.setAttribute("aria-valuenow", String(on ? index : 0));
    track.setAttribute("aria-valuetext", dateShort(days[on ? index : 0].date));
    const next = on ? date : null;
    if (next === head) return;
    head = next;
    onPlayhead(next);
    if (next && state.get().day !== next) state.openDay(next);
  }

  function loop() {
    sync();
    frame = audio.paused ? 0 : requestAnimationFrame(loop);
  }

  function seek(seconds) {
    audio.currentTime = Math.min(Math.max(0, seconds), total - 0.01);
    sync();
  }

  function fail() {
    audio.pause();
    button.disabled = true;
  }

  function toggle() {
    if (button.disabled) return;
    if (!audio.paused) {
      audio.pause();
      return;
    }
    const started = audio.play();
    if (started) started.catch((error) => { if (error.name === "NotSupportedError") fail(); });
  }

  button.addEventListener("click", toggle);
  audio.addEventListener("error", fail);
  audio.addEventListener("play", () => { cancelAnimationFrame(frame); frame = requestAnimationFrame(loop); sync(); });
  audio.addEventListener("pause", () => { cancelAnimationFrame(frame); frame = 0; sync(); });
  audio.addEventListener("seeked", sync);
  audio.addEventListener("timeupdate", sync);
  audio.addEventListener("ended", () => {
    audio.currentTime = 0;
    sync();
  });

  // Click or drag on the track seeks, playing or paused.
  let dragging = false;
  const seekAt = (event) => {
    const box = track.getBoundingClientRect();
    seek(Math.min(Math.max(0, (event.clientX - box.left) / box.width), 1) * total);
  };
  track.addEventListener("pointerdown", (e) => {
    if (button.disabled) return;
    dragging = true;
    try { track.setPointerCapture(e.pointerId); } catch { /* a touch that already ended */ }
    seekAt(e);
  });
  track.addEventListener("pointermove", (e) => { if (dragging) seekAt(e); });
  const stop = () => { dragging = false; };
  track.addEventListener("pointerup", stop);
  track.addEventListener("pointercancel", stop);
  track.addEventListener("keydown", (e) => {
    const step = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
    if (!step || button.disabled) return;
    e.preventDefault();
    const index = dayIndexAt(audio.currentTime || 0, starts);
    seek(starts[Math.min(Math.max(0, index + step), days.length - 1)]);
  });

  sync();
  return {
    toggle,
    isActive: active,
    // Only a year that was started or has a position follows the open day.
    seekDate(date) {
      if (button.disabled || !active() || !indexOf.has(date)) return;
      seek(starts[indexOf.get(date)]);
    },
  };
}
