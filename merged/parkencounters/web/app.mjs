import {
  $,
  el,
  put,
  fmt,
  action,
  modes,
  param,
  save,
  open,
  select,
} from "./ui.mjs";
import {
  rank,
  verdict,
  namedAnimal,
  pairPool,
  draw,
  profile,
  samePair,
  decisive,
  metricIndex,
} from "./model.mjs";

function portrait(parent, name) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 120 100");
  svg.setAttribute("aria-hidden", "true");
  const symbol = document.createElementNS(ns, "use");
  symbol.setAttribute("href", "./animals.svg#" + profile(name));
  svg.append(symbol);
  parent.append(svg);
  return symbol;
}

open((rows, data) => {
  const years = [...new Set(rows.map((r) => r[1]))].sort((x, y) => x - y);
  const names = [...new Set(rows.map((r) => r[0]))];
  const byYear = new Map(
    years.map((y) => [
      y,
      new Map(rows.filter((row) => row[1] === y).map((row) => [row[0], row])),
    ]),
  );
  let year = param("year", years, years.at(-1)),
    mode = param("mode", ["hours", "reports"], "reports"),
    a = param("a", names, "Elk"),
    b = param("b", names, "Grizzly Bear"),
    limit = 10;
  if (a === b) b = names.find((n) => n !== a);
  const row = (name, y = year) => byYear.get(y).get(name);
  const val = (name, y = year) => row(name, y)[metricIndex(mode)];
  const result = (y = year) => verdict(row(a, y), row(b, y));
  const selected = () => ({ a, b, year, mode });
  const unit = () => (mode === "hours" ? "staff hours" : "reports");
  const otherUnit = () => (mode === "hours" ? "reports" : "staff hours");
  const label = (key) =>
    key === "a" ? a : key === "b" ? b : key === "tie" ? "Tie" : "—";
  const pretty = (n, units) =>
    fmt(n) + " " + (n === 1 ? units.slice(0, -1) : units);
  const colors = ["#83e2c6", "#ffbe68"];
  const flips = pairPool(byYear, mode, data.game.topRanks, true);
  let round = null;

  const portraits = [];
  const scores = [];
  for (const [i, key] of ["a", "b"].entries()) {
    const box = el("label", null, $("animals"));
    portraits.push(portrait(box, i ? b : a));
    const picker = el("select", null, box);
    picker.id = key;
    picker.setAttribute("aria-label", i ? "Second animal" : "First animal");
    select(key, names, i ? b : a, (v) => {
      if (v === (i ? a : b)) [a, b] = [b, a];
      else if (i) b = v;
      else a = v;
      compare();
    });
    const score = el("div", null, $("bars"));
    score.style.setProperty("--color", colors[i]);
    const value = el("strong", null, score);
    const bar = el("i", null, el("div", null, score, "line"));
    const secondary = el("span", null, score);
    scores.push({ value, bar, secondary });
  }

  const slider = $("year");
  slider.min = years[0];
  slider.max = years.at(-1);
  slider.oninput = () => {
    year = +slider.value;
    compare();
  };
  $("nextYear").onclick = () => {
    year = years[years.indexOf(year) + 1];
    compare();
  };
  $("prevYear").onclick = () => {
    year = years[years.indexOf(year) - 1];
    compare();
  };
  $("swap").onclick = () => {
    [a, b] = [b, a];
    compare();
  };
  $("shuffle").onclick = () => {
    const candidates = flips.filter((pair) => !samePair(pair, selected()));
    if (!candidates.length) return;
    ({ a, b, year } = draw(candidates, 1)[0]);
    compare();
    inspect();
  };
  function inspect() {
    $("winner").tabIndex = -1;
    $("winner").focus({ preventScroll: true });
    $("comparison").scrollIntoView({ block: "nearest" });
  }

  function rankings() {
    const list = $("rank");
    const all = rank(names.map((n) => [n, val(n)]));
    const selected = all.filter(([n]) =>
      n.toLowerCase().includes($("filter").value.trim().toLowerCase()),
    );
    list.replaceChildren();
    for (const [name, value, r] of selected.slice(0, limit)) {
      const btn = action(list, null, () => {
        if (a === name) [a, b] = [b, a];
        else b = name;
        compare();
        inspect();
      });
      if (name === a || name === b) btn.className = name === a ? "a" : "b";
      for (const s of [r, name, fmt(value)]) el("span", s, btn);
      btn.setAttribute(
        "aria-label",
        `Rank ${r}, ${name}, ${pretty(value, unit())}. Compare this label`,
      );
    }
    if (!selected.length) put("rank", "No recorded matches in this year.");
    $("more").hidden = limit >= selected.length;
    put("ranking", year + " · " + all.length + " labels with " + unit());
  }
  $("filter").oninput = () => {
    limit = 10;
    rankings();
  };
  $("more").onclick = () => {
    limit += 20;
    rankings();
  };

  function evidence() {
    put("evidence-title", year + " · Check the two records");
    const table = $("records");
    table.replaceChildren();
    const head = el("div", null, table);
    el("b", "Animal label", head);
    el("b", "Reports", head);
    el("b", "Staff hours", head);
    for (const n of [a, b]) {
      const item = el("div", null, table);
      el("b", n, item);
      ["Total Incidents", "Total Staff Hours"].forEach((field, i) => {
        const sourceRow = data.sourceRows[n][i];
        const value = fmt(row(n)[i + 2]);
        const link = el("a", value, item);
        link.href = data.originals[i];
        el("span", "Row " + sourceRow + " ↗", link);
        link.title = `${n} · ${field} ${year} · CSV row ${sourceRow}`;
        link.setAttribute("aria-label", link.title + " · " + value);
      });
    }
  }

  function renderHistory() {
    const timeline = $("timeline");
    const restore = timeline.contains(document.activeElement);
    timeline.replaceChildren();
    put("historytitle", a + " / " + b + " · " + unit());
    const max = Math.max(...years.flatMap((y) => [val(a, y), val(b, y)]), 1);
    for (const y of years) {
      const btn = action(
        timeline,
        null,
        () => {
          year = y;
          compare();
        },
        y === year,
      );
      el("span", y, btn);
      const bars = el("span", null, btn);
      for (const n of [a, b])
        el("b", null, bars).style.width = (100 * (val(n, y) ?? 0)) / max + "%";
      el("span", fmt(val(a, y)) + " / " + fmt(val(b, y)), btn);
      btn.setAttribute(
        "aria-label",
        `${y}, ${unit()}. ${a} ${fmt(val(a, y))}, ${b} ${fmt(val(b, y))}`,
      );
      if (restore && y === year) btn.focus({ preventScroll: true });
    }
  }

  function trails() {
    const trail = $("trail");
    trail.replaceChildren();
    $("key").replaceChildren();
    el("b", "A · " + a, $("key"), "a");
    el("b", "B · " + b, $("key"), "b");
    let count = 0,
      comparable = 0;
    for (const y of years) {
      const { reports, hours, flip } = result(y);
      if (reports && hours) comparable++;
      if (flip) count++;
      const btn = action(
        trail,
        null,
        () => {
          year = y;
          compare();
          inspect();
        },
        y === year,
      );
      btn.className = "signal";
      el("span", y + (flip ? " ★" : ""), btn);
      for (const key of [reports, hours]) {
        const cell = el(
          "span",
          decisive(key) ? key.toUpperCase() : label(key),
          btn,
          key || "blank",
        );
        cell.title = label(key);
      }
      const desc = (k) =>
        k ? (k === "tie" ? "tie" : label(k) + " led") : "missing";
      btn.setAttribute(
        "aria-label",
        `${y}. Reports, ${desc(reports)}. Staff hours, ${desc(hours)}.${flip ? " Reversal." : ""}`,
      );
    }
    put(
      "flips",
      comparable
        ? `Different leaders in ${count} of ${comparable} years with both measures for both labels.`
        : "No year has both measures for these two labels. Try another animal.",
    );
  }

  function results() {
    $("a").value = a;
    $("b").value = b;
    slider.value = year;
    $("nextYear").disabled = year === years.at(-1);
    $("prevYear").disabled = year === years[0];
    $("shuffle").disabled = !flips.some((pair) => !samePair(pair, selected()));
    put("yearlabel", year);
    const current = result();
    const top = current[mode];
    const max = Math.max(val(a), val(b), 1);
    [a, b].forEach((name, i) => {
      const { value, bar, secondary } = scores[i];
      const score = val(name);
      portraits[i].setAttribute("href", "./animals.svg#" + profile(name));
      value.textContent = fmt(score);
      el("span", " " + (score === 1 ? unit().slice(0, -1) : unit()), value);
      bar.style.width = (100 * (score ?? 0)) / max + "%";
      const other = row(name)[mode === "hours" ? 2 : 3];
      secondary.textContent = pretty(other, otherUnit());
      value.parentElement.setAttribute("role", "group");
      value.parentElement.setAttribute("aria-label", name);
      $(i ? "b" : "a").title = name;
    });
    const delta = Math.abs(val(a) - val(b));
    put(
      "winner",
      top == null
        ? year + " · Missing data for this comparison."
        : top === "tie"
          ? year + " · A tie for " + unit() + "."
          : `${year} · ${label(top)} led by ${pretty(delta, unit())}.`,
    );
    const other = mode === "hours" ? current.reports : current.hours;
    put("twist", current.flip ? `${label(other)} led in ${otherUnit()}.` : "");
    evidence();
    renderHistory();
    trails();
    rankings();
  }

  function render() {
    const pending = round && !round.answered;
    put("copied", "");
    modes(mode, (m) => {
      mode = m;
      compare();
    });
    $("play").hidden = !!round;
    $("game").hidden = !round;
    $("quiz").hidden = !pending;
    $("next").hidden = !round?.answered;
    $("comparison").hidden =
      $("evidence").hidden =
      $("explore").hidden =
      $("changes").hidden =
        !!pending;
    $("workspace").classList.toggle("asking", !!pending);
    $("challenge").hidden =
      !!pending ||
      !decisive(result()[mode]) ||
      !namedAnimal(a) ||
      !namedAnimal(b);
    $("copy").textContent = pending ? "Copy question" : "Copy this view";
    $("choices").replaceChildren();
    $("answer").textContent = "";
    save(pending ? { ...selected(), quiz: 1 } : selected());
    if (!pending) results();
    if (!round) return;
    const { score, queue, index, answered } = round;
    put("score", `Round ${index + 1} of ${queue.length} · ${score} correct`);
    if (answered) {
      const correct = answered === label(result()[mode]);
      put(
        "answer",
        correct
          ? "You called it! " + answered + " led."
          : "You picked " + answered + ". " + label(result()[mode]) + " led.",
      );
      put(
        "next",
        index + 1 === queue.length ? "Play a new set" : "Next question →",
      );
      return;
    }
    put("quiztitle", "Which had more " + unit() + " in " + year + "?");
    for (const n of [a, b]) {
      const button = action($("choices"), null, () => {
        if (!round || round.answered) return;
        round.answered = n;
        if (n === label(result()[mode])) round.score++;
        render();
        $("next").focus({ preventScroll: true });
        $("winner").scrollIntoView({ block: "nearest" });
      });
      portrait(button, n);
      el("span", n, button);
    }
  }
  function compare() {
    round = null;
    render();
  }
  function question() {
    ({ a, b, year } = round.queue[round.index]);
    round.answered = null;
    render();
    $("choices").firstChild.focus({ preventScroll: true });
    $("choices").scrollIntoView({ block: "nearest" });
  }
  function start(first) {
    const pool = pairPool(byYear, mode, data.game.topRanks).filter(
      (p) => !samePair(p, selected()),
    );
    const queue = first
      ? [first, ...draw(pool, data.game.rounds - 1)]
      : draw(pool, data.game.rounds);
    if (!queue.length) {
      compare();
      $("play").disabled = true;
      put("copied", "No unequal pairs are available for this measure.");
      return;
    }
    round = { queue, index: 0, score: 0 };
    question();
  }
  $("play").onclick = () => start();
  $("next").onclick = () => {
    if (++round.index === round.queue.length) start();
    else question();
  };
  $("exit").onclick = () => {
    compare();
    $("play").focus();
  };
  $("challenge").onclick = async () => {
    const url = new URL(location.href);
    url.hash = new URLSearchParams({ ...selected(), quiz: 1 });
    try {
      await navigator.clipboard.writeText(url.href);
      put(
        "copied",
        "Question copied. The answer and your score stay out of the link.",
      );
    } catch {
      $("copied").replaceChildren();
      const input = el("input", null, $("copied"));
      input.value = url.href;
      input.setAttribute("aria-label", "Copy the question link");
      input.select();
    }
  };
  if (
    param("quiz", ["1"], "") === "1" &&
    namedAnimal(a) &&
    namedAnimal(b) &&
    decisive(result()[mode])
  )
    start(selected());
  else render();
});
