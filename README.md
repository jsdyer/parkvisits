# Park Visits

Compare annual attendance at national parks, marine parks and historic sites across Canada. [Open the tool](https://coolcode.ca/parkvisits/).

<!-- coolcode:guide -->
Choose a town such as Langley or Halifax, enter coordinates or allow a one-time device location lookup. The nearest matched sites show the latest fiscal year, including reporting gaps. Open an attendance history or set either side of the comparison chart. Distances use published map points and can differ substantially from travel distances. Annual counts include repeat visits. Explore what a film crew pays at three sites and compare agency-wide revenue, property leases and government funding with visits. Check how adding a drone changes the permits a film crew needs.
<!-- /coolcode:guide -->

[Browse annual attendance by park and historic site](https://coolcode.ca/parkvisits/places/). The offline Pages build writes a dated HTML result for each qualifying record and lists it in the project sitemap. New records are published with the next successful data build.

[Browse regional park pairs](https://coolcode.ca/parkvisits/comparisons/). These nine curated pairs rebuild from the same edition. Each comparison uses the most recent fiscal year with numeric counts for both parks and identifies newer reporting gaps. Site locations follow the [Parks Canada directory](https://parks.canada.ca/pn-np).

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

Public GitHub repositories can have scheduled workflows disabled after 60 days of inactivity. A separate weekly [schedule guard](.github/workflows/schedule-guard.yml) calls GitHub's enable-workflow API for an explicit list of refresh workflows and itself. It can restore workflows disabled for inactivity, preserves manually disabled workflows, and runs independently of collection failures.

This is an interim mitigation, not a scheduling guarantee: GitHub does not document active-workflow renewal as a permanent exemption, and scheduled runs can be delayed or dropped. A scheduler on our own Linux server is the planned independent trigger. The guard does not collect data, create dummy commits, or change source/check timestamps; successful collection and published data freshness still need monitoring.
<!-- /schedule-reliability -->

Individual place histories link each fiscal year to its attendance file. Bars share the highest reported count for that place. Changes use consecutive fiscal years only and omit percentages when the earlier count was zero.
