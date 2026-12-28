"""Build a fiscal-year attendance history for each Parks Canada place."""
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode
from drones import publish_drones
from money import publish_money
from comparisons import publish_comparisons
from result_pages import link, publish, slug, write_sitemap

STATUS = {"UR": "Unable to report", "TC": "Temporarily closed", "Blank": "Blank in source"}


def visits(value):
    return f"{value:,}" if isinstance(value, int) else STATUS.get(value, "No entry")


def attendance(history, years, sources):
    numeric = [y for y in years if isinstance(history.get(y), int)]
    peak = max(history[y] for y in numeric)
    peaks = ", ".join(y for y in numeric if history[y] == peak)
    rows = []
    for year in years:
        if year not in history:
            continue
        count = history[year]
        mark = ""
        if isinstance(count, int):
            width = count * 100 / peak if peak else 0
            mark = f'<span class="visit-track" aria-hidden="true"><i style="width:{width:.4f}%"></i></span>'
        source = link(sources[year], year) if year in sources else escape(year)
        rows.append(f'<tr><th scope="row">{source}</th><td>{visits(count)}{mark}</td></tr>')
    return (f'<h2 id="history">Annual visits</h2><p>Highest attendance in the {len(numeric)} fiscal {"years" if len(numeric) != 1 else "year"} with reported counts '
            f'· <strong>{visits(peak)}</strong> in {escape(peaks)}.</p>'
            '<p>Each bar starts at zero. Follow a fiscal year to its Parks Canada file. '
            'Years without a count have no bar.</p><table class="visits"><caption>Attendance by April–March fiscal year</caption>'
            '<thead><tr><th scope="col">Fiscal year</th><th scope="col">Recorded visits</th></tr></thead>'
            '<tbody>' + ''.join(rows) + '</tbody></table>')


def change(current, previous, year):
    delta = current - previous
    if not delta:
        return f" That matches {year}."
    percent = f" ({abs(delta) / previous:.1%})" if previous else ""
    return f" That was {abs(delta):,} {'more' if delta > 0 else 'fewer'} visits{percent} than in {year}."


def reservation_links(sites):
    """Only reviewed, single-site matches, including differences in official labels."""
    names = json.loads(Path(__file__).with_name("park-links.json").read_text())
    by_slug = {key: "/campcalendar/booking-dates/#" + urlencode({"park": name})
               for name, key in names.items()}
    return {name: by_slug[slug(name)] for name in sites if slug(name) in by_slug}


def publish_profiles(stage, tool, bookings):
    data = json.loads((stage / "data/edition.json").read_text())
    years = sorted(data["years"], reverse=True)
    pair_urls, comparisons = publish_comparisons(stage, tool, data, visits)
    config = json.loads((stage / "data/money.json").read_text())
    film_sites = {v["place"]: k for k,v in config["sites"].items()}
    records = []
    for place, history in data["sites"].items():
        numeric = [y for y in years if isinstance(history.get(y), int)]
        if not numeric:
            continue
        year = numeric[0]
        title = f"{place} visitor statistics"
        intro = f"Parks Canada recorded {visits(history[year])} visits to {place} in fiscal {year}."
        if year != years[0]:
            intro += f" The entry for {years[0]} reads “{visits(history.get(years[0]))}”."
        previous = years.index(year) + 1

        if previous < len(years) and isinstance(history.get(years[previous]), int):
            prior = years[previous]
            intro += change(history[year], history[prior], prior)
        query = urlencode({"first": place, "year": year})
        body = '<p class="compare-place">' + link(tool["url"] + "?" + query, "Compare this place with another park or historic site") + '</p>'
        if place in bookings:
            body += '<p class="booking">' + link(bookings[place], 'Check reservation dates in Camp Calendar') + '</p>'
        body += '<p>' + link('../../international/?ca=' + slug(place) + '&year=' + year,
                              'Compare visits with a US national park') + '</p>'
        if place in film_sites:
            body += '<p>' + link('../../money/?site=' + film_sites[place] + '#film', 'What would a commercial film crew pay here?') + '</p>'
        else:
            body += '<p>' + link('../../money/#revenue', 'Compare visits, revenue and funding across Parks Canada') + '</p>'
        body += attendance(history, years, data["sources"])
        body += (f'<h2>Source and coverage</h2><p>Retrieved {escape(data["retrieved"])}. '
                 'Each visit counts separately, including repeat visits. A published zero is retained. '
                 'Parks Canada uses different attendance measures across places.</p><p>'
                 + link(data["sources"][year], f"Parks Canada attendance file for {year}") + '</p>')
        if place in comparisons:
            body += "<p>" + link(*comparisons[place]) + "</p>"
        if "Halifax Citadel" in place:
            body += '<p>' + link('/halifaxtimelens/', 'Explore historical aerial photographs of Halifax') + '</p>'
        if "Fort Langley" in place:
            body += '<p>' + link('/bcplacenames/', 'Look up the origins of British Columbia place names') + '</p>'
        records.append((slug(place), place, title, intro, body))
    place_urls = publish(stage, tool, "places", "Parks Canada attendance by park and historic site",
            "Choose a place to see annual visitor counts, reporting gaps and the original Parks Canada release.", records,
            related=(tool["url"] + "comparisons/", "Browse park pairs by province"))
    write_sitemap(stage, place_urls + pair_urls + [
        "https://coolcode.ca/parkvisits/international/",
        publish_money(stage, tool, data, config),
        publish_drones(stage, tool, config),
    ])
