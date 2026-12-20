import { copy } from "../copy.js";
import { h } from "../dom.js";
import { dateDots, number } from "../format.js";
import { webUrl } from "../logic.js";

// A part with a web address becomes a link, any other part is text.
function introPart(part) {
  const url = webUrl(part.url);
  if (!url) return part.text;
  return h("a", { href: url, target: "_blank", rel: "noopener", text: part.text });
}

export function mountHeader(root, data, { onExport }) {
  const { texts, meta, totals } = data;
  const window_ = `${texts.place}, ${dateDots(meta.first_day)} ${copy.to} ${dateDots(meta.last_day)}`;
  const figures = [
    [totals.days, copy.numberLabels.days],
    [totals.days_no_data, copy.numberLabels.daysNoData],
    [totals.headlines, copy.numberLabels.headlines],
    [totals.minutes_of_music, copy.numberLabels.music],
  ];
  root.append(
    h("div", { class: "masthead-text" },
      h("h1", { text: texts.title }),
      h("p", { class: "intro" }, texts.intro_parts.map(introPart)),
      h("p", { class: "window", text: window_ })),
    h("div", { class: "masthead-side" },
      h("ul", { class: "numbers" },
        figures.map(([value, label]) =>
          h("li", {},
            h("div", { class: "number", text: number(value) }),
            h("div", { class: "number-label", text: label })))),
      h("div", { class: "header-actions" },
        h("button", { type: "button", class: "action", id: "export-button", text: copy.actions.export, onclick: onExport }))));
}
