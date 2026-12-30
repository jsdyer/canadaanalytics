"""Publish selected count series and reproducible comparisons alongside the dashboard."""
import json
from visits import visit_page
from autumn import comparison
from datetime import datetime
from html import escape as esc
from urllib.parse import urlencode

BASE = "https://coolcode.ca/canadaanalytics/"
OS = "Operating System Type - Top 15 · Visits"
DOMAIN = "Referring Domain - Top 100 · Visits"
REF = "Referrer Type · Visits"
DEVICE = "Device Type · Visits"
MONTH = "Monthly metrics"
# Only additive visit and event counts belong here. Unique visitors cannot be summed.
TOPICS = [
    ("linux", "GNU/Linux visits", OS, "GNU/Linux", "The report groups visits by detected operating system. A change here cannot tell us how many people installed Linux."),
    ("chatgpt", "Visits listed under chatgpt.com", DOMAIN, "chatgpt.com", "These counts come from the chatgpt.com row in the top 100 referring domains. The report does not explain how it handles redirects, campaign tags or missing referrers. The figures alone cannot tell us how often people used ChatGPT to find Canada.ca."),
    ("mobile", "Mobile visits", DEVICE, "mobile", "Compare mobile and desktop visits on the same chart. One person can use both devices."),
    ("search", "Search engine referrals", REF, "Search Engines", "These visits arrived through a search engine. Searches made inside Canada.ca have a separate measure."),
    ("social", "Social network referrals", REF, "Social Networks", "The report groups incoming visits by referral type. It cannot show how many people saw a social post."),
    ("downloads", "File downloads", MONTH, "File Download (e25)", "A visit can include several downloads. This counts recorded actions, including repeated downloads."),
    ("visits", "Total visits", MONTH, "Visits", "Someone returning to Canada.ca can contribute several visits. Try comparing visits with monthly unique visitors."),
    ("pages", "Page views", MONTH, "Page Views", "A single visit can include many page views. Compare their relative changes with visits."),
    ("site-search", "Searches on Canada.ca", MONTH, "Site Search (e50)", "This counts recorded site searches. One visit may include several searches."),
    ("media", "Video and audio plays", MONTH, "Video/Audio Play (e61)", "A play event alone cannot tell us whether someone finished watching or listening."),
    ("windows", "Windows visits", OS, "Microsoft Windows", "This is the Microsoft Windows category. The report lists mobile Windows separately."),
    ("android", "Android visits", OS, "Google Android", "Android has its own category in this report. Its visits are separate from the GNU/Linux row."),
    ("ios", "iOS visits", OS, "Apple iOS", "Compare changes in Apple iOS visits with overall traffic to put seasonal swings in context."),
    ("mac", "Macintosh visits", OS, "Apple Macintosh", "The publisher distinguishes Apple Macintosh from Apple iOS."),
    ("chrome-os", "Chrome OS visits", OS, "Chrome OS", "This category describes the operating system. The Chrome browser can also run on other systems."),
    ("netscape", "Visits labelled Netscape", "Browser Type - Top 25 · Visits", "Netscape", "An unusual browser label is a clue about classification. Automated requests and misleading browser identifiers can also produce these counts."),
]
LIMITS = ("Employment and Social Development Canada reports activity on Canada.ca. Repeat visits, automated requests, "
          "changes in tagging and classification can affect the numbers. These counts cannot establish a cause or national market share. "
          "Ranked lists cover only published rows. A missing value means unavailable, while 0 is a reported zero.")


def name(month):
    return datetime.strptime(month, "%Y-%m").strftime("%b %Y")


def earlier(month, n):
    y, m = map(int, month.split("-"))
    y, m = divmod(y*12 + m-1-n, 12)
    return f"{y:04}-{m+1:02}"


def total(values, end):
    window = [values.get(earlier(end, n)) for n in range(12)]
    return None if None in window else sum(window)


def change(a, b):
    if a is None or b is None:
        return "Comparison unavailable"
    if a == b:
        return "Unchanged"
    if a == 0:
        return "Up from zero"
    return f"{'Up' if b > a else 'Down'} {abs(b-a)/a:.1%}"


def count(v):
    return "Unavailable" if v is None else f"{v:,.0f}"


def referral_comparison(values, visits):
    """Recompute from the rolling report and retire the example when it rolls out."""
    months = ("2026-09", "2026-10", "2026-11")
    if any(series.get(m) is None for series in (values, visits) for m in months):
        return ""
    start, end = months[0], months[-1]
    query = urlencode({"group": DOMAIN, "label": "chatgpt.com", "group2": MONTH,
                       "label2": "Visits", "from": start, "to": end,
                       "index": int(values[start] > 0 and visits[start] > 0)})
    rows = "".join(f'<tr><th scope="row">{name(m)}</th><td>{count(values[m])}</td>'
                   f'<td>{count(visits[m])}</td></tr>' for m in months)
    return f"""<section class="panel" id="autumn-2026"><h2>September to November 2026</h2>
    <div class="table"><table><thead><tr><th scope="col">Month</th><th scope="col">chatgpt.com row</th>
    <th scope="col">Total Canada.ca visits</th></tr></thead><tbody>{rows}
    <tr><th scope="row">September to November</th><td>{change(values[start],values[end])}</td>
    <td>{change(visits[start],visits[end])}</td></tr></tbody></table></div>
    <p>The report gives no reason for the pattern. It cannot tell us whether referral tracking changed during these months.</p>
    <a href="../../?{esc(query)}#chart-title">Compare these three months on the chart →</a></section>"""


def spark(values):
    peak = max([1] + [v for v in values if v is not None])
    bars = []
    for i, v in enumerate(values):
        if v is not None:
            h = 58*v/peak
            bars.append(f'<rect x="{i*8}" y="{60-h:.3f}" width="6" height="{h:.3f}"/>')
    return f'<svg class="spark" viewBox="0 0 {8*len(values)} 62" aria-hidden="true">{"".join(bars)}</svg>'


def publish(stage, data):
    end = data["months"][-1]
    start = data["months"][0]
    prior = earlier(end, 12)
    months = []
    while earlier(end, len(months)) >= start:
        months.append(earlier(end, len(months)))
    rows = {(s["group"], s["label"]): dict(zip(data["months"], s["values"]))
            for s in data["series"] if s["unit"] == "number"}
    visits = rows.get((MONTH, "Visits"), {})
    feed = {k: data[k] for k in ("sourceUpdated", "built", "source", "catalog")}
    feed.update(facts=[], limits=LIMITS)
    entry = stage / "index.html"
    template = entry.read_text(encoding="utf-8")
    footer = template[template.index("<footer>"):]
    paths = [""]
    cards = []
    date = data["sourceUpdated"] or "unavailable"
    source = f"""<section class="panel"><h2>How to read the report</h2><p>{LIMITS}</p>
    <p>Source file date {esc(date)} · Snapshot built {data['built'][:10]} UTC ·
    <a href="{esc(data['catalog'])}">Official catalogue</a> · <a href="{esc(data['source'])}">Original CSV</a></p></section>"""

    def page(path, title, desc, body):
        paths.append(path)
        root = "../" * path.count("/")
        out = stage / path
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · Canada.ca Pulse</title>
<meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE+path}">
<meta property="og:title" content="{esc(title)} · Canada.ca Pulse"><meta property="og:description" content="{esc(desc)}">
<link rel="icon" type="image/svg+xml" href="{root}pulse.svg">
<meta property="og:url" content="{BASE+path}"><link rel="stylesheet" href="{root}style.css">
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head><body>
<header class="hero"><div class="wrap"><nav class="mast"><a href="{root}">Canada.ca Pulse</a>
<a href="{root}trends/">All trends</a><a href="{root}#changes">Explore changes</a></nav>
<div class="intro"><p class="kicker"><img class="pulse-mark" alt="" width="42" height="42" src="{root}pulse.svg">CANADA.CA TRAFFIC · {name(start)} – {name(end)}</p>
<h1>{esc(title)}</h1><p>{esc(desc)}</p></div></div></header>
<main class="wrap stories">{body}{source}</main>{footer}""", encoding="utf-8")

    visit_page(page, months, rows)
    for slug, title, group, label, note in TOPICS:
        values = rows.get((group, label), {})
        a, b = values.get(prior), values.get(end)
        if not any(v is not None for v in values.values()):
            continue
        text = f"{title} on Canada.ca were unavailable in {name(end)}."
        if b is not None:
            text = f"{title} on Canada.ca totalled {count(b)} in {name(end)}."
            if a is not None:
                text = (f"{title} on Canada.ca totalled {count(b)} in {name(end)}, "
                        f"{change(a,b).lower()} compared with {count(a)} in {name(prior)}.")
        ta, tb = total(values, prior), total(values, end)
        path = f"trends/{slug}/"
        other = {"mobile": (DEVICE, "desktop"), "visits": (MONTH, "Unique Visitors")}.get(slug, (MONTH, "Visits"))
        query = dict(group=group, label=label, **{"from": prior if prior in data["months"] else start, "to": end})
        if other in rows:
            query.update(group2=other[0], label2=other[1], index=int(slug != "mobile"))
        chart = "?" + urlencode(query) + "#chart-title"
        feed["facts"].append(dict(slug=slug, title=title, url=BASE+path, text=text, group=group, label=label,
                                  month=end, previousMonth=prior, value=b, previousValue=a,
                                  trailing12=tb, previous12=ta, chart=BASE+chart))
        graph = spark([values.get(m) for m in reversed(months)])
        cards.append(f"""<a class="panel story" href="trends/{slug}/"><h3>{title} ↗</h3>
        <strong>{change(a,b)}</strong><span>{count(a)} → {count(b)}</span>{graph}</a>""")
        peak = max(v for v in values.values() if v is not None)
        high = next(m for m in months if values.get(m) == peak)
        context = ""
        if group.endswith("· Visits") and all(visits.get(m) and values.get(m) is not None for m in (prior,end)):
            context = f"""<p>For every 100 total visits, this category accounted for {100*a/visits[prior]:.2f} in {name(prior)}
            and {100*b/visits[end]:.2f} in {name(end)}. Total visits went from {count(visits[prior])} to {count(visits[end])}
            ({change(visits[prior],visits[end]).lower()}). Categories can overlap.</p>"""
        table = "".join(f"<tr><th scope='row'>{name(m)}</th><td>{count(values.get(m))}</td><td>{change(values.get(earlier(m,12)),values.get(m))}</td></tr>" for m in months)
        study = comparison() if slug == 'chatgpt' else ''
        page(path,title,text,f"""{study}<section class="panel"><h2>What the numbers count</h2><p>{note}</p>{context}
        <p><a href="../../visits-vs-page-views/">When does a second visit start? Try the visit clock.</a></p>
        <a class="jump" href="../../{esc(chart)}">Explore the interactive chart →</a></section>
        {referral_comparison(values, visits) if slug == "chatgpt" else ""}
        <section class="panel"><h2>Does the change hold over a full year?</h2>
        <p>{name(earlier(prior,11))} – {name(prior)} &nbsp; <b>{count(ta)}</b></p>
        <p>{name(earlier(end,11))} – {name(end)} &nbsp; <b>{count(tb)}</b></p>
        <strong>{change(ta,tb)}</strong>. Each total needs all 12 monthly counts.</section>
        <section class="panel"><h2>Every month in the report</h2><p>The highest reported count was {count(peak)}, most recently in {name(high)}.</p>
        {graph}<div class="axis"><span>{name(start)}</span><span>{name(end)}</span></div>
        <p>Each bar starts at zero. A blank position can mean zero or a missing month. Check the table for exact values.</p>
        <p>Report row · {esc(group)} / {esc(label)}</p><div class="table"><table><thead><tr><th>Month</th><th>Count</th><th>Vs same month a year earlier</th></tr></thead><tbody>{table}</tbody></table></div></section>""")
    hint = f"Compare {name(prior)} with {name(end)}. Each mini chart shows {name(start)} to {name(end)} on its own scale."
    def grid(items):
        return '<div class="stories-grid">' + ''.join(items) + '</div>'
    page("trends/", "What changed on Canada.ca?", hint,
         grid(cards).replace('href="trends/', 'href="./') + '<p><a href="../visits-vs-page-views/">Compare visits, unique visitors and page views</a></p><p><a href="../#changes">Explore every published numeric group →</a></p>')
    highlights = f"""<section class="highlights"><h2>What changed on Canada.ca?</h2><p>{hint}</p>{grid(cards[:3])}
    <p><a href="./visits-vs-page-views/">One person, three pages. How many visits? Try the visit clock →</a></p>
    <nav><a href="./trends/">Browse all trend stories →</a> &nbsp; <a href="#changes">Find the biggest changes ↓</a> &nbsp; <a href="#chart-title">Compare two measures ↓</a></nav></section>"""
    entry.write_text(template.replace("<!-- highlights -->", highlights), encoding="utf-8")
    (stage / "data/facts.json").write_text(json.dumps(feed, ensure_ascii=False), encoding="utf-8")
    urls = "".join(f"<url><loc>{BASE+p}</loc></url>" for p in paths)
    (stage / "sitemap.xml").write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
