"""The December 2026 edition, kept independent of the rolling English trend."""
import csv
from html import escape
from pathlib import Path
import sys
from urllib.parse import urlencode
from statistics import median

from build import date_label, SOURCE

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / 'web' / 'referrals-2026.csv'
FR = 'https://open.canada.ca/data/dataset/477da0bc-a3f8-4054-b7be-3a27a575f413/resource/fe0154d2-6bb0-4b9d-a48f-014e6f0ff9b8/download/canada_ca_key_metrics_monthly_report-french.csv'
MONTHS = ['2026-09','2026-10','2026-11']
DOMAIN = 'Referring Domain'
DIRECT = 'Typed/Bookmarked'
AI = 'Conversational AI tools'
HEADER = ['File','Section','Label',*MONTHS]


def extract(path):
    """Use each section's own calendar. Ignore order, fail on a duplicate or gap."""
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    def columns(row):
        labels = [date_label(s) for s in row]
        if any(labels.count(m) != 1 for m in MONTHS) or max(labels) != MONTHS[-1]:
            raise ValueError('Expected the report ending November 2026')
        return [labels.index(m) for m in MONTHS]
    def values(row, cols):
        if max(cols) >= len(row) or not all(row[c].isdigit() for c in cols):
            raise ValueError('Missing or invalid visit count')
        return [int(row[c]) for c in cols]
    def group(title):
        pos, = (i for i, r in enumerate(rows) if r and r[0] == title and any(r[1:]))
        cols = columns(rows[pos-1])
        if any(rows[pos][i] not in ('Visits','Visites') for i in cols):
            raise ValueError('Expected visits')
        result = {}
        for r in rows[pos+1:]:
            if not r or not r[0]: break
            key = r[0]
            if key in result: raise ValueError('Repeated row')
            result[key] = values(r,cols)
        return result
    total, = [values(r,columns(rows[0])) for r in rows[:8] if r and r[0] in ('Visits','Visites')]
    return group(DOMAIN), group('Referrer Type'), total


def save(en, fr, output=SAVED):
    e, et, ev = extract(en)
    f, ft, fv = extract(fr)
    if (len(e)!=100 or len(f)!=100 or DIRECT not in e or ev!=fv or
        e['chatgpt.com']!=f['chatgpt.com'] or e.keys()-f.keys()!={'noslangues-ourlanguages.gc.ca'} or
        f.keys()-e.keys()!={'noslangues-ourLangues.gc.ca'}):
        raise ValueError('Check the two editions and their domain lists')
    if AI in et or AI not in ft: raise ValueError('Review the difference in AI coverage')
    data = []
    for lang,rows,totals in [('EN',e,ev),('FR',f,fv)]:
        data.extend([lang,DOMAIN,k,*rows[k]] for k in sorted(rows))
        data.append([lang,'Monthly metrics','Visits',*totals])
    data.append(['FR','Referrer Type',AI,*ft[AI]])
    with output.open('w',encoding='utf-8',newline='') as out:
        csv.writer(out,lineterminator='\n').writerows([HEADER,*data])


def pct(v):
    return (v[2]-v[0])*100/v[0]


def comparison(path=SAVED):
    with path.open(encoding='utf-8') as f:
        r=csv.reader(f)
        if next(r)!=HEADER: raise ValueError('Unexpected months')
        data=list(r)
    domains={label:list(map(int,values)) for lang,part,label,*values in data if lang=="EN" and part==DOMAIN and label!=DIRECT}
    if len(domains)!=99 or any(min(v)<0 or not v[0] for v in domains.values()):
        raise ValueError('Expected 99 complete domains with positive September visits')
    ai, = [list(map(int,r[3:])) for r in data if r[2]==AI]
    total, = [list(map(int,r[3:])) for r in data if r[0]=='EN' and r[2]=='Visits']
    gpt=domains['chatgpt.com']
    ordered=sorted(domains.items(),key=lambda item:pct(item[1]))
    if ordered[0][0]!='chatgpt.com':raise ValueError('Review the dated story')
    rank=[sum(v[i]>gpt[i] for v in domains.values())+1 for i in range(3)]
    n=len(domains)
    midpoint=median(map(pct,domains.values()))
    def row(label,v):
        query=urlencode(dict(group='Referring Domain - Top 100 · Visits',label=label,
                             group2='Monthly metrics',label2='Visits',index=1,**{'from':MONTHS[0],'to':MONTHS[2]}))
        return (f'<tr data-values="{v[0]} {v[1]} {v[2]}"><th scope="row"><a href="../../?{escape(query)}#chart-title">{escape(label)}</a></th>'
                + ''.join(f'<td>{x:,}</td>' for x in v)
                + f'<td>{v[2]-v[0]:+,}</td><td>{pct(v):+.1f}%</td></tr>')
    def strip(label,vals):
        return ('<div class="ref-series"><strong>'+label+'</strong>'+
                ''.join(f'<div><span>{m}</span> {num:,}<i aria-hidden="true" style="width:{num/max(vals)*100:.3f}%"></i></div>'
                        for m,num in zip(('Sep','Oct','Nov'),vals))+f'<b>{pct(vals):+.1f}%</b></div>')
    return f"""<section class="panel referrals" id="referrers">
    <span class="ref-dates">SEPTEMBER – NOVEMBER 2026 · CANADA.CA</span>
    <h2>Did other referrals fall as far?</h2>
    <p><strong>ChatGPT had the steepest percentage drop of {n} listed domains.</strong>
    Its rank by visits fell from {rank[0]} to {rank[1]} to {rank[2]}. The median change across the list was {midpoint:+.1f}%.</p>
    <div class="ref-strips">{strip('chatgpt.com',gpt)}{strip('All visits',total)}{strip('Conversational AI tools',ai)}</div>
    <p class="ref-note">Each row of bars uses its own peak. Change compares November with September.</p>
    <p><b>Where could those visits go?</b> <a href="https://www.canada.ca/en/transparency/privacy.html">Canada.ca uses Adobe Analytics</a>.
    <a href="https://experienceleague.adobe.com/en/docs/analytics/components/dimensions/referrer-type">Adobe explains</a>
    that ChatGPT can open a link without a browser referrer. A URL tag such as <code>utm_source=chatgpt.com</code>
    can survive while the visit appears under Typed/Bookmarked. The public files cannot tell us how often this happened.</p>
    <p>Field Notes · <a href="https://coolcode.ca/field-notes/where-did-chatgpt-referrals-go/">Where did the ChatGPT referrals go?</a>
    Compare the Canada.ca figures with daily referral trends from Cloudflare Radar.</p>
    <details class="ref-method"><summary>Why the two downloads matter</summary>
    <p>The December 2026 release gives the same chatgpt.com counts in both files. Only the French-labelled file
    includes Conversational AI tools under Referrer Type. It covers multiple services. A visit can appear in more than one category,
    so subtracting chatgpt.com cannot give a reliable count for other tools.</p>
    <p>In the English file, the Top 100 includes one Typed/Bookmarked row. We exclude it because it names no domain.
    The table ranks the other rows within this published list. The French file differs by one November visit each
    for facebook.com, justice.gc.ca and clegc-gckey.gc.ca. Row 147 reads noslangues-ourlanguages.gc.ca in English and noslangues-ourLangues.gc.ca in French.
    The download keeps both spellings. Both reports give the same ranking for chatgpt.com.</p></details>
    <div class="ref-controls" hidden>
      <label>Find a domain<input type="search" id="ref-search" placeholder="Try bing.com" autocomplete="off"></label>
      <label>Order by<select id="ref-order"><option value="percent">Largest % drop</option><option value="loss">Most visits lost</option><option value="growth">Most visits gained</option><option value="volume">September visits</option></select></label>
      <label>September visits<select id="ref-min"><option value="0">All domains</option><option value="10000">10,000+</option><option value="100000">100,000+</option><option value="500000">500,000+</option></select></label>
    </div>
    <p class="ref-note"><strong id="ref-count" role="status">{n} domains</strong> · Select a name to open the rolling chart. The table preserves the December release.</p>
    <div class="table ref-grid" tabindex="0" role="region" aria-label="Published referring domains by recorded visits">
    <table><thead><tr><th scope="col">Domain</th><th scope="col">Sep</th><th scope="col">Oct</th><th scope="col">Nov</th><th scope="col">Change</th><th scope="col">Change %</th></tr></thead>
    <tbody id="ref-rows">{''.join(row(k,v) for k,v in ordered)}</tbody></table></div>
    <p class="ref-note"><a href="../../referrals-2026.csv" download>Save both sets of counts (CSV)</a> ·
    ESDC reports retrieved December 30, 2026 · <a href="{SOURCE}">English CSV</a> · <a href="{FR}">French CSV</a>.
    The original downloads roll forward.</p></section><script defer src="../../referrals.js"></script>"""


if __name__=='__main__': save(*sys.argv[1:])
