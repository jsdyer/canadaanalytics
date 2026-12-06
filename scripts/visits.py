"""An illustrative visit clock beside the published monthly aggregates."""
from datetime import datetime
from urllib.parse import urlencode
from html import escape


def visit_page(page, months, rows):
    def number(value):
        return "Unavailable" if value is None else f"{value:,.0f}"

    records = []
    lead = "The latest month lacks a usable pair of visit and page view counts."
    for month in months:
        visitors, visits, views = (rows.get(("Monthly metrics", label), {}).get(month)
                                   for label in ("Unique Visitors", "Visits", "Page Views"))
        date = datetime.strptime(month, "%Y-%m").strftime("%B %Y")
        ratio = "Unavailable"
        if visits and visits > 0 and views is not None and views >= 0:
            ratio = f"{views / visits:.2f}"
            if month == months[0]:
                lead = (f"In {date}, Canada.ca recorded <strong>{number(views)} page views</strong> across "
                        f"<strong>{number(visits)} visits</strong>. That averages <strong>{ratio} views per visit</strong>.")
        records.append(f'<tr><th scope="row">{date}</th><td>{number(visitors)}</td><td>{number(visits)}</td>'
                       f'<td>{number(views)}</td><td>{ratio}</td></tr>')
    chart = escape(urlencode(dict(group="Monthly metrics", label="Visits", group2="Monthly metrics", label2="Page Views")))
    page("visits-vs-page-views/", "How does Canada.ca count visits and page views?",
         "One person can open three pages and count as two visits. Change the pause between clicks, then compare real monthly visits, page views and unique visitors.",
         f"""<section class="panel clock"><h2>Leave a passport page open</h2>
<p>Imagine opening a passport page at 9:00, reading the fee page at 9:05, then coming back for the application. You keep the same tab and browser identifier. Only these three page loads register.</p>
<div id="pauses" hidden><p>How long do you pause after reading the fees?</p>
<button data-gap="5">5 minutes</button> <button data-gap="29" aria-pressed="true">29 minutes</button>
<button data-gap="31">31 minutes</button> <button data-gap="60">1 hour</button></div>
<div id="journey" role="status" aria-atomic="true">
<ol class="stops"><li><b>09:00 · Passport</b>Visit 1</li><li><b>09:05 · Fees</b>Visit 1</li>
<li id="return"><b>09:34 · Application</b>Visit 1</li></ol>
<strong id="totals">1 visitor identifier · 1 visit · 3 page views</strong>
<p id="reason">The 29-minute pause keeps all three views together, even though 34 minutes have passed since the first page.</p></div>
<p>Try 31 minutes. The next page starts a second visit because the gap since the last recorded action exceeds 30 minutes. Leaving the tab open makes no difference.</p>
<p>This example uses Adobe Analytics’ default inactivity rule. Canada.ca identifies Adobe as its analytics provider. Settings can vary, and the monthly report does not reveal individual sessions or the timeout in each implementation. An intervening tracked action could restart the clock.</p></section>
<section class="panel"><h2>How many pages do visitors open on Canada.ca?</h2><p>{lead}</p>
<p>Divide monthly page views by visits to get the average. A reload can add a page view. A return visit can add another visit under the same identifier. Someone using two browsers can appear under two identifiers. Monthly unique visitor counts can overlap, so adding them across months overcounts distinct identifiers whenever any return.</p>
<a class="jump" href="../?{chart}#chart-title">Chart visits alongside page views →</a>
<div class="table" role="region" tabindex="0" aria-label="Monthly traffic figures"><table>
<caption>Canada.ca monthly metrics, newest first</caption>
<thead><tr><th scope="col">Month</th><th scope="col">Unique visitors</th><th scope="col">Visits</th><th scope="col">Page views</th><th scope="col">Views per visit</th></tr></thead>
<tbody>{''.join(records)}</tbody></table></div></section>
<section class="panel"><h2>Where does the clock rule come from?</h2><p>See <a href="https://www.canada.ca/en/transparency/privacy.html">Canada.ca’s privacy notice</a> and Adobe’s <a href="https://experienceleague.adobe.com/en/docs/analytics/components/metrics/visits">definition of a visit</a>, reviewed 6 December 2026. Adobe also describes other ways visits can end. The passport example is fictional and runs in your browser. The totals above come from the public report below.</p></section>
<script type="module" src="../visits.js"></script>""")
