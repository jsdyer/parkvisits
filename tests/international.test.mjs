import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  annual,
  busiest,
  latest,
  listingUrl,
  nearest,
  normalized,
  ratio,
  slug,
  total,
  yearLabel,
} from "../web/international/model.mjs";
const sample = (count) => Array(12).fill(count);
const data = JSON.parse(
  readFileSync(new URL("../web/data/international.json", import.meta.url)),
);
const ca = JSON.parse(
  readFileSync(new URL("../web/data/edition.json", import.meta.url)),
);
test("Fiscal totals require all months, retain zeros and handle tied peaks", () => {
  assert.equal(total([...sample(2), 1]), null);
  assert.equal(total(sample(2).slice(1)), null);
  const sparse = sample(2);
  sparse[6] = null;
  assert.equal(total(sparse), null);
  assert.equal(busiest(sparse), null);
  assert.equal(total(sample(0)), 0);
  assert.equal(busiest(sample(0)), null);
  const seq = sample(20);
  seq[0] = 40;
  seq[11] = 40;
  assert.deepEqual(busiest(seq), {
    months: ["Apr", "Mar"],
    share: 40 / 280,
    visits: 40,
  });
});
test("Closest complete US count uses absolute visit difference. No invented matches or rates.", () => {
  const parks = {
    A: { months: { year: sample(10) } },
    B: { months: { year: [118] } },
    C: { months: { year: sample(9) } },
  };
  assert.deepEqual(nearest(110, "year", parks), { code: "C", visits: 108 });
  assert.equal(nearest(20, "other", parks), null);
  assert.equal(nearest("TC", "year", parks), null);
  assert.equal(ratio(0, 8), null);
  assert.equal(ratio(100, 0), -1);
  assert.equal(latest(["a", "b"], { a: 0, b: "UR" }, { a: 0, b: 1 }), "a");
  assert.equal(yearLabel("2024-25", 2025), "2024-25");
  assert.equal(yearLabel("2025-26", 2025), "2025-26*");
});
test("Index starts together at the first positive full year", () => {
  const years = ["a", "b", "c"];
  const result = normalized(
    years,
    { a: 0, b: 100, c: 150 },
    { a: 50, b: 2, c: 0 },
  );
  assert.equal(result.base, "b");
  assert.deepEqual(result.first, { a: null, b: 100, c: 150 });
  assert.deepEqual(result.second, { a: null, b: 100, c: 0 });
  assert.equal(normalized(years, { a: "UR" }, { b: 1 }), null);
});
test("The example covers the same twelve months on both sides", () => {
  assert.equal(ca.sites["Banff National Park"]["2024-25"], 4230156);
  assert.equal(annual(data.parks.YELL)["2024-25"], 4737240);
  assert.equal(data.count, 63);
  assert.equal(data.count, Object.keys(data.parks).length);
  assert.ok(
    data.canada["Banff National Park"].some((s) => s.label === "Camping"),
  );
  assert.equal(
    data.listings,
    Object.values(data.parks).reduce((n, p) => n + p.listings.length, 0),
  );
  assert.equal(new Set(Object.keys(ca.sites).map(slug)).size, ca.count);
  for (const p of Object.values(data.parks)) {
    for (const monthly of Object.values(p.months)) {
      assert.equal(monthly.length, 12);
      assert.ok(
        monthly.every((v) => v === null || (Number.isInteger(v) && v >= 0)),
      );
    }
    assert.equal(new Set(p.listings.map((r) => r.id)).size, p.listings.length);
    for (const r of p.listings)
      assert.equal(new URL(listingUrl(r)).hostname, "www.recreation.gov");
  }
});
