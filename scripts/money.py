"""Render an indexable film permit calculator and matched-year national accounts."""
from drones import teaser
from datetime import date
from html import escape as h
import json
from result_pages import link, slug

TITLE = 'Parks Canada revenue and commercial filming fees'
INTRO = ('What does a film crew pay to shoot in Banff, Wapusk or at a historic lighthouse? '
         'Compare permit costs, park attendance, entrance revenue, leases and federal funding.')


def money(cents):
    return f'${cents/100:,.2f}'


def millions(thousands):
    return f'${thousands/1000:,.3f}M'


def site_card(key,site,checks):
    tiers = site['tiers']
    if [r[0] for r in tiers] != [1,7,16,31,100] or any(type(n)!=int or n<=0 for row in tiers for n in row):
        raise ValueError('Review crew bands and amounts')
    rows = []
    for i,(start,app,daily) in enumerate(tiers):
        band = f'{start}–{tiers[i+1][0]-1}' if i+1<len(tiers) else f'{start}+'
        rows.append(f'<tr data-min="{start}" data-app="{app}" data-daily="{daily}"><th scope="row">{band}</th>'
                    f'<td>{money(app)}</td><td>{money(daily)}</td></tr>')
    matched = checks['status'].get(key)=='matched'
    review_due = checks['checked'] >= site['reviewBy']
    status = (f"Crew bands and listed amounts matched on {checks['checked']}." if matched else
              f"Review needed. The schedule could not be matched on {checks['checked']}. These are saved examples.")
    if review_due:
        status += " The next manual review is due. Treat these amounts as historical examples."
    return f'''<article data-site="{key}">
<h3>{h(site['label'])}</h3>
{teaser(key)}
<p>{link(site['url'],'Parks Canada filming rules and rates')} · {h(site['period'])}</p>
<p class="{'small' if matched and not review_due else 'warning'}">{h(status)} {h(site['note'])}</p>
<table><caption>Published charges in Canadian dollars</caption>
<thead><tr><th scope="col">People</th><th scope="col">Application</th><th scope="col">Each day</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>{link('../places/'+slug(site['place'])+'/','Explore attendance at this site →')}</p></article>'''


def paired(label,old,new,show):
    scale = max(1,old,new)
    return (f'<tr><th scope="row">{h(label)}</th>'+''.join(
        f'<td>{show(n)}<span class="rail" aria-hidden="true"><i style="width:{100*n/scale:.3f}%"></i></span></td>'
        for n in (old,new))+'</tr>')


def accounts(config,edition):
    years = list(config['accountsThousands'])
    if years!=['2024-25','2025-26']:
        raise ValueError('Review years, lease periods and explanatory copy')
    counts,notes = [],[]
    for y in years:
        values=[hist[y] for hist in edition['sites'].values() if y in hist]
        numeric=[v for v in values if type(v)==int]
        counts.append(sum(numeric))
        notes.append(link(edition['sources'][y],y+' attendance CSV')+f' ({len(numeric)} of {len(values)} rows numeric)')
    a,b=config['accountsThousands'].values()
    rows=[paired('Reported visits',*counts,lambda n:f'{n:,}')]
    for key,label in [('entry','Entrance fees'),('rent','Rentals and concessions'),('recreation','Recreational fees'),
                      ('revenue','All revenue'),('expenses','All expenses'),('funding','Government funding and transfers'),
                      ('cash','Net federal cash within funding')]:
        rows.append(paired(label,a[key],b[key],millions))
    lease=config['leaseThousands']
    if sum(lease.values())!=726229:
        raise ValueError('Verify Note 16(b) lease total and update the example')
    future=''.join(f'<tr><th scope="row">{h(y)}</th><td>{millions(value)}</td></tr>' for y,value in lease.items())
    stale='<p class="warning">A newer attendance year is available. The accounts below still cover the stated years.</p>' if edition['end']>years[-1] else ''
    return f'''<section id="revenue">
<p class="eyebrow">Across Parks Canada · April to March</p>
<h2>How much money does Parks Canada bring in?</h2>
<p>Parks Canada reported <strong>{millions(b['revenue'])} in revenue</strong> for 2025–26. Entrance fees accounted for {millions(b['entry'])} and rentals and concessions for {millions(b['rent'])}. The agency also reported ${b['expenses']/1000000:,.3f} billion in expenses and ${b['funding']/1000000:,.3f} billion in government funding and transfers. These are national figures. Individual park earnings cannot be inferred from visitor counts.</p>
{stale}
<p>Recorded visits rose by {counts[1]-counts[0]:,} while entrance revenue fell by {millions(a['entry']-b['entry'])}. During parts of that year the {link(config['context'],'Canada Strong Pass')} offered free admission and discounted camping. A repeat visit counts again, and some sites have no numeric count.</p>
<table class="accounts"><caption>Each row has its own scale from zero to the larger value. M means millions of Canadian dollars.</caption>
<thead><tr><th scope="col">Measure</th><th scope="col">2024–25</th><th scope="col">2025–26</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>The three fee categories are part of total revenue. In 2025–26, expenses less revenue came to {millions(b['expenses']-b['revenue'])} before government funding and transfers. That funding includes net cash, services provided by other departments and accounting adjustments. Adding the cash row again would double count it.</p>
<p class="small">Source · {link(config['statement'],'Parks Canada’s unaudited 2025–26 financial statements')}, actual columns in the statement of operations. Figures are in nominal dollars. Visits sum numeric rows in each published file, including zeros. {' · '.join(notes)}.</p>
<h2>How much future lease revenue is already under contract?</h2>
<p>At 31 March 2026, Parks Canada reported <strong>{millions(sum(lease.values()))}</strong> in estimated future property lease revenue under existing arrangements. Most of it falls in the combined 2032 and later period. The statement groups properties together and gives no individual tenant bills.</p>
<details><summary>See when the lease revenue is expected</summary><table><caption>Future contractual rights at 31 March 2026</caption>
<thead><tr><th scope="col">Fiscal year ending in March</th><th scope="col">Property leases</th></tr></thead>
<tbody>{future}</tbody></table></details>
<p class="small">{link(config['statement'],'Financial statements, note 16(b)')} · These estimates span multiple years and sit outside the annual revenue comparison above.</p></section>'''


def publish_money(stage,tool,data,config):
    checks=json.loads((stage/'data/film-checks.json').read_text())
    reviewed=date.fromisoformat(config['reviewed'])
    date.fromisoformat(checks['checked'])
    sites=config['sites']
    for site in sites.values():
        if not (stage/'places'/slug(site['place'])/'index.html').exists():
            raise ValueError('Check film location attendance link')
    cards=''.join(site_card(key,site,checks) for key,site in sites.items())
    options=''.join(f'<option value="{key}">{h(site["label"])}</option>' for key,site in sites.items())
    url='https://coolcode.ca'+tool['url']+'money/'
    html=f'''<!doctype html><html lang="en-CA"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} | Park Visits</title><meta name="description" content="{INTRO}">
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{INTRO}"><meta property="og:type" content="website">
<link rel="icon" href="../park.png"><link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="./money.css">
<script type="module" src="./money.mjs"></script><script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script>
</head><body data-tool="parkvisits"><main>
<nav><a href="../">← Park Visits</a><a href="../international/">Canada vs US</a><a href="#film">Film permits</a><a href="#revenue">Revenue and funding</a><a href="../places/">Park attendance</a></nav>
<header><img src="../park.webp" alt="" width="480" height="480"><div><p class="eyebrow">Park Visits · Canadian dollars</p>
<h1>What do companies pay to film in a national park?</h1>
<p>One more person can change the fee for every day of a shoot. At Fort Rodd Hill and Fisgard Lighthouse, a three-day example jumps from $1,945 to $3,978.25 when the seventh person joins.</p></div></header>
<section id="film"><h2>Price a commercial shoot</h2>
<p>For one project, add one application charge to the location charge for each billable day. These examples assume the full listed permit rates. Discounts, extra charges and local approval rules vary. Check with the site before budgeting.</p>
<div id="calculator" hidden>
<div class="inputs"><label>Filming location<select id="site">{options}</select></label>
<label>Crew size<input type="number" id="crew" min="1" max="10000" value="6"></label>
<label>Billable days<input type="number" id="days" min="1" max="365" value="3"></label></div>
<div id="presets" aria-label="Crew examples" role="group">{''.join(f'<button type="button" data-crew="{n}">{n} people</button>' for n in [6,7,30,31,100])}</div>
<div id="bill" aria-live="polite" aria-atomic="true"></div>
<a id="share">Link to this example</a></div>
<noscript>Use the tables below to add the application fee and daily charges. Enable JavaScript to try different crews and durations.</noscript>
{cards}</section>
{accounts(config,data)}
<footer>Financial figures and permit examples reviewed {reviewed.isoformat()}. Shared links include the site, crew and days. Calculations run in your browser.
<a href="../">Compare park visits</a> <a href="https://coolcode.ca/report/?tool=parkvisits" referrerpolicy="no-referrer">Report an issue</a></footer>
</main></body></html>'''
    (stage/'money/index.html').write_text(html,encoding='utf-8')
    return url
