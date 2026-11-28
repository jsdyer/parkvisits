"""Build a fiscal-year attendance history for each Parks Canada place."""
from html import escape
import json
from urllib.parse import urlencode
from comparisons import publish_comparisons
from result_pages import link, publish, slug, table, write_sitemap

STATUS = {"UR": "Unable to report", "TC": "Temporarily closed", "Blank": "Blank in source"}


def visits(value):
    return f"{value:,}" if isinstance(value, int) else STATUS.get(value, "No entry")


def publish_profiles(stage, tool):
    data = json.loads((stage / "data/edition.json").read_text())
    years = sorted(data["years"], reverse=True)
    pair_urls, comparisons = publish_comparisons(stage, tool, data, visits)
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
        comparison = ""
        if previous < len(years) and isinstance(history.get(years[previous]), int):
            prior = years[previous]
            comparison = f'<p>The preceding fiscal year, {prior}, had {visits(history[prior])} visits.</p>'
        rows = [(y, visits(history.get(y))) for y in years if y in history]
        body = comparison + table("Attendance by April–March fiscal year", ["Fiscal year", "Recorded visits"], rows)
        query = urlencode({"first": place, "year": year})
        body += '<p>' + link(tool["url"] + "?" + query, "Compare this place with another park or historic site") + '</p>'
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
    write_sitemap(stage, place_urls + pair_urls)
