import test from "node:test";
import assert from "node:assert/strict";

import {
  audioStarts, caption, dayIndexAt, hasFilter, keyTarget, matchingDays, orderMoods, placeTooltip, regionAlpha, themeCounts, topThemes, webUrl,
} from "../../../template/js/logic.js";

const day = (date, mood, themes, regions) => ({ date, mood, themes, regions });
const data = {
  moods: [
    { id: "calm", label: "calm air", days: 2, role: "light" },
    { id: "rare_a", label: "rare a", days: 1, role: "rare" },
    { id: "tense", label: "tense air", days: 3, role: "strong" },
    { id: "rare_b", label: "rare b", days: 4, role: "rare" },
  ],
  regions: [
    { id: "eu", label: "Europe", headlines: 100 },
    { id: "me", label: "Middle East and North Africa", headlines: 400 },
    { id: "oc", label: "Oceania", headlines: 4 },
  ],
  days: [
    day("2026-01-01", "calm", ["peace", "sports"], ["eu"]),
    day("2026-01-02", "tense", ["conflict", "politics"], ["me"]),
    day("2026-01-03", "tense", ["conflict"], ["me", "eu"]),
    day("2026-01-04", null, [], []),
    day("2026-01-05", "rare_a", ["politics"], ["eu"]),
    day("2026-01-06", null, [], []),
  ],
};
const none = { mood: null, region: null, theme: null };
const dates = (sel) => matchingDays(data.days, sel).map((d) => d.date.slice(-2));
const words = { all: "All days", noData: "no data", days: "days", day: "day" };

test("no filter keeps every day", () => {
  assert.equal(hasFilter(none), false);
  assert.equal(matchingDays(data.days, none).length, 6);
  assert.equal(caption(none, data, words), "All days");
});

test("each single filter", () => {
  assert.deepEqual(dates({ ...none, mood: "tense" }), ["02", "03"]);
  assert.deepEqual(dates({ ...none, region: "eu" }), ["01", "03", "05"]);
  assert.deepEqual(dates({ ...none, theme: "politics" }), ["02", "05"]);
});

test("no data as a mood", () => {
  assert.deepEqual(dates({ ...none, mood: "none" }), ["04", "06"]);
  assert.equal(caption({ ...none, mood: "none" }, data, words), "no data: 2 days");
});

test("all three filters are joined with and", () => {
  const sel = { mood: "tense", region: "me", theme: "conflict" };
  assert.deepEqual(dates(sel), ["02", "03"]);
  assert.deepEqual(dates({ mood: "tense", region: "eu", theme: "conflict" }), ["03"]);
  assert.deepEqual(dates({ mood: "calm", region: "me", theme: "conflict" }), []);
});

test("theme counts follow mood and region, not the theme filter", () => {
  const all = themeCounts(data.days, none);
  assert.equal(all.get("conflict"), 2);
  assert.equal(all.get("politics"), 2);
  const inEurope = themeCounts(data.days, { ...none, region: "eu" });
  assert.equal(inEurope.get("conflict"), 1);
  assert.equal(inEurope.get("sports"), 1);
  const withTheme = themeCounts(data.days, { mood: null, region: "eu", theme: "sports" });
  assert.equal(withTheme.get("conflict"), 1);
  const underMood = themeCounts(data.days, { ...none, mood: "tense" });
  assert.equal(underMood.get("sports"), undefined);
});

test("caption lists mood, region, theme and the day count", () => {
  assert.equal(caption({ ...none, region: "me", theme: "conflict" }, data, words),
    "Middle East and North Africa, conflict: 2 days");
  assert.equal(caption({ mood: "tense", region: "me", theme: "conflict" }, data, words),
    "tense air, Middle East and North Africa, conflict: 2 days");
  assert.equal(caption({ ...none, theme: "sports" }, data, words), "sports: 1 day");
});

test("mood order: strong, light, then rare by days", () => {
  assert.deepEqual(orderMoods(data.moods).map((m) => m.id), ["tense", "calm", "rare_b", "rare_a"]);
});

test("top themes and region opacity", () => {
  const themes = [{ id: "b", days: 2 }, { id: "a", days: 2 }, { id: "c", days: 9 }];
  assert.deepEqual(topThemes(themes, 2).map((t) => t.id), ["c", "a"]);
  assert.equal(regionAlpha(data.regions[1], data.regions), 1);
  assert.equal(regionAlpha(data.regions[0], data.regions), 0.25);
  assert.equal(regionAlpha(data.regions[2], data.regions), 0.06);
});

test("tooltip stays inside the viewport", () => {
  const size = { width: 280, height: 80 };
  const view = { width: 1000, height: 700 };
  const mid = placeTooltip({ left: 100, right: 124, top: 100, bottom: 124 }, size, view);
  assert.ok(mid.x > 124 && mid.y >= 100);
  const right = placeTooltip({ left: 960, right: 984, top: 100, bottom: 124 }, size, view);
  assert.ok(right.x + size.width <= 992 && right.x < 960);
  const low = placeTooltip({ left: 100, right: 124, top: 660, bottom: 684 }, size, view);
  assert.ok(low.y + size.height <= 692);
  const tiny = placeTooltip({ left: 10, right: 34, top: 10, bottom: 34 }, size, { width: 200, height: 100 });
  assert.ok(tiny.x >= 8 && tiny.y >= 8);
});

test("audioStarts reads audio_start, falls back to the place in the window and never goes back", () => {
  const days = [{ audio_start: 0 }, { audio_start: 2 }, {}, { audio_start: 1 }, { audio_start: 5 }];
  assert.deepEqual(audioStarts(days, 2), [0, 2, 4, 4, 5]);
});

test("dayIndexAt finds the day that plays at a second", () => {
  const starts = [0, 1, 2, 3];
  assert.equal(dayIndexAt(0, starts), 0);
  assert.equal(dayIndexAt(0.99, starts), 1);
  assert.equal(dayIndexAt(1, starts), 1);
  assert.equal(dayIndexAt(2.5, starts), 2);
  assert.equal(dayIndexAt(99, starts), 3);
  assert.equal(dayIndexAt(-5, starts), 0);
  assert.equal(dayIndexAt(0.97, starts), 1, "a seek that lands a frame early still counts");
});

const window_ = [
  "2026-02-27", "2026-02-28", "2026-03-01", "2026-03-02", "2026-03-31",
  "2026-04-01", "2026-04-30", "2026-05-15",
];

test("keyTarget: left and right are the previous and next day across a month end", () => {
  assert.equal(keyTarget(window_, "2026-02-28", "ArrowRight"), "2026-03-01");
  assert.equal(keyTarget(window_, "2026-03-01", "ArrowLeft"), "2026-02-28");
  assert.equal(keyTarget(window_, "2026-02-27", "ArrowLeft"), null);
  assert.equal(keyTarget(window_, "2026-05-15", "ArrowRight"), null);
});

test("keyTarget: up and down keep the day number or take the nearest one", () => {
  assert.equal(keyTarget(window_, "2026-03-02", "ArrowUp"), "2026-02-27", "the window has no 2 Feb, nearest is 27");
  assert.equal(keyTarget(window_, "2026-03-31", "ArrowDown"), "2026-04-30");
  assert.equal(keyTarget(window_, "2026-04-01", "ArrowDown"), "2026-05-15");
  assert.equal(keyTarget(window_, "2026-02-28", "ArrowUp"), null);
  assert.equal(keyTarget(window_, "2026-05-15", "ArrowDown"), null);
});

test("keyTarget: Home and End go to the first and last day of the month", () => {
  assert.equal(keyTarget(window_, "2026-03-02", "Home"), "2026-03-01");
  assert.equal(keyTarget(window_, "2026-03-02", "End"), "2026-03-31");
  assert.equal(keyTarget(window_, "2026-03-01", "Home"), null);
  assert.equal(keyTarget(window_, "2026-02-28", "Home"), "2026-02-27");
});

test("keyTarget: in the turned calendar up and down are days, left and right are months", () => {
  assert.equal(keyTarget(window_, "2026-03-01", "ArrowUp", true), "2026-02-28");
  assert.equal(keyTarget(window_, "2026-03-01", "ArrowDown", true), "2026-03-02");
  assert.equal(keyTarget(window_, "2026-03-31", "ArrowRight", true), "2026-04-30");
  assert.equal(keyTarget(window_, "2026-04-01", "ArrowLeft", true), "2026-03-01");
  assert.equal(keyTarget(window_, "2026-02-28", "ArrowLeft", true), null);
});

test("keyTarget ignores other keys and unknown dates", () => {
  assert.equal(keyTarget(window_, "2026-03-01", "a"), null);
  assert.equal(keyTarget(window_, "2030-01-01", "ArrowRight"), null);
});

test("only web addresses become links", () => {
  assert.equal(webUrl("https://example.org/a?b=1"), "https://example.org/a?b=1");
  assert.equal(webUrl(" http://example.org "), "http://example.org/");
  for (const bad of ["javascript:alert(1)", "JaVaScRiPt:alert(1)", "  javascript:1", "data:text/html,x", "/relative", "", null, undefined, 5]) {
    assert.equal(webUrl(bad), null);
  }
});
