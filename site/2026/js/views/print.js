// The part of the page that only the print layout shows: mood legend, the rare days, credit and address.
import { copy } from "../copy.js";
import { h } from "../dom.js";
import { dateDots, number } from "../format.js";
import { orderMoods } from "../logic.js";

export function mountPrint(root, data) {
  const moods = new Map(data.moods.map((m) => [m.id, m]));
  const legend = [
    ...orderMoods(data.moods).map((m) => ({ label: m.label, count: m.days, role: m.role })),
    { label: copy.noData, count: data.totals.days_no_data, role: null },
  ];
  const rare = data.days
    .filter((d) => d.mood !== null && moods.get(d.mood) && moods.get(d.mood).role === "rare")
    .sort((a, b) => (a.date < b.date ? -1 : 1));
  const { footer_credit: credit, links } = data.texts;

  root.append(
    h("div", { class: "print-legend" },
      h("span", { class: "print-legend-title", text: copy.sections.mood }),
      legend.map((m) =>
        h("span", { class: "print-legend-item" },
          h("span", { class: `dot${m.role ? ` role-${m.role}` : " is-empty"}` }),
          h("span", { text: m.label }),
          h("span", { class: "muted", text: number(m.count) })))),
    rare.length
      ? h("div", { class: "print-rare-block" },
        h("div", { class: "print-rare-title", text: copy.rareDays }),
        h("div", { class: "print-rare" },
          rare.map((d) =>
            h("div", { class: "print-rare-day" },
              h("div", { class: "print-rare-date", text: dateDots(d.date) }),
              h("div", { class: "print-rare-mood", text: moods.get(d.mood).label }),
              h("p", { class: "print-rare-sentence", text: d.sentence || "" })))))
      : [],
    h("div", { class: "print-bottom" },
      h("span", { class: "print-credit", text: credit }),
      h("span", { class: "print-address", text: links.player.url.replace(/^https?:\/\//, "").replace(/\/$/, "") })));
}
