import functools, os, threading, tempfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def activity(page):
    click = page.click
    text = page.inner_text
    assert "2,020" in text("#bars")
    click("[data-mode=hours]")
    assert "2,654" in text("#bars") and "Grizzly Bear" in text("#winner")
    page.fill("#filter", "fox")
    click("#rank button")
    click("#play")
    click("#choices button:first-child")
    assert text("#answer")


def challenge(page):
    url = page.url.split("#")[0] + "#a=Beaver&b=Wolf&year=2024&mode=hours&quiz=1"
    page.goto(url)
    page.wait_for_selector("#choices button")
    assert not page.is_visible("#comparison") and not page.is_visible("#records")
    assert page.inner_text("#choices button:first-child") == "Beaver"
    page.locator("#choices button:first-child").press("Enter")
    assert "1 correct" in page.inner_text("#score")
    assert "178 staff hours" in page.inner_text("#winner")
    assert "Wolf" in page.inner_text("#twist")
    assert "Row 24" in page.inner_text("#records")
    assert "Row 372" in page.inner_text("#records")
    assert page.url == url.split("&quiz")[0]
    assert "hours-of-staff" in page.locator("#records a").nth(1).get_attribute("href")
    for number in range(2, 6):
        page.click("#next")
        assert f"Round {number} of 5" in page.inner_text("#score")
        page.click("#choices button:last-child")
    page.click("#next")
    assert "Round 1 of 5 · 0 correct" in page.inner_text("#score")
    page.click("#exit")
    page.click("#shuffle")
    assert page.is_visible("#twist")
    assert page.locator("#trail button").count() == 15
    page.click("#trail button:first-child")
    assert page.input_value("#year") == "2010"
    page.click("#nextYear")
    assert "2011" in page.inner_text("#evidence-title")
    page.select_option("#a", "American Coot")
    page.select_option("#b", "Bluefin tuna")
    assert "Missing data" in page.inner_text("#winner")
    assert not page.is_visible("#challenge")
    assert "Row 49" in page.inner_text("#records")


def check():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT / "dist"))
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    output = ROOT / "browser-checks"
    output.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or None, args=["--no-sandbox"]
        )
        for w in [390, 360, 1280, 320]:
            page = browser.new_page(
                viewport={"width": w, "height": 900}, reduced_motion="reduce"
            )
            page.set_default_timeout(7000)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route(
                "**/assets/*.js",
                lambda route: route.fulfill(content_type="text/javascript", body=""),
            )
            page.goto("http://127.0.0.1:%s/" % server.server_port)
            page.wait_for_selector("#workspace", state="visible")

            def inspect():
                assert not errors, errors
                measured = page.evaluate("document.documentElement.scrollWidth")
                assert measured <= w + 1, (
                    measured,
                    w,
                    page.evaluate(
                        '[...document.querySelectorAll("*")].filter(x=>x.getBoundingClientRect().right>innerWidth+2).map(n=>n.tagName+"#"+n.id).slice(0,10)'
                    ),
                )

            inspect()
            page.screenshot(path=output / (str(w) + ".png"), full_page=True)
            activity(page)
            inspect()
            original = page.url
            page.reload()
            page.wait_for_selector("#workspace")
            assert page.url == original, (original, page.url)
            page.locator("#source-link").click()
            assert page.url == original
            inspect()
            # A new selection in the same tab must replace the displayed comparison.
            import json

            preset = json.loads((ROOT / "scripts/edition.json").read_text())["presets"][
                1
            ][1]
            if original.split("#")[-1] != preset:
                with page.expect_request("**/series.json"):
                    page.evaluate("(p) => { location.hash = p }", preset)
                page.wait_for_selector("#workspace")
                assert not errors
            challenge(page)
            inspect()
            page.close()
        browser.close()
    server.shutdown()
    print("Browser checks passed")


if __name__ == "__main__":
    check()
