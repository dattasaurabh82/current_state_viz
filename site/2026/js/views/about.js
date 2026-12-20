import { copy } from "../copy.js";
import { h } from "../dom.js";

const HASH = "#about";

function setHash(on) {
  const url = location.pathname + location.search + (on ? HASH : "");
  history.replaceState(null, "", url);
}

export function mountAbout(dialog, data) {
  const close = () => {
    dialog.close();
    setHash(false);
  };
  dialog.append(
    h("div", { class: "about-panel" },
      h("div", { class: "about-head" },
        h("h2", { id: "about-title", text: copy.actions.about }),
        h("button", { type: "button", class: "action", id: "about-close", text: copy.actions.close, onclick: close })),
      h("ol", { class: "about-steps" },
        data.texts.about_steps.map((step, i) =>
          h("li", {}, h("span", { class: "step-number", text: String(i + 1) }), h("span", { text: step }))))));
  dialog.setAttribute("aria-labelledby", "about-title");
  const panel = dialog.querySelector(".about-panel");
  panel.setAttribute("tabindex", "-1");

  const open = () => {
    if (!dialog.open) dialog.showModal();
    panel.focus();
    setHash(true);
  };
  dialog.addEventListener("close", () => setHash(false));
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) close();
  });
  window.addEventListener("hashchange", () => {
    if (location.hash === HASH) open();
    else if (dialog.open) close();
  });
  if (location.hash === HASH) open();
  return { open };
}
