# Park Visits

Compare annual attendance at national parks, marine parks and historic sites across Canada. [Play Photo Finish](https://coolcode.ca/parkvisits/#photo=atlantic&view=play) · [Reveal the answer](https://coolcode.ca/parkvisits/#photo=atlantic&view=answer) · [Find nearby places](https://coolcode.ca/parkvisits/#nearby).

<!-- coolcode:guide -->
Grand-Pré and L’Anse aux Meadows were one visit apart. Pick the fiscal year, then replay the three years to see the gap change from 3,389 visits to one to 3,041. Try the two ships next or open All years to chart both sites. Planning a trip? Choose Banff National Park and follow Reservation dates to see when bookings open in Camp Calendar.
Beavers or wolves? Try the Park Encounters quiz and compare reports with staff hours. These wildlife records cover Parks Canada nationally and cannot tell you which animals you might see at a particular park.
<!-- /coolcode:guide -->

[Browse annual attendance by park and historic site](https://coolcode.ca/parkvisits/places/). The offline Pages build writes a dated HTML result for each qualifying record and lists it in the project sitemap. New records are published with the next successful data build.

[Browse regional park pairs](https://coolcode.ca/parkvisits/comparisons/). These nine curated pairs rebuild from the same edition. Each comparison uses the most recent fiscal year with numeric counts for both parks and identifies newer reporting gaps. Site locations follow the [Parks Canada directory](https://parks.canada.ca/pn-np).

## Parks Canada reservations and visits

[Banff attendance history](https://coolcode.ca/parkvisits/places/banff-national-park/) and [Banff reservation openings](https://coolcode.ca/campcalendar/booking-dates/#park=Banff+National+Park) link in both directions. The `#park=` link matches the park heading, including every listing for that park. Editing the search restores the wider `#q=` search across activities and locations. Fiscal-year attendance includes repeat visits and cannot predict campsite availability. The standard CoolCode counter attributes each eligible place history view to Park Visits. It sends the tool ID without a park name, address or coordinates.

Both projects build offline from the same reviewed `scripts/park-links.json` file. When updating the schedule, match each park name in Camp Calendar’s `web/data/launches.json` to its published Park Visits `places/` slug. Check both directions before updating the file in both projects. Kejimkujik, Mingan and Trent–Severn have different labels in the two sources. Mount Revelstoke and Glacier have a combined attendance record, so neither individual listing gets a site link. A new listing without a reviewed match keeps the general directory link.

## Photo Finish

The two counters show visits for the year you need to find. Pick one of three fiscal years. The answer highlights in gold and the gap under each year shows how far apart the two totals were. Choose any year to inspect its numbers, or select **Replay 3 years** to step through the three records in order. **Stop replay** holds a year on screen. **All years** opens the full comparison and **Parks Canada CSV** opens the release for the displayed year.

**Next pair** starts with [HMCS Haida and S.S. Klondike](https://coolcode.ca/parkvisits/#photo=ships&view=play), followed by [Cape Breton Highlands and Chambly Canal](https://coolcode.ca/parkvisits/#photo=canal&view=play). Browse 323 playable comparisons in the December 6, 2026 extract. Some places recur in different years. Drawings are illustrative. The flip counters show annual totals. Parks Canada counts visits, including repeat visits. Fiscal years run from April to March.

The question starts with a qualifying site pair and target year from the archive below. The game looks for a three-year window that includes this year in first, second or third position. It requires six positive numeric counts and exactly one match for the stated gap. It prefers windows where this is the smallest gap but always asks for the exact difference. Five of the 323 current rounds have another year that was even closer. The archive keeps its original centred windows.

Your guess stays in this tab. The URL keeps the pair, whether the answer is showing and any year under inspection. **Hide answer** restores a shareable question. The game reads the same published snapshot as the charts. Links to saved cities, pairs and annual comparisons still open the original tools directly.

## One visit apart

[Grand-Pré and L’Anse aux Meadows](https://coolcode.ca/parkvisits/?tie=atlantic&at=2012-13#near-ties) were 3,389 visits apart in 2011–12, one in 2012–13, and 3,041 in 2013–14. [HMCS Haida and S.S. Klondike](https://coolcode.ca/parkvisits/?tie=ships&at=2017-18#near-ties) were 153 apart, then 25,249 apart. The [2017 free admission year](https://www.canada.ca/en/parks-canada/news/2018/05/hmcs-haida-national-historic-site-officially-opens-for-the-visitor-season.html) overlaps two fiscal years. The totals cannot tell us why attendance changed. These are reported site visits, with repeats and differences in counting methods. The pictures are illustrations.

The middle year in each group of three consecutive fiscal years must have at least 10,000 visits to each place, with the absolute gap no greater than 1% of the larger count. Both places must have positive counts throughout. This removes zeros, unavailable figures and closures from the matching feature only. It finds 323 pairs in the December 6, 2026 extract. Each source link opens the release for that year. Match the Place labels in the details panel and the fiscal year column. The six bars share a scale within a comparison. Previous and following years show how long a close result lasted.

### Expand or customize

New qualifying pairs are detected when you refresh attendance as described below. To add a featured pair put a stable key, fiscal year and exact Place strings in featured in web/near-ties.mjs. Add its button to tie-featured in web/index.html, verify the locations and Parks Canada links for both places in web/pairs.mjs in sorted name order, and add a dedicated illustration only if appropriate. The default for other records is a plain count and bar. Recheck the guide, source labels and presets if the publisher revises a series. Run all tests, the offline build and the phone interaction check before publishing.

## Canada and the United States

[Banff and Yellowstone](https://coolcode.ca/parkvisits/international/?ca=banff-national-park&us=YELL&year=2024-25) recorded 4,230,156 Canadian visits and 4,737,240 US recreation visits respectively from April 2024 through March 2025. Rocky Mountain National Park was closer to Banff in that interval, with 4,152,253 visits. Try [Waterton Lakes and Glacier](https://coolcode.ca/parkvisits/international/?ca=waterton-lakes-national-park&us=GLAC&year=2024-25&scale=index) to see how two neighbouring parks grew from very different starting counts.

### Attendance

The international view uses all Canadian places with numeric attendance, including historic sites. On the US side the comparison covers 63 national parks. The [National Park Service Visitor Use Statistics programme](https://www.nps.gov/subjects/socialscience/visitor-use-statistics-dashboard.htm) reports calendar years. We use its monthly recreation visits via the [Data4ThePeople extract of IRMA public data](https://github.com/Data4ThePeople/NationalParks-public/blob/main/DATASETS.md) and [monthly CSV](https://raw.githubusercontent.com/Data4ThePeople/NationalParks-public/main/data/processed/visits_monthly.csv). See also [NPS Visitor Use Statistics Data Package, 2025](https://doi.org/10.57830/2317666) and the [NPS definitions and release schedule](https://www.nps.gov/subjects/socialscience/statistics-faq.htm). Data4ThePeople supplies the park codes and names. CoolCode builds its own fiscal totals and comparisons. The monthly extract is a secondary source and may lag revisions or new releases.

We add April through March only when all twelve months appear. Missing months remain visible individually. Preliminary US months after December 2025 mark the whole fiscal year with an asterisk. The initial pair opens on its latest shared year through the final calendar cutoff. Latest shared year includes preliminary figures, still requiring complete records. The closest count uses absolute difference for the selected year among reporting US parks, breaking ties alphabetically by code. Relative growth starts at 100 in the first year when both counts were positive. There is no interpolation. Repeat entries, site boundaries and counting practices limit interpretation. For example, Canada reports Mount Revelstoke and Glacier together. The comparison describes volume, without adjusting for park area, visitor capacity or timing within the year.

### Facilities

Canadian stays use the linked options in a copy of [Camping and overnight accommodations at Parks Canada](https://parks.canada.ca/voyage-travel/hebergement-accommodation), by Parks Canada. Service labels are copies of the Facilities and services sections of individual Parks Canada visitor pages. Each list links to the original page by title and includes its check date. See [Parks Canada terms](https://parks.canada.ca/termes-terms). The visitor page collector only covers matched national and marine parks with a published feature list. The accommodation collector also covers some historic sites. Links with error targets and ambiguous name matches are omitted. Selecting a service or overnight option narrows the list of available Canadian sites.

The US side reuses the [Recreation Atlas directory](https://coolcode.ca/recreationatlas/?view=us) derived from the [Recreation Information Database](https://ridb.recreation.gov/download). See its [access agreement](https://ridb.recreation.gov/access-agreement-ridb). The reviewed mapping in `scripts/us-parks.csv` identifies National Park Service recreation areas. Only exact parent area identifiers join facilities, permits and tickets. Channel Islands uses two area records. Kings Canyon and Sequoia share a directory, so listing counts must not be added across parks. Individual listings may include day-use units. Reservation flags describe directory entries. A missing entry tells us nothing about availability.

### Refresh and privacy

Run `python3 scripts/international.py` for the monthly extract, accommodation directory and US listings. Run `python3 scripts/park_services.py` for visitor facilities. Both run within `scripts/refresh.py` on the existing monthly schedule, day 6 at 14:24 UTC. No additional key is required. The collectors keep previously dated results if validation fails, including coverage loss, missing months from previously complete years, an unexpected Grand Canyon 2025 check total or a broken parent-area mapping. Individual stale service lists retain their dates. Advance the final calendar cutoff in `scripts/international.py` after confirming the agency has finalized a new year and the monthly extract reflects it. The offline build serves committed JSON snapshots. Comparison links contain the selected Canadian place, US park, year and chart scale. Text searches and facility filters run locally. The app stores no visitor queries.

## Commercial filming and national accounts

[Compare drone filming rules](https://coolcode.ca/parkvisits/money/drone-filming/). Review the three local pages and the national drone and aviation guidance when updating scripts/drones.py. Monthly phrase checks flag possible changes and outages. They cannot verify legal meaning.

[Try the filming calculator and explore Parks Canada revenue](https://coolcode.ca/parkvisits/money/). The offline build includes the example in the sitemap, links three places directly to their film schedules and links the other place profiles to the national accounts. An example URL names the site, crew size and days. No coordinates enter the calculator.

The example applies one published application fee plus a daily location charge for each day. It assumes full rates. It cannot determine permit eligibility, discounts, taxes or extra charges. The Banff permit page differs from Wapusk and Fort Rodd Hill/Fisgard Lighthouse for the 16–30 and 100+ application amounts. Use the specific site schedule and confirm with the park.

The monthly refresh runs `scripts/film_checks.py` to compare crew bands and prices with the official pages linked in `web/data/money.json`. If a page changes or is unreachable, the status in `web/data/film-checks.json` flags the dated example for review. This checks the table amounts only. Review dates, expiration, application conditions and exceptions separately. After reviewing a change, update the source, period, manual review reminder (`reviewBy`), notes and tiers (minimum crew, application cents, daily cents), run the check again, and adjust examples and tests as necessary.

Review the agency’s new unaudited financial statements each year. Use actual columns in the statement of operations and the future property lease row in note 16(b) for the March 2026 edition. Keep amounts in thousands of nominal CAD. Update both years, the forward schedule, source URLs, review date, text and tests together. Funding includes noncash transfers. Do not attribute agency totals to individual parks. Visits are recalculated from the same fiscal years in the attendance edition. Missing counts remain outside the sum. A later attendance year triggers a reminder on the finance page until its accounts are reviewed.

## Nearby visits

[Try Langley](https://coolcode.ca/parkvisits/?town=Langley%2C+BC#nearby) or [choose your own starting point](https://coolcode.ca/parkvisits/#nearby). Town presets in `web/data/towns.json` are approximate centres in decimal degrees, latitude first. Add another name and coordinate pair there and rebuild. The optional town link names an example. Entered coordinates and browser positions stay in memory and are never written into the address or sent to CoolCode. Browser location services may contact their providers. Selecting a comparison adds the site names and fiscal year to the address.

The nearby list uses points published in the [Parks Canada directory](https://parks.canada.ca/voyage-travel/recherche-tous-parks-all?wbdisable=true) under its [terms](https://parks.canada.ca/termes-terms). Each row links to a Parks Canada location and the full attendance record. Distances follow a great circle to the representative point. For combined attendance, the nearer matched point determines the distance and the label identifies the combined count. A point can lie far from a park entrance or boundary. Only matched records with at least one numeric year enter the list. The latest fiscal year can be unavailable even when earlier years have counts.

The monthly attendance refresh also updates `web/data/locations.json`. Run `python3 scripts/locations.py` to refresh just the directory. Matching requires one unique point per normalized name, with reviewed name variants and paired sites in `ALIASES`. Leave ambiguous and incomplete matches out. A failed directory check keeps the previous dated map and logs a warning. Review dropped names before accepting replacements. The offline build generates nearby history links using the same paths as the site pages.

## Sources and interpretation

Parks Canada reports visits for each April–March fiscal year. A person can visit more than once. Facilities differ in how visitors reach them and how attendance is estimated. UR means unable to report, TC means temporarily closed, and a published zero stays zero. The source gives no cause for an individual zero.

The refresh discovers English attendance CSVs in the Government of Canada catalogue, including the historical multi-year release. It preserves each place name exactly as published, verifies column labels and keeps the release URL for every year. Missing release years, unknown symbols and overlapping releases stop publication. Distinct published names have separate entries. A place absent from a release displays as unavailable. Differences require numeric values on both sides. Zeros are displayed as published, including in years where other places have unavailable figures.

[Parks Canada CSV for this year](https://open.canada.ca/data/en/dataset/1e2bd6b2-d6c7-415b-8c95-f5f6b2459759). 

## Data and maintenance

The page reports the retrieval date in UTC separately from the periods of observation. The offline build uses the last validated snapshot committed in `web/data/edition.json`. The monthly Actions workflow also supports manual runs. A failed refresh exits before replacing the published edition. All filtering runs in the browser. The page downloads the edition from CoolCode and stores no selections.

Run `python3 scripts/refresh.py` to rebuild the data from source. The collector uses the Python standard library.

Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests` and `python3 scripts/build.py`. Serve the generated `dist/` directory to preview. The Pages workflow tests desktop and mobile browser views before deployment.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [refresh.yml](.github/workflows/refresh.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/parkvisits/actions) with the published timestamps in the [target list](https://github.com/jsdyer/jsdyer.github.io/blob/main/services/refresh-watchdog/targets.json).
<!-- /schedule-reliability -->

Individual place histories link each fiscal year to its attendance file. Bars share the highest reported count for that place. Changes use consecutive fiscal years only and omit percentages when the earlier count was zero.

## Park Encounters section

[Open Park Encounters](https://coolcode.ca/parkvisits/parkencounters/) · [Source, inputs and refresh instructions](merged/parkencounters/README.md) · [Original revision](https://github.com/jsdyer/parkencounters/tree/840a72b88764c98adc4b9462cc4776e3dea31235)

Maintain this section in `merged/parkencounters/`. The host build runs its offline build before publishing both tools together. Existing URLs under `/parkencounters/` redirect to the same relative paths in the section. Keep its original counter ID, saved settings and data filenames so Park Visits can report the two sections separately and together. The archived repository holds earlier commits. This section has no scheduled collector.

```sh
(cd merged/parkencounters && node --test tests/*.test.mjs && python3 -m unittest discover -s tests && python3 scripts/build.py && python3 tests/browser_smoke.py)
python3 scripts/build.py
```
