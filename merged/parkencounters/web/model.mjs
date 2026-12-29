export function rank(entries) {
  let place = 0;
  return entries
    .filter((r) => r[1] != null)
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .map(([n, v], i, all) => {
      if (!i || v !== all[i - 1][1]) place = i + 1;
      return [n, v, place];
    });
}
export function leader(a, b) {
  return a == null || b == null ? null : a === b ? "tie" : a > b ? "a" : "b";
}

// The display uses all publisher labels. A game question should name two
// animals, so omit generic placeholders such as “None” or “Unknown bear”.
export const namedAnimal = (name) =>
  !/^(none|unknown|unspecified)\b/i.test(name);
export const decisive = (result) => result === "a" || result === "b";
export const metricIndex = (mode) => (mode === "hours" ? 3 : 2);

export function verdict(first, second) {
  const reports = leader(first[2], second[2]);
  const hours = leader(first[3], second[3]);
  return {
    reports,
    hours,
    flip: decisive(reports) && decisive(hours) && reports !== hours,
  };
}

// Keep top-rank ties in play. A shuffled pair can appear only once per year
// in a set, even when the animals switch sides.
export function pairPool(byYear, mode, topRanks, flipsOnly = false) {
  const pairs = [];
  for (const [year, rows] of byYear) {
    const candidates = new Set();
    for (const k of flipsOnly ? [2, 3] : [metricIndex(mode)]) {
      const order = rank([...rows.values()].map((row) => [row[0], row[k]]));
      for (const [name, , place] of order) {
        if (place > topRanks) break;
        if (namedAnimal(name)) candidates.add(name);
      }
    }
    const names = [...candidates];
    names.forEach((a, i) => {
      for (const b of names.slice(i + 1)) {
        const result = verdict(rows.get(a), rows.get(b));
        if (flipsOnly ? result.flip : decisive(result[mode]))
          pairs.push({ a, b, year });
      }
    });
  }
  return pairs;
}

export function samePair(x, y) {
  return (
    x.year === y.year &&
    ((x.a === y.a && x.b === y.b) || (x.a === y.b && x.b === y.a))
  );
}

export function draw(pool, count, rng = Math.random) {
  const remaining = [...pool],
    chosen = [];
  while (remaining.length && chosen.length < count) {
    const idx = Math.floor(rng() * remaining.length);
    const { a, b, year } = remaining.splice(idx, 1)[0];
    chosen.push(rng() < 0.5 ? { a, b, year } : { a: b, b: a, year });
  }
  return chosen;
}

export function profile(name) {
  if (name === "Black Bear") return "black-bear";
  if (name === "Polar Bear") return "polar-bear";
  if (name === "Grizzly Bear") return "bear";
  if (name === "Red Fox") return "fox";
  if (name === "Moose") return "moose";
  if (name === "Beaver") return "beaver";
  if (name === "Raccoon") return "raccoon";
  if (name === "Bighorn Sheep") return "sheep";
  if (name === "Elk") return "elk";
  if (name === "Wolf" || name === "Coyote") return "wolf";
  if (/deer$|^Caribou$/i.test(name) && namedAnimal(name)) return "deer";
  if (name.endsWith("Bison")) return "bison";
  if (name === "Cougar") return "cougar";
  if (name === "Raven") return "raven";
  return "forest";
}
