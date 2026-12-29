import test from "node:test";
import assert from "node:assert/strict";
import { leader, rank } from "../web/model.mjs";
test("Ties share rank, missing hours are distinct from zero", () => {
  assert.deepEqual(
    rank([
      ["x", 0],
      ["y", 7],
      ["a", 7],
      ["b", null],
    ]),
    [
      ["a", 7, 1],
      ["y", 7, 1],
      ["x", 0, 3],
    ],
  );
  assert.equal(leader(null, 0), null);
  assert.equal(leader(3, 3), "tie");
});

import { readFileSync } from "node:fs";
import { verdict, pairPool, draw, samePair, profile } from "../web/model.mjs";

const { rows, game } = JSON.parse(
  readFileSync(new URL("../web/series.json", import.meta.url)),
);
const byYear = new Map();
for (const row of rows) {
  if (!byYear.has(row[1])) byYear.set(row[1], new Map());
  byYear.get(row[1]).set(row[0], row);
}

test("reversals need two complete comparisons, including a published zero", () => {
  const a = ["A", 2022, 1, 2];
  assert.deepEqual(verdict(a, ["B", 2022, 2, 0]), {
    reports: "b",
    hours: "a",
    flip: true,
  });
  assert.equal(verdict(a, ["B", 2022, 2, null]).flip, false);
  assert.equal(verdict(a, ["B", 2022, 1, 4]).flip, false);
  const y = byYear.get(2024);
  assert.deepEqual(verdict(y.get("Beaver"), y.get("Wolf")), {
    reports: "b",
    hours: "a",
    flip: true,
  });
  assert.equal(
    [...byYear.values()].filter(
      (r) => verdict(r.get("Elk"), r.get("Grizzly Bear")).flip,
    ).length,
    13,
  );
});

test("every random pair has different published figures and named animals", () => {
  for (const mode of ["reports", "hours"]) {
    const pool = pairPool(byYear, mode, game.topRanks);
    assert.ok(pool.length > 100);
    for (const { a, b, year } of pool) {
      const fields = byYear.get(year);
      assert.ok(
        ["a", "b"].includes(verdict(fields.get(a), fields.get(b))[mode]),
      );
      for (const n of [a, b]) assert.doesNotMatch(n, /^(none|unknown)/i);
    }
    assert.equal(
      new Set(
        draw(pool, game.rounds, () => 0).map(
          (p) => p.a + "." + p.b + "." + p.year,
        ),
      ).size,
      game.rounds,
    );
    const twists = pairPool(byYear, mode, game.topRanks, true);
    assert.ok(twists.length);
    for (const { a, b, year } of twists) {
      const fields = byYear.get(year);
      assert.ok(verdict(fields.get(a), fields.get(b)).flip);
    }
  }
});

test("top ranks include ties, and custom labels can use the forest portrait", () => {
  const group = new Map([
    [
      2025,
      new Map(
        [
          ["None", 20],
          ["New", 10],
          ["A", 3],
          ["B", 3],
          ["C", 1],
        ].map(([n, v]) => [n, [n, 2025, v, 7]]),
      ),
    ],
  ]);
  const pairs = pairPool(group, "reports", 3);
  assert.equal(pairs.length, 2);
  assert.ok(samePair(pairs[1], { a: "B", b: "New", year: 2025 }));
  assert.equal(draw(pairs, 10).length, 2);
  assert.equal(pairPool(group, "hours", 10).length, 0);
  assert.equal(profile("New"), "forest");
  assert.equal(profile("Beaver"), "beaver");
});
