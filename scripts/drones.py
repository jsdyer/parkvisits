"""Dated guidance. Keep the local rules readable without scripting."""
import json
from html import escape
from result_pages import link

NATIONAL = 'https://parks.canada.ca/voyage-travel/regles-rules/drones'
AVIATION = 'https://tc.canada.ca/en/aviation/drone-safety/learn-rules-you-fly-your-drone/where-fly-your-drone'
RULES = {
    'banff': ('Even a 249 g drone needs two permits for filming.',
              'Banff requires a commercial film permit and a restricted activity permit even for microdrones. A paid advertisement alone gives the crew no special eligibility. Explain how the project serves one of the park purposes below.'),
    'fort': ('Adding a drone takes a shoot outside small-scale travel media registration.',
             'A crew of up to six, including talent, may qualify for simple registration if the story promotes visits or explains Parks Canada’s work and meets every equipment, access, hours and legal condition. Add a drone and that route closes. Ask about a film permit and the required restricted activity permit.'),
    'wapusk': ('An aerial shoot needs separate review, even with a film application.',
               'Tell Wapusk what you want to film from the air, where and when. The park requests extra information or permissions for aerial work and gives directions after receiving the request. Confirm the conditions before arranging access.')
}
CASES = [
    ('holiday','My holiday video','Leave the drone at home','Ordinary recreational flights are prohibited at Parks Canada places. The rare exception is a controlled event that Parks Canada arranges or authorizes. Paying admission or calling a clip promotional does not create permission.'),
    ('film','Paid filming','Declare the drone when applying','Identify the drone in the film and photography application. Explain the park purpose and obtain specific authorization before flying. A client, a small crew and payment of a location fee do not establish eligibility.'),
    ('research','Research','Include it in the research proposal','Describe the flight in the research and collection permit application. A research project still needs specific drone authorization.'),
]
def teaser(key):
    return f'<div class="flight"><strong>Does the film fee cover a drone? No.</strong> {RULES[key][0]} <a href="drone-filming/?site={key}#examples">Check the flight rules →</a></div>'

def publish_drones(stage,tool,config):
    url='https://coolcode.ca'+tool['url']+'money/drone-filming/'
    title='Can you fly a drone with a Parks Canada film permit?'
    intro='Paying a film fee gives no permission to fly. Compare Banff’s two permits, the travel media rule at Fisgard Lighthouse and aerial filming in Wapusk.'
    tabs=''.join(f'<button type="button" data-pick="{k}">{label}</button>' for k,label,*_ in CASES)
    cases=''.join(f'<article data-case="{k}"><small>{label}</small><h3>{head}</h3><p>{body}</p></article>' for k,label,head,body in CASES)
    options=cards=''
    for key,(head,body) in RULES.items():
        site=config['sites'][key]
        label=escape(site['label'])
        options+=f'<option value="{key}">{label}</option>'
        cards+=f'''<article data-place="{key}"><small>Filming at {label}</small><h3>{head}</h3>
<p>{body}</p><p>{link(site['url'],'Official site requirements')} · {link('../?site='+key+'#film','Calculate ground filming fees')}</p></article>'''
    checks=json.loads((stage/'data/film-checks.json').read_text()).get('rules',{})
    alert='<p class="warning">A source check needs review. Confirm the rules directly with the site.</p>' if any(v!='matched' for v in checks.values()) else ''
    path=stage/'money/drone-filming'
    path.mkdir(exist_ok=True)
    (path/'index.html').write_text(f'''<!doctype html><html lang="en-CA"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Park Visits</title><meta name="description" content="{intro}">
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:title" content="{title}">
<meta property="og:description" content="{intro}"><meta property="og:type" content="article">
<link rel="icon" href="../../park.png"><link rel="stylesheet" href="../../style.css"><link rel="stylesheet" href="../money.css">
<script type="module" src="../drones.mjs"></script><script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script>
</head><body data-tool="parkvisits"><main><nav><a href="../../">← Park Visits</a><a href="../../international/">Canada vs US</a><a href="../">Film fees and revenue</a><a href="/connections/company-costs/">Try the business quiz</a></nav>
<header><img src="../../park.webp" alt="" width="480" height="480"><div><p class="eyebrow">Parks Canada · Aerial photography</p>
<h1>{title}</h1><p><strong>A film permit alone is insufficient.</strong> {intro}</p></div></header>
<section id="examples"><h2>What are you filming?</h2>{alert}
<div id="presets" role="group" aria-label="Purpose" hidden>{tabs}</div>
<div aria-live="polite">{cases}</div>
<h2>What if a film crew brings a drone?</h2>
<label hidden>Compare filming locations<select id="location">{options}</select></label>
<div class="flight" aria-live="polite">{cards}</div></section>
<section><h2>Which flights can the superintendent consider?</h2>
<p>The field unit superintendent can consider work that protects natural or cultural resources, supports public safety or law enforcement, or helps manage the site. That last category can include an educational film or promotion for the park. The location, season and impact matter for each decision.</p>
<p>Ask the site for permission and confirm you meet Transport Canada’s aviation requirements. Parks Canada warns that an unauthorized flight can carry a fine of up to $25,000.</p>
<p>{link(NATIONAL,'Parks Canada drone policy')} · {link(AVIATION,'Transport Canada flight rules')}</p></section>
<footer>Reviewed 6 December 2026. These examples cover Parks Canada places. Provincial, municipal and other parks set their own conditions. Confirm current restrictions with the site before planning a flight.</footer>
</main></body></html>''',encoding='utf-8')
    return url
