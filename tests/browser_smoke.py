"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=__import__("os").environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator("#explore").wait_for()
                page.locator("#year").select_option("2025-26")
                assert page.locator("#value1").inner_text() == "98,327"
                page.locator("#year").select_option("2024-25")
                assert page.locator("#history tbody tr").count() >= 25
                assert page.locator("#first option").count() > 100
                page.locator("#first").select_option("Ivvavik National Park")
                assert page.locator("#trend path").count() == 2
                assert page.locator(".year-bar").count() == 2
                assert "2024-25" in page.locator("#finding").inner_text()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                root = f"http://127.0.0.1:{server.server_port}/example-tool/"
                page.goto(root + "places/ivvavik-national-park/")
                href = page.locator('a[href*="?first="]').get_attribute("href")
                page.goto(root + "?" + urlsplit(href).query)
                page.locator("#explore").wait_for()
                assert page.locator("#first").input_value() == "Ivvavik National Park"
                assert "Ivvavik National Park" in page.locator("#finding").inner_text()
                assert page.locator("#year").input_value() in page.locator("#finding").inner_text()
                assert page.locator("#finding").bounding_box()["y"] < 844
                page.goto(root + "comparisons/")
                pair = page.get_by_role("link", name="Alberta — Banff and Jasper")
                page.goto(root + "comparisons/" + pair.get_attribute("href").rstrip("/").split("/")[-1] + "/")
                href = page.get_by_role("link", name="Open this comparison in the interactive chart").get_attribute("href")
                page.goto(root + "?" + urlsplit(href).query)
                page.locator("#explore").wait_for()
                assert page.locator("#first").input_value() == "Banff National Park"
                assert page.locator("#second").input_value() == "Jasper National Park"
                page.locator("#year").select_option("2023-24")
                page.reload()
                page.locator("#explore").wait_for()
                assert page.locator("#year").input_value() == "2023-24"
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, data, filters and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
