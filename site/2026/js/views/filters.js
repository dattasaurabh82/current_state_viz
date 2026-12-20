import { copy } from "../copy.js";
import { h } from "../dom.js";
import { number } from "../format.js";
import { NO_MOOD, orderMoods, regionAlpha, themeCounts, themeName, topThemes } from "../logic.js";

const THEMES_SHOWN = 11;

function section(id, label, ...content) {
  return h("section", { id: `panel-${id}`, role: "group", "aria-labelledby": `${id}-label` },
    h("h2", { class: "section-label", id: `${id}-label`, text: label }),
    content);
}

export function mountFilters(root, data, state) {
  const pressed = (button, on) => button.setAttribute("aria-pressed", on ? "true" : "false");

  // Mood
  const moodRows = orderMoods(data.moods).map((m) => ({ id: m.id, label: m.label, count: m.days, role: m.role }));
  moodRows.push({ id: NO_MOOD, label: copy.noData, count: data.totals.days_no_data, role: null });
  const moodButtons = moodRows.map((m) =>
    h("button", {
      type: "button", class: `row mood-row${m.role ? ` role-${m.role}` : ""}`, "aria-pressed": "false",
      "data-id": m.id, onclick: () => state.toggle("mood", m.id),
    },
      h("span", { class: `dot${m.role ? "" : " is-empty"}` }),
      h("span", { text: m.label }),
      h("span", { class: "row-count", text: number(m.count) })));
  const moodList = h("div", { class: "row-list" }, moodButtons);

  // Regions
  const tileButtons = data.regions.map((r) => {
    const alpha = regionAlpha(r, data.regions);
    return h("button", {
      type: "button", class: "tile", "aria-pressed": "false", "data-id": r.id,
      "data-on-dark": alpha > 0.5 ? "" : null,
      style: `--a:${alpha};grid-column:${r.column + 1};grid-row:${r.row + 1}`,
      onclick: () => state.toggle("region", r.id),
    },
      h("span", { class: "tile-label", text: r.label }),
      h("span", { class: "tile-count", text: number(r.headlines) }));
  });
  const tiles = h("div", { class: "tiles" }, tileButtons);

  // Themes
  const themes = topThemes(data.themes, data.themes.length);
  const highest = Math.max(1, ...themes.map((t) => t.days));
  const themeRows = themes.map((t, i) => ({
    id: t.id,
    extra: i >= THEMES_SHOWN,
    count: h("span", { class: "row-count" }),
    bar: h("span", { class: "theme-bar" }),
  }));
  const themeButtons = themeRows.map((t) =>
    h("button", {
      type: "button", class: "row theme-row", "aria-pressed": "false", "data-id": t.id,
      onclick: () => state.toggle("theme", t.id),
    },
      h("span", { class: "theme-line" }, h("span", { text: themeName(t.id) }), t.count),
      t.bar));
  const hiddenCount = Math.max(0, themes.length - THEMES_SHOWN);
  let expanded = false;
  const more = h("button", { type: "button", class: "more", id: "themes-more", "aria-expanded": "false" });
  more.hidden = hiddenCount === 0;
  more.addEventListener("click", () => {
    expanded = !expanded;
    update(state.get());
  });

  root.append(
    section("mood", copy.sections.mood, moodList),
    section("regions", copy.sections.regions, tiles, h("p", { class: "tiles-caption", text: copy.regionsCaption })),
    section("themes", copy.sections.themes, h("div", { class: "row-list" }, themeButtons), more));

  const lists = { mood: moodList, region: tiles, theme: themeButtons[0] && themeButtons[0].parentElement };

  let lastTheme = null;

  function update(sel) {
    moodButtons.forEach((b) => pressed(b, b.dataset.id === sel.mood));
    tileButtons.forEach((b) => pressed(b, b.dataset.id === sel.region));
    themeButtons.forEach((b) => pressed(b, b.dataset.id === sel.theme));
    for (const [key, el] of Object.entries(lists)) if (el) el.classList.toggle("has-selection", Boolean(sel[key]));

    const counts = themeCounts(data.days, sel);
    if (sel.theme !== lastTheme && themeRows.some((t) => t.extra && t.id === sel.theme)) expanded = true;
    lastTheme = sel.theme;
    themeRows.forEach((t, i) => {
      const n = counts.get(t.id) || 0;
      t.count.textContent = number(n);
      t.bar.style.width = `${(n / highest) * 100}%`;
      themeButtons[i].hidden = t.extra && !expanded;
    });
    more.textContent = expanded ? copy.actions.fewer : `${number(hiddenCount)} ${copy.actions.more}`;
    more.setAttribute("aria-expanded", expanded ? "true" : "false");
  }

  return { update };
}
