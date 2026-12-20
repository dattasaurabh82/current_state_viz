// Pure functions, no DOM. A selection is { mood, region, theme }, each an id or null.
// The mood id "none" stands for the days with no data.
export const NO_MOOD = "none";

export function matches(day, sel) {
  if (sel.mood !== null && sel.mood !== undefined) {
    if (sel.mood === NO_MOOD ? day.mood !== null : day.mood !== sel.mood) return false;
  }
  if (sel.region && !day.regions.includes(sel.region)) return false;
  if (sel.theme && !day.themes.includes(sel.theme)) return false;
  return true;
}

export function matchingDays(days, sel) {
  return days.filter((d) => matches(d, sel));
}

export function hasFilter(sel) {
  return Boolean(sel.mood || sel.region || sel.theme);
}

// Theme counts ignore the theme filter itself, so the other themes stay comparable.
export function themeCounts(days, sel) {
  const counts = new Map();
  for (const day of matchingDays(days, { mood: sel.mood, region: sel.region, theme: null })) {
    for (const t of day.themes) counts.set(t, (counts.get(t) || 0) + 1);
  }
  return counts;
}

// The strong mood, the light mood, then the rare moods by days, most first.
export function orderMoods(moods) {
  const byRole = (role) => moods.filter((m) => m.role === role);
  const rare = byRole("rare").sort((a, b) => b.days - a.days);
  return [...byRole("strong"), ...byRole("light"), ...rare];
}

export function topThemes(themes, limit) {
  return [...themes].sort((a, b) => b.days - a.days || (a.id < b.id ? -1 : 1)).slice(0, limit);
}

export function regionAlpha(region, regions, floor = 0.06) {
  const highest = Math.max(1, ...regions.map((r) => r.headlines));
  return Math.max(floor, region.headlines / highest);
}

export function themeName(id) {
  return id.replace(/_/g, " ");
}

// "All days", or the selected labels and the number of matching days.
export function caption(sel, data, words) {
  if (!hasFilter(sel)) return words.all;
  const parts = [];
  if (sel.mood) {
    parts.push(sel.mood === NO_MOOD ? words.noData : (data.moods.find((m) => m.id === sel.mood) || {}).label);
  }
  if (sel.region) parts.push((data.regions.find((r) => r.id === sel.region) || {}).label);
  if (sel.theme) parts.push(themeName(sel.theme));
  const n = matchingDays(data.days, sel).length;
  return `${parts.join(", ")}: ${n} ${n === 1 ? words.day : words.days}`;
}

// Where the tooltip goes: right of the day, below its top, kept inside the viewport.
export function placeTooltip(anchor, size, view, gap = 10, edge = 8) {
  let x = anchor.right + gap;
  if (x + size.width > view.width - edge) x = anchor.left - gap - size.width;
  x = Math.min(Math.max(edge, x), Math.max(edge, view.width - size.width - edge));
  let y = anchor.bottom + 2;
  if (y + size.height > view.height - edge) y = anchor.top - 2 - size.height;
  y = Math.min(Math.max(edge, y), Math.max(edge, view.height - size.height - edge));
  return { x, y };
}

// Start second of each day in the audio, never going backwards.
// A day without audio_start falls back to its place in the window times the seconds per day.
export function audioStarts(days, secondsPerDay) {
  let last = 0;
  return days.map((d, i) => {
    const value = typeof d.audio_start === "number" ? d.audio_start : i * secondsPerDay;
    last = Math.max(last, value);
    return last;
  });
}

// The index of the day that plays at this second. The small slack covers seeks that land a frame early.
export function dayIndexAt(time, starts, slack = 0.05) {
  let low = 0;
  let high = starts.length - 1;
  let found = 0;
  while (low <= high) {
    const mid = (low + high) >> 1;
    if (starts[mid] <= time + slack) {
      found = mid;
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }
  return found;
}

// Where an arrow key moves the focus. dates are the window in time order, from is one of them.
// On the desktop calendar months are rows: left and right are the previous and next day, up and down the
// previous and next month. With vertical set (the turned calendar) the two pairs swap.
// Up and down land on the same day number, or the nearest one that exists. Home and End go to the first
// and last day of the month. Returns null when the focus stays.
const DAY_KEYS = { ArrowLeft: -1, ArrowRight: 1 };
const MONTH_KEYS = { ArrowUp: -1, ArrowDown: 1 };

export function keyTarget(dates, from, key, vertical = false) {
  const at = dates.indexOf(from);
  if (at < 0) return null;
  const month = from.slice(0, 7);
  const number = Number(from.slice(8));
  const inMonth = (m) => dates.filter((d) => d.startsWith(m));
  if (key === "Home" || key === "End") {
    const row = inMonth(month);
    const to = key === "Home" ? row[0] : row[row.length - 1];
    return to === from ? null : to;
  }
  const dayStep = vertical ? { ArrowUp: -1, ArrowDown: 1 } : DAY_KEYS;
  const monthStep = vertical ? DAY_KEYS : MONTH_KEYS;
  if (key in dayStep) return dates[at + dayStep[key]] || null;
  if (key in monthStep) {
    const months = [...new Set(dates.map((d) => d.slice(0, 7)))];
    const target = months[months.indexOf(month) + monthStep[key]];
    if (!target) return null;
    let best = null;
    for (const d of inMonth(target)) {
      const gap = Math.abs(Number(d.slice(8)) - number);
      if (best === null || gap < best.gap) best = { d, gap };
    }
    return best.d;
  }
  return null;
}

// A link target from the data is used only when it is a web address. Anything else (javascript:, data:) is no link.
export function webUrl(value) {
  if (typeof value !== "string") return null;
  try {
    const url = new URL(value.trim());
    return url.protocol === "http:" || url.protocol === "https:" ? url.href : null;
  } catch {
    return null;
  }
}
