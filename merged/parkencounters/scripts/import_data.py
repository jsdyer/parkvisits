"""Reproduce this edition from verified sources. Only network checks use --fetch."""

import argparse, csv, hashlib, io, json, re, urllib.request, zipfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "scripts/edition.json").read_text())
ARCHIVE = ROOT / "archive" / CONFIG["checked"]


def rows(blob):
    return list(csv.reader(io.StringIO(blob.decode("utf-8-sig"))))


def ensure(condition):
    if not condition:
        raise ValueError(
            "Unexpected source coverage, field or control total. Review before publication."
        )


def authenticate(blob, source):
    if hashlib.sha256(blob).hexdigest() != source["sha256"]:
        raise ValueError("Changed source " + source["file"] + " requires a new edition")
    return blob


def read_inputs(fetch):
    parts = []
    for src in CONFIG["sources"]:
        if fetch:
            with urllib.request.urlopen(
                urllib.request.Request(
                    src["url"],
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; CoolCode.ca public data check)"
                    },
                ),
                timeout=75,
            ) as response:
                content = response.read()
        else:
            content = (ARCHIVE / src["file"]).read_bytes()
        parts.append(authenticate(content, src))
    return parts


def transform(parts):
    years = list(range(2010, 2025))

    def species(blob, metric):
        header, *raw = rows(blob)
        ensure(
            header == ["Species Common Name", *[metric + " " + str(y) for y in years]]
        )
        out = {}
        for name, *r in raw:
            name = name.strip()
            ensure(name and name not in out and len(r) == len(years))
            out[name] = [int(v) if v != "" else None for v in r]
        return out

    a = species(parts[0], "Total Incidents")
    b = species(parts[1], "Total Staff Hours")
    ensure(len(a) == len(b) == 382 and set(a) == set(b))
    ensure([a["Elk"][-1], b["Grizzly Bear"][-1]] == [2020, 2654])
    return [
        ["species", "year", "incidents", "staff_hours"],
        *[
            [name, y, a[name][i], b[name][i]]
            for name in sorted(a, key=str.casefold)
            for i, y in enumerate(years)
        ],
    ]


def generate(parts):
    data = transform(parts)
    ensure(len(data) > 1 and all(len(r) == len(data[0]) for r in data))
    dest = io.StringIO()
    csv.writer(dest, lineterminator="\n").writerows(data)
    # Publisher row order differs from our display order. Count each file
    # independently, including the column heading as row one.
    indices = [
        {row[0].strip(): i for i, row in enumerate(rows(part)[1:], start=2)}
        for part in parts
    ]
    labels = list(dict.fromkeys(row[0] for row in data[1:]))
    game = CONFIG["game"]
    ensure(all(type(game[k]) is int and game[k] > 0 for k in ("rounds", "topRanks")))
    ensure(game["topRanks"] >= 2)
    series = {
        "game": game,
        "originals": [s["url"] for s in CONFIG["sources"]],
        "sourceRows": {name: [idx[name] for idx in indices] for name in labels},
        "fields": data[0],
        "rows": data[1:],
        "checked": CONFIG["checked"],
        "presets": CONFIG["presets"],
    }
    return {
        "series.json": json.dumps(series, ensure_ascii=False, separators=(",", ":"))
        + "\n",
        "series.csv": dest.getvalue(),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--fetch", action="store_true")
    args = cli.parse_args()
    exports = generate(read_inputs(args.fetch))
    for name, body in exports.items():
        path = ROOT / "web" / name
        if args.check:
            ensure(path.read_text() == body)
        else:
            temp = path.with_suffix(".tmp")
            temp.write_text(body)
            temp.replace(path)
    print(
        "Verified",
        CONFIG["period"],
        len(json.loads(exports["series.json"])["rows"]),
        "records",
    )


if __name__ == "__main__":
    main()
