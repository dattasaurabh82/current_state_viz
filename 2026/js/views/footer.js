import { h } from "../dom.js";
import { webUrl } from "../logic.js";

export function mountFooter(root, data) {
  const { footer_credit: credit, links } = data.texts;
  const link = (l) =>
    webUrl(l.url)
      ? h("a", { class: "action", href: webUrl(l.url), target: "_blank", rel: "noopener", text: l.label })
      : h("span", { text: l.label });
  root.append(
    h("p", { class: "footer-credit", text: credit }),
    h("nav", { class: "footer-links" }, link(links.player), link(links.project)));
}
