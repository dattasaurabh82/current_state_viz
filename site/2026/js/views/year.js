import { h } from "../dom.js";
import { copy } from "../copy.js";
import { dateShort, daysInMonth, isoDay, monthShort } from "../format.js";
import { caption, keyTarget, matches, placeTooltip } from "../logic.js";

const MAX_DAYS = 31;
const ARROWS = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End"];

// One grid serves both layouts. Every cell carries its month (--m) and day number (--d),
// and the CSS decides which one is the row and which one is the column.
export function mountYear(root, data, state, actions = {}) {
  const byDate = new Map(data.days.map((d) => [d.date, d]));
  const moods = new Map(data.moods.map((m) => [m.id, m]));
  const dates = data.days.map((d) => d.date);
  const tooltip = document.getElementById("tooltip");
  const narrow = window.matchMedia("(max-width: 899px)");
  const buttons = new Map();
  let playhead = null;
  let tabStop = data.meta.last_day;

  const heading = h("h2", { class: "caption", id: "caption" });

  function dayButton(day, m, d) {
    const mood = day.mood === null ? null : moods.get(day.mood);
    const label = `${dateShort(day.date)}, ${mood ? mood.label : copy.noData}`;
    const button = h("button", {
      type: "button", class: `day ${mood ? `role-${mood.role}` : "is-empty"}`, tabindex: "-1",
      style: `--m:${m};--d:${d}`, "data-date": day.date, "aria-label": label,
    });
    buttons.set(day.date, button);
    return button;
  }

  const cells = [];
  for (let d = 1; d <= MAX_DAYS; d++) {
    cells.push(h("span", { class: "col-num", "aria-hidden": "true", style: `--d:${d}`, text: String(d) }));
  }
  data.months.forEach((month, index) => {
    const m = index + 1;
    cells.push(h("span", { class: "month-label", style: `--m:${m}`, text: monthShort(month.month) }));
    for (let d = 1; d <= daysInMonth(month.month); d++) {
      const day = byDate.get(isoDay(month.month, d));
      if (day) cells.push(dayButton(day, m, d));
    }
    cells.push(h("span", { class: "month-words", style: `--m:${m}`, text: month.words.join(", ") }));
  });

  const calendar = h("div", {
    class: "calendar", role: "group", "aria-labelledby": "caption", style: `--months:${data.months.length}`,
  }, cells);
  root.append(heading, calendar);

  function showTip(button) {
    const day = byDate.get(button.dataset.date);
    tooltip.replaceChildren(
      h("div", { class: "tooltip-date", text: dateShort(day.date) }),
      h("div", { class: day.sentence ? "tooltip-text" : "tooltip-text muted", text: day.sentence || copy.noData }));
    tooltip.hidden = false;
    const size = { width: tooltip.offsetWidth, height: tooltip.offsetHeight };
    const view = { width: document.documentElement.clientWidth, height: window.innerHeight };
    const { x, y } = placeTooltip(button.getBoundingClientRect(), size, view);
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y}px`;
  }
  const hideTip = () => { tooltip.hidden = true; };

  const dayOf = (event) => event.target.closest && event.target.closest(".day");
  calendar.addEventListener("mouseover", (e) => { const b = dayOf(e); if (b) showTip(b); });
  calendar.addEventListener("mouseout", (e) => { if (dayOf(e)) hideTip(); });
  calendar.addEventListener("focusin", (e) => { const b = dayOf(e); if (b) showTip(b); });
  calendar.addEventListener("focusout", hideTip);
  calendar.addEventListener("click", (e) => {
    const b = dayOf(e);
    if (b && actions.open) actions.open(b.dataset.date);
    else if (b) state.openDay(b.dataset.date);
  });
  calendar.addEventListener("keydown", (e) => {
    const b = dayOf(e);
    if (!b || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === " ") {
      e.preventDefault();
      if (!e.repeat && actions.toggle) actions.toggle();
    } else if (ARROWS.includes(e.key)) {
      e.preventDefault();
      const to = keyTarget(dates, b.dataset.date, e.key, narrow.matches);
      if (to) buttons.get(to).focus();
    }
  });
  // Some browsers press a button on the key release of Space, so stop that too.
  calendar.addEventListener("keyup", (e) => { if (e.key === " " && dayOf(e)) e.preventDefault(); });
  window.addEventListener("scroll", hideTip, { passive: true });
  window.addEventListener("keydown", (e) => { if (e.key === "Escape") hideTip(); });

  function paintPlayhead() {
    for (const [date, button] of buttons) button.classList.toggle("is-future", playhead !== null && date > playhead);
  }

  return {
    update(sel) {
      heading.textContent = caption(sel, data, {
        all: copy.caption.all, noData: copy.noData, days: copy.caption.days, day: copy.caption.day,
      });
      // With no day open the year keeps its one tab stop on the day that was open last.
      if (sel.day) tabStop = sel.day;
      for (const [date, button] of buttons) {
        button.classList.toggle("is-faded", !matches(byDate.get(date), sel));
        button.classList.toggle("is-open", date === sel.day);
        button.tabIndex = date === tabStop ? 0 : -1;
        if (date === sel.day) button.setAttribute("aria-current", "date");
        else button.removeAttribute("aria-current");
      }
    },
    // The playing day while the year plays or waits paused, or null. Later days fade.
    setPlayhead(date) {
      playhead = date;
      paintPlayhead();
    },
  };
}
