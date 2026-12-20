// The selection (open day and filters) and its place in the address.
import { NO_MOOD } from "./logic.js";

const FILTERS = ["mood", "region", "theme"];
export const NO_DAY = "none";

// Read the address. Unknown values are ignored. The day falls back to the last day.
export function parseAddress(search, data) {
  const q = new URLSearchParams(search);
  const known = {
    day: new Set(data.days.map((d) => d.date)),
    mood: new Set([NO_MOOD, ...data.moods.map((m) => m.id)]),
    region: new Set(data.regions.map((r) => r.id)),
    theme: new Set(data.themes.map((t) => t.id)),
  };
  const pick = (key) => (known[key].has(q.get(key)) ? q.get(key) : null);
  return {
    // No day in the address opens the last day. "none" means that no day is open.
    day: q.get("day") === NO_DAY ? null : pick("day") || data.meta.last_day,
    mood: pick("mood"),
    region: pick("region"),
    theme: pick("theme"),
  };
}

// The last day is the default, so it is not written. A closed day is written as "none".
export function buildSearch(sel, lastDay) {
  const q = new URLSearchParams();
  if (sel.day === null) q.set("day", NO_DAY);
  else if (sel.day !== lastDay) q.set("day", sel.day);
  for (const key of FILTERS) if (sel[key]) q.set(key, sel[key]);
  const text = q.toString();
  return text ? `?${text}` : "";
}

export function createState(initial, lastDay) {
  let current = { ...initial };
  const listeners = [];
  const write = () => {
    const url = location.pathname + buildSearch(current, lastDay) + location.hash;
    history.replaceState(null, "", url);
  };
  const emit = () => {
    write();
    for (const fn of listeners) fn(current);
  };
  return {
    get: () => current,
    // Write the address once on load, so that ignored values leave it.
    sync: write,
    subscribe: (fn) => listeners.push(fn),
    openDay(day) {
      current = { ...current, day };
      emit();
    },
    closeDay() {
      current = { ...current, day: null };
      emit();
    },
    // One selection per filter. The same value again clears it.
    toggle(key, value) {
      current = { ...current, [key]: current[key] === value ? null : value };
      emit();
    },
  };
}
