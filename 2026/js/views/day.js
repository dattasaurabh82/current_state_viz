import { copy } from "../copy.js";
import { h } from "../dom.js";
import { dateShort } from "../format.js";
import { themeName, webUrl } from "../logic.js";

function playerUrl(base, date) {
  const url = new URL(base);
  url.searchParams.set("date", date);
  return url.toString();
}

function headlineColumns(day) {
  const columns = [];
  for (const [lang, name] of Object.entries(copy.languages)) {
    const items = day.headlines.filter((x) => x.lang === lang && x.title && x.title.trim());
    if (!items.length) continue;
    columns.push(
      h("div", { class: "headline-col", lang },
        h("h3", { text: name }),
        items.map((x) =>
          h("div", { class: "headline" },
            h("div", { class: "headline-source", text: x.source }),
            h("div", { class: "headline-title" },
              webUrl(x.url)
                ? h("a", { href: webUrl(x.url), target: "_blank", rel: "noopener", text: x.title })
                : h("span", { text: x.title }))))));
  }
  return columns;
}

export function mountDay(root, data) {
  const byDate = new Map(data.days.map((d) => [d.date, d]));
  const moods = new Map(data.moods.map((m) => [m.id, m]));
  const playerBase = data.texts.links.player.url;
  let shown = null;

  function render(day) {
    const left = h("div", { class: "day-main" }, h("h2", { class: "day-date", text: dateShort(day.date) }));
    const mood = day.mood === null ? null : moods.get(day.mood);
    if (mood) {
      left.append(
        h("div", { class: "day-mood" },
          h("span", { class: `dot role-${mood.role}` }),
          h("span", { text: mood.label })));
      if (day.sentence) left.append(h("p", { class: "day-sentence", text: day.sentence }));
      if (day.themes.length) {
        left.append(h("p", { class: "day-themes", text: `${copy.sections.themes}: ${day.themes.map(themeName).join(", ")}` }));
      }
    } else {
      left.append(h("p", { class: "day-nodata", text: copy.noData }));
    }
    if (day.has_music) {
      left.append(h("a", {
        class: "action day-player", id: "open-in-player", href: playerUrl(playerBase, day.date),
        target: "_blank", rel: "noopener", text: copy.actions.openInPlayer,
      }));
    }
    const columns = headlineColumns(day);
    root.replaceChildren(left);
    if (columns.length) {
      root.append(h("div", { class: "day-headlines" },
        h("h3", { class: "headlines-label", text: copy.sections.headlines }),
        h("div", { class: "headline-cols" }, columns)));
    }
  }

  return {
    update(sel) {
      if (sel.day === shown) return;
      shown = sel.day;
      root.hidden = sel.day === null;
      if (sel.day === null) root.replaceChildren();
      else render(byDate.get(sel.day));
    },
  };
}
