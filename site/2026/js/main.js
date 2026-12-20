import { copy } from "./copy.js";
import { mountAbout } from "./views/about.js";
import { mountDay } from "./views/day.js";
import { mountFilters } from "./views/filters.js";
import { mountFooter } from "./views/footer.js";
import { mountHeader } from "./views/header.js";
import { mountMobileNav } from "./views/mobilenav.js";
import { mountPlay } from "./views/play.js";
import { mountPrint } from "./views/print.js";
import { mountStrip } from "./views/strip.js";
import { mountYear } from "./views/year.js";
import { createState, parseAddress } from "./state.js";

const $ = (id) => document.getElementById(id);

async function load() {
  const response = await fetch("data.json");
  if (!response.ok) throw new Error(`data.json answered ${response.status}`);
  const data = await response.json();
  if (!data || !Array.isArray(data.days) || !data.texts) throw new Error("data.json has an unexpected shape");
  return data;
}

function showLoadError(error) {
  console.error(error);
  document.querySelector(".page").hidden = true;
  const line = $("load-error");
  line.textContent = copy.loadError;
  line.hidden = false;
}

async function main() {
  let data;
  try {
    data = await load();
  } catch (error) {
    showLoadError(error);
    return;
  }
  document.title = data.texts.title;
  const state = createState(parseAddress(location.search, data), data.meta.last_day);

  const about = mountAbout($("about"), data);
  const onExport = () => window.print();
  mountHeader($("header"), data, { onAbout: about.open, onExport });
  mountFooter($("footer"), data);
  mountPrint($("print"), data);

  // The year view and the play row know each other only through these two actions and the playhead.
  let player = null;
  const actions = {
    // A click on the open day closes it. While the year plays or waits paused, the click seeks instead.
    open(date) {
      if (state.get().day === date && !player.isActive()) {
        state.closeDay();
        return;
      }
      player.seekDate(date);
      state.openDay(date);
    },
    toggle: () => player.toggle(),
  };
  const year = mountYear($("year"), data, state, actions);
  player = mountPlay($("play"), data, { state, onPlayhead: year.setPlayhead });
  const views = [
    mountFilters($("filters"), data, state),
    year,
    mountDay($("day"), data),
    mountMobileNav($("mobile-nav"), { panel: $("filters"), onAbout: about.open, onExport }),
    mountStrip($("strip"), data, { target: $("day") }),
  ];
  const update = (sel) => views.forEach((v) => v.update(sel));
  state.subscribe(update);
  update(state.get());
  state.sync();
}

main();
