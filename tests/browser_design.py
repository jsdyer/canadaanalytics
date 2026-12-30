"""Optional Playwright check against a built report, including its generated trends."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def check_clock(page, base):
    page.goto(base)
    page.locator('a[href="./visits-vs-page-views/"]').click()
    assert page.locator('link[rel="icon"]').get_attribute("href") == "../pulse.svg"
    assert "1 visit ·" in page.inner_text("#totals")
    page.locator('[data-gap="31"]').click()
    assert "2 visits ·" in page.inner_text("#totals")
    assert "09:36" in page.inner_text("#return")
    page.locator('[data-gap="60"]').click()
    assert "10:05" in page.inner_text("#return")
    page.locator('[data-gap="29"]').click()
    assert "Visit 1" in page.inner_text("#return")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator(".jump").click()
    page.wait_for_selector("#plot path")
    assert "Page Views" in page.locator("#second option:checked").inner_text()


def check():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=Path(__file__).resolve().parents[1]/"dist"))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME"))
        for width in (320, 390, 1200):
            page = browser.new_page(viewport=dict(width=width,height=950))
            page.route("**/assets/tool-metrics.js",lambda r:r.fulfill(body="",content_type="text/javascript"))
            page.goto(base)
            page.wait_for_selector("#plot path")
            if os.getenv("CAPTURE"):
                page.screenshot(path=str(Path(os.environ["CAPTURE"])/f"pulse{width}.png"))
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            page.locator("#index").check()
            first=page.locator("#first").input_value()
            choices=page.locator("#second option").evaluate_all("opts=>opts.filter(o=>o.text.includes('Visits')).map(o=>o.value)")
            page.locator("#second").select_option(next(v for v in choices if v!=first))
            assert page.locator("#plot path").last.get_attribute("stroke-dasharray")=="8 5"
            assert page.locator("#plot path").first.get_attribute("stroke-dasharray")=="none"
            before=page.inner_text("#focus")
            page.locator("#cursor").press("Home")
            if page.inner_text("#focus")==before:
                page.locator("#cursor").press("End")
            assert page.inner_text("#focus")!=before
            page.locator("#values summary").click()
            page.locator("#table tr").first.wait_for(timeout=3000)
            assert page.locator("#table tr").count()>1
            page.goto(base+"trends/")
            page.locator("a.story").first.click()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            page.goto(base+"trends/chatgpt/")
            if page.locator("#referrers").count():
                first=page.locator("#ref-rows tr:visible th").first
                assert first.inner_text()=="chatgpt.com"
                page.select_option("#ref-order","loss")
                assert first.inner_text()=="google.com"
                page.fill("#ref-search","census.gc.ca")
                assert first.inner_text()=="census.gc.ca"
                page.select_option("#ref-min","10000")
                assert "No matches" in page.inner_text("#ref-count")
                page.fill("#ref-search","bing.com")
                assert first.inner_text()=="bing.com"
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                if os.getenv("CAPTURE"):
                    page.locator('#referrers').screenshot(path=str(Path(os.environ['CAPTURE'])/f"ref{width}.png"))
                first.locator("a").click()
                page.wait_for_selector("#plot path")
                assert "bing.com" in page.inner_text("#first option:checked")
                page.goto(base+"trends/chatgpt/")
            if page.locator("#autumn-2026").count():
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                page.locator("#autumn-2026 a").click()
                page.wait_for_selector("#plot path")
                assert "chatgpt.com" in page.inner_text("#first option:checked")
                assert page.inner_text("#second option:checked") == "Visits"
                assert int(page.input_value("#to")) - int(page.input_value("#from")) == 2
                assert not page.inner_text("#link-warning")
            check_clock(page,base)
            page.close()
        browser.close()
    server.shutdown()

if __name__=="__main__":
    check()
