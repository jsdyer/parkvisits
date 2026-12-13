export const months = [
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
  "Jan",
  "Feb",
  "Mar",
];
export function total(values) {
  return values?.length === 12 && values.every(Number.isFinite)
    ? values.reduce((a, b) => a + b, 0)
    : null;
}
export function annual(park) {
  return Object.fromEntries(
    Object.entries(park.months).map(([year, v]) => [year, total(v)]),
  );
}
export function latest(years, first, second) {
  return years.findLast(
    (y) => Number.isFinite(first[y]) && Number.isFinite(second[y]),
  );
}
export function yearLabel(year, finalYear) {
  return Number(year.slice(0, 4)) + 1 > finalYear ? year + "*" : year;
}
export function ratio(start, end) {
  return start > 0 && Number.isFinite(end) ? end / start - 1 : null;
}
export function nearest(count, year, parks) {
  if (!Number.isFinite(count)) return null;
  return (
    Object.keys(parks)
      .map((code) => ({ code, visits: total(parks[code].months[year]) }))
      .filter((p) => p.visits !== null)
      .sort(
        (a, b) =>
          Math.abs(a.visits - count) - Math.abs(b.visits - count) ||
          a.code.localeCompare(b.code),
      )[0] ?? null
  );
}
export function normalized(years, first, second) {
  const base = years.find((y) => first[y] > 0 && second[y] > 0);
  if (!base) return null;
  const index = (series) =>
    Object.fromEntries(
      years.map((y) => [
        y,
        y >= base && Number.isFinite(series[y])
          ? Math.round((series[y] / series[base]) * 1000) / 10
          : null,
      ]),
    );
  return { base, first: index(first), second: index(second) };
}
export function busiest(values) {
  const count = total(values);
  if (!count) return null;
  const high = Math.max(...values);
  return {
    months: months.filter((_, i) => values[i] === high),
    visits: high,
    share: high / count,
  };
}
export function slug(name) {
  return name
    .normalize("NFKD")
    .replace(/[^\x00-\x7F]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}
export function listingUrl(item) {
  return item.kind === "Campground" && /^\d+$/.test(item.id)
    ? "https://www.recreation.gov/camping/campgrounds/" + item.id
    : "https://www.recreation.gov/search?q=" + encodeURIComponent(item.name);
}
