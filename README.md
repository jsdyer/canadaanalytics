# Canada.ca Pulse

<!-- coolcode:guide -->
Start with a trend such as GNU/Linux visits. Compare the same month a year apart, then check whether the two full years tell a similar story. Open the chart to compare with total traffic, or rank changes by device, referral or location. Share a comparison link or download the monthly values. Counts describe recorded activity on Canada.ca. A visit can repeat, and the report cannot tell us why a number changed.
Try the visit clock. Pause for 29 minutes and then 31 minutes between the same two pages. See why one open tab can contribute two visits, then compare real monthly page views per visit.
Open Canada & US to compare how people reached government sites in 2025. Switch between device and software views and choose a US department.
On the chatgpt.com trend, compare 99 referring domains in autumn 2026. Switch from percentage change to visits lost to see why different domains lead the list.
<!-- /coolcode:guide -->

## Visit clock

[Compare visits and page views](https://coolcode.ca/canadaanalytics/visits-vs-page-views/). Each build divides same-month page views by positive visits, with missing values left unavailable. The passport example uses the default inactivity rule and makes no claim about individual government report settings. Recheck [Adobe’s definition](https://experienceleague.adobe.com/en/docs/analytics/components/metrics/visits) and [Canada.ca’s privacy notice](https://www.canada.ca/en/transparency/privacy.html) if the provider or definitions change. Last reviewed 6 December 2026. Keep scripts/visits.py and web/visits.js in step.

A browser-only dashboard for Employment and Social Development Canada's [Canada.ca analytics monthly report](https://open.canada.ca/data/en/dataset/477da0bc-a3f8-4054-b7be-3a27a575f413), published at <https://coolcode.ca/canadaanalytics/> when GitHub Pages deployment succeeds.

Compare published numeric series over any portion of the rolling window, inspect the exact source values for each month, or export the comparison as a CSV. An optional index uses the first positive value in range as the baseline (100) for each series. Text and mixed-type source rows are available as monthly values. The app leaves gaps for missing values. Mark service changes on the chart using annotations saved locally in your browser. A marker shows timing and does not establish causation.

The monthly charts use a solid blue line for the first measure and a dashed red line for the comparison. The values table below the chart gives the numbers for each month. Update the report colours in `web/style.css` and the corresponding SVG strokes in `web/app.js`.

## Autumn 2026 referring domains

[Where did the ChatGPT referrals go?](https://coolcode.ca/field-notes/where-did-chatgpt-referrals-go/) compares the Canada.ca counts with daily referral shares from Cloudflare Radar. The Field Note keeps both sources separate. Its permanent link lives in `scripts/autumn.py`.

[Compare the September to November declines](https://coolcode.ca/canadaanalytics/trends/chatgpt/#referrers). The dated study uses the December release of both CSVs, retrieved on December 30, 2026. It remains separate from the rolling English chart. Use the referring domain rows of the English file for the ranking. Exclude Typed/Bookmarked and compute (November − September) / September for each named row. Rank each month by counting strictly larger counts plus one. Visits can overlap across dimensions.

The French file alone has Conversational AI tools in Referrer Type. The two exports spell the language portal differently. Three named rows also differ by one visit in November. The saved CSV retains both sets of counts and labels. To reproduce, save the two November-ending reports linked on the page and run `python3 scripts/autumn.py english.csv french.csv`. Verify the diff in `web/referrals-2026.csv` and review the notes before publishing any revision. Do not reuse this dated file for another edition. The ordinary daily build only downloads the English rolling report. No new collection or storage of visitor data is involved.

## Trend pages and links

The [chatgpt.com trend](https://coolcode.ca/canadaanalytics/trends/chatgpt/) follows the published row in the top 100 referring domains. The report does not specify how the publisher handles redirects, campaign tags or missing referrers. The September–November 2026 comparison uses the current report for both this row and total visits. The build recalculates changes after revisions and omits the comparison if any of the six counts is missing.

Each build refreshes [the trend directory](https://coolcode.ca/canadaanalytics/trends/), its individual pages, the sitemap and a [JSON feed](https://coolcode.ca/canadaanalytics/data/facts.json). The feed includes dated text, exact inputs, source links, limits and chart links. The stories are selected topics, so inclusion does not depend on the direction of change. Each full-year comparison sums two adjacent 12-month windows ending in the latest month and the same month one year earlier. Any missing month suppresses that total. Only additive counts qualify. Do not sum monthly unique visitors.

Use the comparison link above the chart to preserve exact report group and label pairs, dates and index mode. For example, [compare Linux with all visits](https://coolcode.ca/canadaanalytics/?group=Operating+System+Type+-+Top+15+%C2%B7+Visits&label=GNU%2FLinux&group2=Monthly+metrics&label2=Visits&index=1#chart-title). Optional `from` and `to` parameters take YYYY-MM. Links can outlive the rolling report. The dashboard flags unavailable selections. The [change explorer](https://coolcode.ca/canadaanalytics/#changes) ranks published rows within a group. It cannot recover items omitted from a top list.

Run `python3 -m unittest discover -s tests` to check calendar windows, missing values and generated pages. With Playwright and Chromium installed, run `python3 tests/browser_design.py` after building to check mobile and desktop charts.

## Build

```sh
python3 scripts/build.py
python3 -m http.server -d dist 8080
```

Use `python3 scripts/build.py --csv /path/to/canada_ca_key_metrics_monthly_report-english.csv` to build from a saved official file. The import detects the changing month columns and packs values into `dist/data/pulse.json`, with coverage and source timestamps when supplied. GitHub Actions fetches the official source daily or on manual dispatch and publishes `dist/` to GitHub Pages. A failed build keeps the previous live snapshot.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/canadaanalytics/actions) with the [published freshness data](https://coolcode.ca/canadaanalytics/data/pulse.json).
<!-- /schedule-reliability -->

## Government traffic in 2025

[US and Canadian traffic](https://coolcode.ca/canadaanalytics/?view=international) preserves a fixed set of reporting months. Canada.ca is one portal. The US Digital Analytics Program covers participating sites, with a separate agency selector. US device and OS counts are category-level GA4 active users and can overlap. Canadian categories use all monthly visits as their denominator. The plots compare how the shares change across time. Their levels and annual channel classifications are not equivalent.

Sources are the [Canadian monthly report](https://open.canada.ca/data/en/dataset/477da0bc-a3f8-4054-b7be-3a27a575f413) under OGL Canada and [GSA Digital Analytics Program downloads](https://analytics.usa.gov/data/) saved in December 2026. We use only rows labelled January–December 2025 in the device and OS files. Some exports include an extra partial December 2024, excluded explicitly. The channel totals are the US previous-calendar-year release as supplied, including its date-boundary and filtering limitations.

To regenerate from matching reports, put the Canadian English CSV in a working folder as ca.csv. For each prefix in scripts/dap-sites.json save https://analytics.usa.gov/data/PREFIX/REPORT-previous-year.csv as us25/PREFIX_REPORT.csv with REPORT equal to devices, os and top-session-channel-group. Run `python scripts/compare.py WORK_FOLDER`, then `python -m unittest discover -s tests` and the normal build. Publisher URLs roll forward. Keep the saved aggregate edition when adding other years and retain source labels. The daily Canadian release runs independently.
