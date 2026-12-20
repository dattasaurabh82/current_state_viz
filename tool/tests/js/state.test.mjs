import test from "node:test";
import assert from "node:assert/strict";

import { buildSearch, parseAddress } from "../../../template/js/state.js";

const data = {
  meta: { last_day: "2026-03-03" },
  days: [{ date: "2026-03-01" }, { date: "2026-03-02" }, { date: "2026-03-03" }],
  moods: [{ id: "calm" }],
  regions: [{ id: "europe" }],
  themes: [{ id: "peace" }],
};

test("the address opens a day, the last day, or none", () => {
  assert.equal(parseAddress("", data).day, "2026-03-03");
  assert.equal(parseAddress("?day=2026-03-01", data).day, "2026-03-01");
  assert.equal(parseAddress("?day=2020-01-01", data).day, "2026-03-03");
  assert.equal(parseAddress("?day=none", data).day, null);
  assert.equal(parseAddress("?theme=peace&region=mars", data).theme, "peace");
  assert.equal(parseAddress("?theme=peace&region=mars", data).region, null);
});

test("the address is written short", () => {
  const sel = { day: "2026-03-03", mood: null, region: null, theme: null };
  assert.equal(buildSearch(sel, "2026-03-03"), "");
  assert.equal(buildSearch({ ...sel, day: "2026-03-01" }, "2026-03-03"), "?day=2026-03-01");
  assert.equal(buildSearch({ ...sel, day: null, theme: "peace" }, "2026-03-03"), "?day=none&theme=peace");
});
