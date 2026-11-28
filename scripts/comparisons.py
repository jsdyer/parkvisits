"""Publish a small set of regional comparisons from the same annual edition as the charts."""
from html import escape
from urllib.parse import urlencode

from result_pages import link, publish, slug, table

# Use the names exactly as published in the attendance releases. Geography follows
# Parks Canada's national park directory: https://parks.canada.ca/pn-np
PAIRS = (
    ("Alberta", "Banff National Park", "Jasper National Park"),
    ("British Columbia", "Pacific Rim National Park Reserve", "Gulf Islands National Park Reserve"),
    ("Manitoba", "Riding Mountain National Park", "Wapusk National Park"),
    ("New Brunswick", "Fundy National Park", "Kouchibouguac National Park"),
    ("Newfoundland and Labrador", "Gros Morne National Park", "Terra Nova National Park"),
    ("Nova Scotia", "Cape Breton Highlands National Park", "Kejimkujik National Park and Historic Site"),
    ("Ontario", "Bruce Peninsula National Park", "Point Pelee National Park"),
    ("Quebec", "Forillon National Park", "La Mauricie National Park"),
    ("Saskatchewan", "Grasslands National Park", "Prince Albert National Park"),
)


def publish_comparisons(stage, tool, data, visits):
    years = sorted(data["years"], reverse=True)
    records = []
    related = {}
    for province, first, second in PAIRS:
        a, b = data["sites"][first], data["sites"][second]
        recent = next((y for y in years if isinstance(a.get(y), int) and isinstance(b.get(y), int)), None)
        if recent is None:
            continue
        names = [name.split(" National Park", 1)[0] for name in (first, second)]
        title = f"{names[0]} and {names[1]} annual park visits"
        intro = (f"In {recent}, Parks Canada recorded {visits(a[recent])} visits at {names[0]} "
                 f"and {visits(b[recent])} at {names[1]} in {province}.")
        query = urlencode({"first": first, "second": second, "year": recent})
        body = "<p>" + link(tool["url"] + "?" + query, "Open this comparison in the interactive chart") + "</p>"
        if recent != years[0]:
            latest = years[0]
            body += (f"<p>The newest release is {escape(latest)}. {escape(names[0])}: "
                     f"{escape(visits(a.get(latest)))}. {escape(names[1])}: "
                     f"{escape(visits(b.get(latest)))}. The comparison above uses the latest year with two counts.</p>")
        rows = [(y, visits(a.get(y)), visits(b.get(y))) for y in years if y in a or y in b]
        body += table("Visits by fiscal year (April to March)", ["Fiscal year", *names], rows)
        body += ("<h2>Reading the figures</h2><p>A person can visit more than once. "
                 "How a park is reached and how it estimates visits can affect the totals. "
                 "The annual figures cannot tell you which summer weekend will be crowded.</p>")
        body += "<p>" + " · ".join(link(tool["url"] + "places/" + slug(site) + "/", site) for site in (first, second)) + "</p>"
        body += "<p>Source checked " + escape(data["retrieved"]) + ". " + link(data["sources"][recent], f"Parks Canada attendance for {recent}")
        if recent != years[0]:
            body += " · " + link(data["sources"][years[0]], f"Latest release ({years[0]})")
        body += " · " + link("https://parks.canada.ca/pn-np", "Find the parks on the Parks Canada map") + "</p>"
        key = slug(" and ".join(names))
        path = tool["url"] + "comparisons/" + key + "/"
        for place, other in ((first, second), (second, first)):
            related[place] = (path, f"Compare annual attendance with {other}")
        records.append((key, f"{province} — {names[0]} and {names[1]}", title, intro, body))

    urls = publish(stage, tool, "comparisons", "Compare visits to two Canadian national parks",
                   "Pick a province to compare two parks, see their latest comparable counts and explore their long-term attendance.", records)
    return urls, related
