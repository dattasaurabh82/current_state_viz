// Below 900 px: a strip fixed to the bottom shows the open day while the day view is out of sight.
import { copy } from "../copy.js";
import { h } from "../dom.js";
import { dateShort } from "../format.js";

export function mountStrip(root, data, { target }) {
  const byDate = new Map(data.days.map((d) => [d.date, d]));
  const moods = new Map(data.moods.map((m) => [m.id, m]));
  const date = h("span", { class: "strip-date" });
  const mood = h("span", { class: "strip-mood" });
  const text = h("p", { class: "strip-text" });
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  root.append(
    h("button", {
      type: "button", class: "strip-button", "aria-label": copy.mobile.stripLabel,
      onclick: () => target.scrollIntoView({ behavior: reduced.matches ? "auto" : "smooth", block: "start" }),
    }, h("div", { class: "strip-head" }, date, mood), text));

  if ("IntersectionObserver" in window) {
    // The bottom margin keeps the strip from covering the top of a day view that is just coming in.
    const watcher = new IntersectionObserver(
      (entries) => root.classList.toggle("is-hidden", entries[entries.length - 1].isIntersecting),
      { rootMargin: "0px 0px -80px 0px" });
    watcher.observe(target);
  }

  return {
    update(sel) {
      root.classList.toggle("is-none", sel.day === null);
      if (sel.day === null) return;
      const day = byDate.get(sel.day);
      const m = day.mood === null ? null : moods.get(day.mood);
      date.textContent = dateShort(day.date);
      mood.replaceChildren(...(m ? [h("span", { class: `dot role-${m.role}` }), h("span", { text: m.label })] : []));
      text.textContent = m && day.sentence ? day.sentence : copy.noData;
      text.classList.toggle("muted", !m || !day.sentence);
    },
  };
}
