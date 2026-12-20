// Dates and numbers. All text words come from copy.js.
import { copy } from "./copy.js";

const pad = (n) => String(n).padStart(2, "0");

export function number(n) {
  return new Intl.NumberFormat("en-US").format(n);
}

function parts(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return { y, m, d };
}

export function monthShort(monthOrDay) {
  const { y, m } = parts(monthOrDay.length === 7 ? `${monthOrDay}-01` : monthOrDay);
  return new Intl.DateTimeFormat("en-US", { month: "short", timeZone: "UTC" }).format(Date.UTC(y, m - 1, 1));
}

// 2026-06-16 becomes "16 Jun 2026"
export function dateShort(iso) {
  const { y, d } = parts(iso);
  return `${d} ${monthShort(iso)} ${y}`;
}

// 2026-06-16 becomes "16.06.2026"
export function dateDots(iso) {
  const { y, m, d } = parts(iso);
  return `${pad(d)}.${pad(m)}.${y}`;
}

export function daysInMonth(month) {
  const { y, m } = parts(`${month}-01`);
  return new Date(Date.UTC(y, m, 0)).getUTCDate();
}

export function isoDay(month, day) {
  return `${month}-${pad(day)}`;
}

// 318 becomes "5 min 18 s"
export function duration(seconds) {
  const s = Math.round(seconds);
  const { minutes, seconds: sec } = copy.units;
  return s >= 60 ? `${Math.floor(s / 60)} ${minutes} ${s % 60} ${sec}` : `${s} ${sec}`;
}
