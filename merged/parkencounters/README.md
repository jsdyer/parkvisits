**[This section now runs in Park Visits](https://coolcode.ca/parkvisits/parkencounters/).** Run the commands below from `merged/parkencounters/`. Publish through the [host build](../../README.md). The original address remains a permanent shortcut.

# Park Encounters

[Open the interactive example](https://coolcode.ca/parkencounters/#year=2024&a=Elk&b=Grizzly+Bear&mode=hours)

Which animals took more staff time? Compare Parks Canada reports, spot a reversal or play a wildlife quiz.

<!-- coolcode:guide -->
Which took more staff time, beavers or wolves? In 2024 Parks Canada recorded 36 beaver reports and 98 wolf reports. Beavers took 386 staff hours and wolves took 208. Choose Find a reversal for another pair, then select a starred year to inspect the original records.
<!-- /coolcode:guide -->

## Try it

- [Play the beaver and wolf question](https://coolcode.ca/parkencounters/#a=Beaver&b=Wolf&year=2024&mode=hours&quiz=1). Choose an animal to reveal totals, the difference and links to the two publisher files. Rows 24 and 372 in both files contain the 2024 example. A copied question starts a fresh set with that pair first. Later questions are random. Each correct answer earns one point. Replay starts a new set. Changing the comparison ends the current set.
- [Inspect the same comparison](https://coolcode.ca/parkencounters/#a=Beaver&b=Wolf&year=2024&mode=hours). The larger of the two totals fills its bar. Switch measures, change either animal, or use the year controls. The A and B columns in the year chart show which of your two labels led in each measure. A star marks a reversal within that year. It does not mean either value changed from the previous year. Both figures for each animal must be present. A tie counts toward years with complete coverage but cannot be a reversal.
- [Elk and grizzly bears](https://coolcode.ca/parkencounters/#a=Elk&b=Grizzly+Bear&year=2024&mode=reports) split the lead in 13 of 15 years. In 2024 elk had more reports (2,020 to 976), while grizzly bears took more staff hours (2,654 to 2,099). Try the year chart to find the two exceptions.

## Sources and interpretation

[Parks Canada](https://open.canada.ca/data/en/dataset/743a0b4a-9e33-4b12-981a-9f9fd3dd1680) · 2010–2024 · checked 2026-12-24.

- [CSV](https://open.canada.ca/data/dataset/743a0b4a-9e33-4b12-981a-9f9fd3dd1680/resource/6b12979e-29b0-42fc-babd-d26935b4f0e8/download/pca-number-of-incidents-by-species-2010-2024.csv) · Read Total Incidents 2024 for Elk and Grizzly Bear. Expect 2,020 and 976.

- [CSV](https://open.canada.ca/data/dataset/743a0b4a-9e33-4b12-981a-9f9fd3dd1680/resource/ad0d911c-7831-4c9b-b862-93236e88ce37/download/pca-hours-of-staff-time-by-species-2010-2024.csv) · Read Total Staff Hours 2024 for the same pair. Expect 2,099 and 2,654.

The two 382-row files are joined by species label and year. Each species and year appears once even if there is no value. Rankings share positions for ties. The annual ranking includes all labels, including “None” and “Unknown” categories. Each comparison links to both original files with the corresponding CSV row numbers, counting the heading as row one. The display order can differ from the original row order.

Random questions draw distinct pair-and-year combinations from the top 15 ranks in the chosen measure, including ties at the cut-off. They exclude tied pairs, missing values, “None” and “Unknown” labels. Find a reversal draws from the union of those top ranks in both measures and requires different leaders. Share question accepts any pair of named labels with unequal published figures, even outside the top ranks. Invalid, missing or tied quiz selections open in comparison mode. Illustrations are decorative and some labels share a picture.

The two CSVs use the same species labels. Hours are total staff time for each label in that year. A published zero remains zero, even for rounded hours. Blank cells have no reported figure. Only compare the recorded workload. Staffing, reporting and visitation can change. Adapted under the Open Government Licence – Canada.

## Expand or customize

1. Add a preset to `scripts/edition.json`, for example `["Another view", "a=Black+Bear&b=Elk&year=2021&mode=reports"]`. The menu comes from that file. You can also copy the fragment from any valid view. All captured values remain selectable. Use game.rounds for the set size and game.topRanks for the ranked pool. Update the on-page explanation and quiz checks if those defaults change. The importer records the row number independently for each source. It preserves the original order in those references even when display sorting differs.
2. Run `python3 scripts/import_data.py` to rebuild the JSON and CSV from the dated archive. Add `--check` to compare without writing. Use `python3 scripts/import_data.py --fetch --check` for a voluntary publisher check. The regular build and tests work offline.
3. This is a fixed, reviewed edition. Check the catalogue annually for new year columns and replacement files. Keep blanks distinct from zero. A changed download fails the hash check before writing. To publish a new edition, save new inputs under a new `archive/YYYY-MM-DD/` folder, keep the previous captures, confirm definitions and units, and review source URLs, hashes, expected fields, ranges, examples and checks before changing the edition date. Review the normalized output against independent source totals and update labels and dates in the page and guide. Earlier editions remain reproducible from Git.
4. Run the checks and inspect the built site. Playwright is only needed for browser tests.

```sh
python3 scripts/import_data.py --check
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 -m http.server 8000 --directory dist
```

5. Commit reviewed source, tests and data to main. A successful Pages workflow publishes `dist/` on pushes to main. Verify the public example and CSV, then reconcile the [CoolCode lifecycle](https://github.com/jsdyer/jsdyer.github.io/blob/main/docs/tool-lifecycle.md) including the catalogue, guide and edition review. This project has no scheduled collector.

## Privacy

The initial requests load public assets and shared CoolCode navigation and aggregate counting. The page computes the charts and game locally. The copied URL includes the selected view in its fragment. The question link contains the selected labels, year, measure and quiz flag. Scores, guesses and filter text stay in the tab. Following a source link opens the publisher’s site.

By Jeffrey Dyer
