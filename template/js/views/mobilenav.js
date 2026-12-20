// Below 900 px: Mood, Regions and Themes become tabs for one panel, next to About and Export.
// The panel is the filters column itself. CSS shows the one group named in data-open.
import { copy } from "../copy.js";
import { h } from "../dom.js";

const GROUPS = [
  { id: "mood", key: "mood", label: copy.sections.mood },
  { id: "regions", key: "region", label: copy.sections.regions },
  { id: "themes", key: "theme", label: copy.sections.themes },
];

export function mountMobileNav(root, { panel, onAbout, onExport }) {
  let open = GROUPS[0].id;

  const tabs = GROUPS.map((g) =>
    h("button", {
      type: "button", class: "action tab", id: `tab-${g.id}`, "aria-expanded": "false",
      "aria-controls": `panel-${g.id}`, text: g.label,
      onclick: () => {
        open = open === g.id ? "" : g.id;
        paint();
      },
    }));
  root.append(
    ...tabs,
    h("button", { type: "button", class: "action", id: "mobile-about", text: copy.actions.about, onclick: onAbout }),
    h("button", { type: "button", class: "action", id: "mobile-export", text: copy.actions.export, onclick: onExport }));

  function paint() {
    panel.dataset.open = open;
    tabs.forEach((tab, i) => tab.setAttribute("aria-expanded", GROUPS[i].id === open ? "true" : "false"));
  }
  paint();

  return {
    // A tab shows a dot while its group has a filter.
    update(sel) {
      tabs.forEach((tab, i) => tab.toggleAttribute("data-active", Boolean(sel[GROUPS[i].key])));
    },
  };
}
