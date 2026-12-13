import { el, fmt, put } from "../ui.mjs";
import { display } from "../model.mjs";
import { plotAttendance } from "../charts.mjs";
import {
  annual,
  busiest,
  latest,
  listingUrl,
  months,
  nearest,
  normalized,
  ratio,
  slug,
  yearLabel,
} from "./model.mjs";

const presets = {
  rockies: ["Banff National Park", "YELL"],
  border: ["Waterton Lakes National Park", "GLAC"],
  coast: ["Pacific Rim National Park Reserve", "OLYM"],
  atlantic: ["Fundy National Park", "ACAD"],
};
const node = (tag, text = "") =>
  Object.assign(document.createElement(tag), { textContent: text });
const link = (title, url) => Object.assign(node("a", title), { href: url });
const options = (list) =>
  list.map(([value, label]) => new Option(label, value));
const sorted = (entries) =>
  entries.sort((a, b) => a[1].localeCompare(b[1], "en-CA"));
const percent = (v, sign = false) =>
  v.toLocaleString("en-CA", {
    style: "percent",
    maximumFractionDigits: 1,
    signDisplay: sign ? "exceptZero" : "auto",
  });
const fiscalDate = (y) =>
  "April " + Number(y.slice(0, 4)) + " to March " + (Number(y.slice(0, 4)) + 1);

function populateDirectory(id, items) {
  const labels = [...new Set(items)].sort();
  el(id).append(...labels.map((k) => new Option(k, k)));
}
function card(i, name, visits, prior) {
  put("label" + i, name);
  put("value" + i, display(visits));
  const change = ratio(prior, visits);
  put(
    "change" + i,
    change === null
      ? "No year-over-year rate"
      : percent(change, true) + " from the previous year",
  );
}
function history(data, ca, other, year) {
  const header = node("thead"),
    tr = header.insertRow();
  for (const col of [
    "Fiscal year · CSV",
    "Canada · " + ca,
    "US · " + other.name,
  ]) {
    const th = node("th", col);
    th.scope = "col";
    tr.append(th);
  }
  const body = node("tbody");
  for (const y of [...data.years].reverse()) {
    const row = body.insertRow();
    if (y === year) row.className = "selected";
    const th = node("th");
    th.scope = "row";
    th.append(link(yearLabel(y, data.finalYear), data.sources[y]));
    row.append(th);
    row.insertCell().textContent = display(data.sites[ca][y]);
    row.insertCell().textContent = display(other.years[y]);
  }
  el("history").replaceChildren(header, body);
}
function season(park, year) {
  const values = park.months[year] ?? Array(12).fill(null);
  const best = busiest(values);
  put("season", park.name + " by month");
  const peak = best
    ? best.months
        .map((m) =>
          new Date(2000, months.indexOf(m) + 3, 1).toLocaleDateString("en-CA", {
            month: "long",
          }),
        )
        .join(" and ") +
      " led with " +
      fmt(best.visits) +
      " visits" +
      (best.months.length > 1 ? " each" : "") +
      " (" +
      percent(best.share) +
      " of the year" +
      (best.months.length > 1 ? " each" : "") +
      ")."
    : values.every((n) => n === 0)
      ? "The source reports zero in all 12 months."
      : "At least one month is missing. No annual total was calculated.";
  put("peak", fiscalDate(year) + ". " + peak);
  const max = Math.max(1, ...values.filter(Number.isFinite));
  el("monthly").replaceChildren(
    ...values.map((v, i) => {
      const m = node("div");
      m.className = "month" + (best?.months.includes(months[i]) ? " high" : "");
      const b = node(
        "b",
        months[i] + " " + (Number(year.slice(0, 4)) + Number(i >= 9)),
      );
      const bar = node("i");
      bar.style.width = (v / max) * 100 + "%";
      m.append(b, bar, node("span", Number.isFinite(v) ? fmt(v) : "Missing"));
      return m;
    }),
  );
}
function filteredDirectory(parks, kind) {
  return sorted(
    Object.entries(parks)
      .filter(([, v]) => !kind || v.listings.some((x) => x.kind === kind))
      .map(([id, p]) => [id, p.name]),
  );
}
function usList(park, code) {
  const items = park.listings;
  const kind = el("kind").value;
  const q = el("term").value.toLowerCase().trim();
  const visible = items.filter(
    (r) =>
      (!kind || r.kind === kind) &&
      [r.name, r.kind].join(" ").toLowerCase().includes(q),
  );
  const area = ["KICA", "SEQU"].includes(code)
    ? " These parks share the Sequoia and Kings Canyon directory."
    : "";
  put(
    "usnote",
    visible.length +
      " of " +
      items.length +
      " directory listings." +
      area +
      (visible.length ? "" : " Try another type or clear the search."),
  );
  el("listings").replaceChildren(
    ...visible.map((item) => {
      const li = node("li");
      const detail = [
        item.kind,
        item.reserve ? "Reservation option listed" : "",
        item.units ? fmt(item.units) + " listed units" : "",
      ]
        .filter(Boolean)
        .join(" · ");
      li.append(
        link(item.name, listingUrl(item)),
        Object.assign(node("span", detail), { className: "small" }),
      );
      return li;
    }),
  );
}
function facilities(ca, code, data) {
  const park = data.parks[code];
  const links = data.canada[ca] || [];
  const local = data.services[ca] || [];
  el("features").replaceChildren(
    ...local.map((site) => {
      const group = node("div");
      const title = node("p");
      title.append(link(site.title, site.url));
      const tags = node("div");
      tags.className = "tags";
      for (const item of site.services) {
        const tag = node("button", item);
        const active = el("stay").value === "day-" + item;
        tag.setAttribute("aria-pressed", String(active));
        tag.onclick = () => {
          el("stay").value = active ? "" : "day-" + item;
          el("stay").dispatchEvent(new Event("change"));
        };
        tags.append(tag);
      }
      group.append(
        title,
        tags,
        Object.assign(
          node(
            "p",
            "Parks Canada · Facilities and services · Checked " + site.checked,
          ),
          { className: "small" },
        ),
      );
      return group;
    }),
  );
  if (!local.length)
    put("features", "No visitor service list was matched for this site.");
  else
    el("features").prepend(
      node("p", "Choose a service to find other sites that list it."),
    );
  const counts = new Map();
  for (const row of park.listings)
    counts.set(row.kind, (counts.get(row.kind) || 0) + 1);
  el("mix").replaceChildren(
    ...[...counts]
      .sort((a, b) => b[1] - a[1])
      .map(([kind, n]) => {
        const b = node("button", kind + " · " + n);
        const active = el("kind").value === kind;
        b.setAttribute("aria-pressed", String(active));
        b.onclick = () => {
          el("kind").value = active ? "" : kind;
          el("kind").dispatchEvent(new Event("change"));
        };
        return b;
      }),
  );
  put("caname", ca);
  put("usname", park.name);
  put(
    "canote",
    links.length
      ? "Select an option to open its park guide."
      : "No direct accommodation links were matched to this site.",
  );
  el("stays").replaceChildren(
    ...links.map((entry) => {
      const li = node("li");
      const label =
        ca === "Mount Revelstoke & Glacier National Parks"
          ? entry.site + " · " + entry.label
          : entry.label;
      if (el("stay").value === entry.label) li.className = "chosen";
      li.append(link(label, entry.url));
      return li;
    }),
  );
  el("capage").href = "../places/" + slug(ca) + "/";
  const joint = ["KICA", "SEQU"].includes(code);
  el("nps").href =
    "https://www.nps.gov/" +
    (joint ? "seki" : code.toLowerCase()) +
    "/index.htm";
  const query = joint ? "Sequoia" : park.name.split(" National Park")[0];
  el("atlas").href =
    "https://coolcode.ca/recreationatlas/?view=us#" +
    new URLSearchParams({ q: query });
  usList(park, code);
}
async function start() {
  const [data, abroad, inventory] = await Promise.all(
    ["edition", "international", "services"].map(async (key) => {
      const response = await fetch("../data/" + key + ".json");
      if (!response.ok) throw Error("Could not load park data");
      return response.json();
    }),
  );
  const aliases = {
    "Accessible Parking": "Accessible parking",
    "Accessible toilet": "Accessible toilets",
    Accommodations: "Accommodation",
    "Gift Shop": "Gift shop",
    "Emergency shelter": "Emergency shelters",
    "Visitor Centre": "Visitor centre",
    "Rentals canoeing": "Canoe rentals",
    "Rentals kayaking": "Kayak rentals",
  };
  abroad.services = inventory.places;
  for (const site of Object.values(inventory.places).flat()) {
    site.services = [
      ...new Set(
        site.services.map((title) =>
          Object.hasOwn(aliases, title) ? aliases[title] : title,
        ),
      ),
    ];
  }
  data.years = data.years.filter((y) => y <= abroad.end);
  const { years, sites } = data;
  data.finalYear = abroad.finalCalendarYear;
  const { parks } = abroad;
  for (const park of Object.values(parks)) park.years = annual(park);
  const canada = sorted(
    Object.keys(sites)
      .filter((k) => Object.values(sites[k]).some(Number.isFinite))
      .map((k) => [k, k]),
  );
  const params = new URLSearchParams(location.search);
  const finalYears = years.filter(
    (y) => Number(y.slice(0, 4)) + 1 <= data.finalYear,
  );
  const national = (place) => /National Parks?\b|Marine Park/.test(place);
  for (const [label, group] of [
    ["Parks and reserves", true],
    ["Other Canadian sites", false],
  ]) {
    const list = node("optgroup");
    list.label = label;
    list.append(
      ...options(canada.filter(([name]) => national(name) === group)),
    );
    el("ca").append(list);
  }
  el("us").append(...options(filteredDirectory(parks, "")));
  el("year").append(
    ...options(
      [...years].reverse().map((y) => [y, yearLabel(y, data.finalYear)]),
    ),
  );
  el("slide").max = years.length - 1;
  const initial =
    canada.find(([k]) => slug(k) === params.get("ca"))?.[0] ??
    presets.rockies[0];
  el("ca").value = initial;
  const requested = params.get("us");
  el("us").value = Object.hasOwn(parks, requested) ? requested : "YELL";
  if (params.get("scale") === "index") el("scale").value = "index";
  el("year").value = years.includes(params.get("year"))
    ? params.get("year")
    : (latest(finalYears, sites[initial], parks[el("us").value].years) ??
      finalYears.at(-1));
  const available = Object.entries(abroad.services)
    .filter(([place]) => sites[place])
    .flatMap(([, value]) => value.flatMap((v) => v.services));
  const sleeping = Object.entries(abroad.canada)
    .filter(([place]) => sites[place])
    .flatMap(([, links]) => links.map((v) => v.label));
  for (const [title, items, prefix] of [
    ["Visitor services", available, "day-"],
    ["Overnight options", sleeping, ""],
  ]) {
    const group = node("optgroup");
    group.label = title;
    group.append(
      ...[...new Set(items)].sort().map((v) => {
        const shared = available.includes(v) && sleeping.includes(v);
        const label = shared ? v + (prefix ? " · park services" : " · overnight guide") : v;
        return new Option(label, prefix + v);
      }),
    );
    el("stay").append(group);
  }
  populateDirectory(
    "kind",
    Object.values(parks).flatMap((p) => p.listings.map((r) => r.kind)),
  );
  put(
    "coverage",
    canada.length +
      " Canadian sites · " +
      abroad.count +
      " US national parks · " +
      years[0] +
      " to " +
      abroad.end,
  );
  put(
    "dates",
    "Canadian accommodation links checked " +
      abroad.checked +
      ". US listings reflect the " +
      abroad.exported +
      " directory.",
  );
  put(
    "checked",
    "Canadian attendance retrieved " +
      data.retrieved +
      ". US monthly data checked " +
      abroad.checked +
      ". US counts after December " +
      data.finalYear +
      " are treated as preliminary.",
  );
  el("usSource").href = abroad.monthlySource;
  function closestYear() {
    const candidate = latest(
      years,
      sites[el("ca").value],
      parks[el("us").value].years,
    );
    if (candidate) el("year").value = candidate;
    return candidate;
  }
  function pick(year) {
    el("year").value = year;
    render();
  }
  function plot() {
    const ca = el("ca").value,
      code = el("us").value,
      park = parks[code],
      year = el("year").value;
    const indexed = el("scale").value === "index";
    const relative = indexed ? normalized(years, sites[ca], park.years) : null;
    const showIndex = Boolean(relative);
    const a = "Canada · " + ca,
      b = "US · " + park.name;
    put(
      "basis",
      showIndex
        ? "Each site starts at 100 in " +
            relative.base +
            ", their first shared year with positive counts. An index of 120 means 20% growth since then."
        : indexed
          ? "No shared positive starting year. Showing visit counts instead."
          : "Both lines use the same scale. Select a point on the chart or move the slider to inspect a year.",
    );
    plotAttendance(
      {
        years,
        sites: {
          [a]: relative?.first ?? sites[ca],
          [b]: relative?.second ?? park.years,
        },
      },
      [a, b],
      year,
      { indexed: showIndex, pickYear: pick },
    );
  }
  function render(message = "") {
    const ca = el("ca").value,
      code = el("us").value,
      park = parks[code],
      year = el("year").value;
    const i = years.indexOf(year),
      prior = years[i - 1],
      a = sites[ca][year],
      b = park.years[year];
    const flagged = yearLabel(year, data.finalYear) !== year;
    put("matched", message);
    el("slide").value = i;
    put("inspected", yearLabel(year, data.finalYear));
    card(1, ca, a, sites[ca][prior]);
    card(2, park.name, b, park.years[prior]);
    const result =
      !Number.isFinite(a) || !Number.isFinite(b)
        ? "Both counts are needed to compare. Choose the latest shared year."
        : a === b
          ? "Both recorded " + fmt(a) + " visits."
          : (a > b ? ca : park.name) +
            " recorded " +
            fmt(Math.abs(a - b)) +
            " more visits.";
    put("finding", fiscalDate(year) + ". " + result);
    const counts = (v) =>
      Number.isFinite(v) ? display(v) + " visits" : display(v);
    put(
      "facilitySelection",
      yearLabel(year, data.finalYear) +
        " · " +
        ca +
        " · " +
        counts(a) +
        " / " +
        park.name +
        " · " +
        counts(b),
    );
    put(
      "caution",
      (flagged ? "* The US total includes preliminary monthly data. " : "") +
        "Visits include repeat trips. The agencies use different counting methods.",
    );
    put(
      "finality",
      "* US monthly counts after December " +
        data.finalYear +
        " are preliminary. Gaps indicate unavailable counts. Both lines cover the same April–March years.",
    );
    el("caSource").href = data.sources[year];
    el("similar").disabled = !Number.isFinite(a);
    put(
      "similar",
      Number.isFinite(a)
        ? "Find the closest visit count"
        : "Canadian count unavailable",
    );
    el("latest").disabled = !latest(years, sites[ca], park.years);
    const query = new URLSearchParams({ ca: slug(ca), us: code, year });
    if (el("scale").value === "index") query.set("scale", "index");
    el("share").href = "?" + query;
    window.history.replaceState(null, "", "?" + query + location.hash);
    plot();
    history(data, ca, park, year);
    season(park, year);
  }
  function refreshPlaces(message = "") {
    const wanted = el("stay").value;
    const filteredCA = canada.filter(
      ([k]) =>
        !wanted ||
        abroad.canada[k]?.some((r) => r.label === wanted) ||
        abroad.services[k]?.some(
          (r) =>
            r.services.includes(wanted.slice(4)) && wanted.startsWith("day-"),
        ),
    );
    const filteredUS = filteredDirectory(parks, el("kind").value);
    for (const [id, match, choices] of [
      ["ca", "camatch", filteredCA],
      ["us", "usmatch", filteredUS],
    ]) {
      const previous = el(id).value;
      el(match).replaceChildren(...options(choices));
      el(match).value = choices.some(([k]) => k === previous)
        ? previous
        : choices[0][0];
      el(id).value = el(match).value;
    }
    facilities(el("ca").value, el("us").value, abroad);
    render(message);
  }
  function resetLists() {
    for (const id of ["stay", "kind", "term"]) el(id).value = "";
  }
  for (const id of ["ca", "us"])
    el(id).onchange = () => {
      if (id === "ca") el("stay").value = "";
      else {
        el("kind").value = "";
        el("term").value = "";
      }
      refreshPlaces();
    };
  for (const id of ["stay", "kind", "camatch", "usmatch"])
    el(id).onchange = () => {
      if (id === "camatch") el("ca").value = el(id).value;
      if (id === "usmatch") el("us").value = el(id).value;
      if (id === "kind" || id === "usmatch") el("term").value = "";
      refreshPlaces();
    };
  el("term").oninput = () => usList(parks[el("us").value], el("us").value);
  el("similar").onclick = () => {
    const year = el("year").value,
      ca = el("ca").value;
    const match = nearest(sites[ca][year], year, parks);
    if (!match) {
      put("matched", "No complete US counts for this year.");
      return;
    }
    el("kind").value = el("term").value = "";
    el("us").value = match.code;
    refreshPlaces(
      "Closest by number of visits in " +
        year +
        " · " +
        parks[match.code].name +
        ". This compares volume only, regardless of area or park type.",
    );
  };
  for (const button of document.querySelectorAll("[data-pair]"))
    button.onclick = () => {
      const [site, code] = presets[button.dataset.pair];
      resetLists();
      el("ca").value = site;
      el("us").value = code;
      refreshPlaces();
    };
  el("latest").onclick = () => {
    closestYear();
    render();
  };
  el("year").onchange = el("scale").onchange = () => render();
  el("slide").oninput = () => pick(years[Number(el("slide").value)]);
  el("work").hidden = false;
  el("status").hidden = true;
  refreshPlaces();
  const resize = new ResizeObserver(() => plot());
  resize.observe(el("trend"));
}
start().catch((err) => {
  el("status").hidden = false;
  put(
    "status",
    "Could not load the saved comparison. Reload or open the Canadian histories above.",
  );
  console.error(err);
});
