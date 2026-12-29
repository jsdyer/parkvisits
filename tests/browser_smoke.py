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
                root = f"http://127.0.0.1:{server.server_port}/example-tool/"
                page.set_viewport_size({"width":320,"height":730})
                page.goto(root)
                assert page.get_attribute('#wildlife-quiz','href') == '/parkvisits/parkencounters/#a=Beaver&b=Wolf&year=2024&mode=hours&quiz=1'
                page.locator("#photo-years button").first.wait_for()
                assert "One visit apart" in page.inner_text("#photo-title")
                assert page.locator("#photo-count-a").text_content() == "24,249"
                assert page.locator("#photo-count-b").text_content() == "24,248"
                assert page.locator("#photo-years button").count() == 3
                assert page.locator("#photo-years").bounding_box()["y"] < 430
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.locator("#photo-years button").first.click()
                assert "3,389" in page.inner_text("#photo-verdict")
                assert "2012–13" in page.inner_text("#photo-title")
                assert page.url == root+"#photo=atlantic&view=answer"
                page.reload()
                page.locator("#photo-replay").wait_for()
                assert "Grand-Pré" in page.inner_text("#photo-verdict")
                assert page.locator("#photo-source").get_attribute("href").startswith("https://")
                page.click("#photo-replay")
                assert "2011–12" in page.inner_text("#photo-title")
                page.click("#photo-replay")
                page.locator("#photo-years button").last.click()
                assert "3,041" in page.inner_text("#photo-title")
                assert page.url.endswith("&year=2013-14")
                page.click("#photo-reset")
                assert page.url == root+"#photo=atlantic&view=play"
                page.locator("#photo-years button").nth(1).press("Enter")
                assert "Correct!" in page.inner_text("#photo-verdict")
                page.click("#photo-next")
                assert page.url == root+"#photo=ships&view=play"
                page.locator("#photo-years button").first.click()
                assert "2017–18" in page.inner_text("#photo-title")
                page.select_option("#photo-pair", "canal")
                page.locator("#photo-years button").last.click()
                assert "2015–16" in page.inner_text("#photo-title")
                assert "Correct!" in page.inner_text("#photo-verdict")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.goto(root+"#photo=atlantic&view=answer")
                page.wait_for_function("document.getElementById('photo-title').textContent.includes('2012–13')")
                page.click("#photo-open")
                page.locator("#explore").wait_for()
                assert not page.is_visible("#photo")
                assert "Grand-Pré" in page.input_value("#first")
                assert page.input_value("#year") == "2012-13"
                assert "24,249" in page.inner_text("#value1")
                assert "one more visit than" in page.inner_text("#finding")
                assert abs(page.locator("#explore").bounding_box()["y"]) < 100

                for width in (320, 768, 980, 1120, 1280):
                    page.set_viewport_size({"width":width,"height":900})
                    page.goto(root+"?tie=atlantic&at=2012-13#near-ties")
                    page.locator("#near-ties").wait_for()
                    assert '1 visit apart' in page.inner_text('#tie-answer')
                    page.locator('#tie-years button').last.click()
                    assert '3,041' in page.inner_text('#tie-answer')
                    page.locator('[data-id=ships]').click()
                    assert '153 visits' in page.inner_text('#tie-answer')
                    page.locator('#tie-years button').first.click()
                    assert '13,022' in page.inner_text('#tie-answer')
                    page.reload()
                    page.locator("#near-ties").wait_for()
                    assert '13,022' in page.inner_text('#tie-answer')
                    page.locator('#tie-summary').click()
                    assert page.locator('#tie-rows a').count()==3
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                    page.locator('[data-id=canal]').click()
                    assert '7 visits apart' in page.inner_text('#tie-answer')
                    page.locator('#tie-next').click()
                    assert 'tie=canal' not in page.url
                    page.locator('[data-id=atlantic]').click()
                    page.locator('#tie-history').click()
                    page.locator('#explore').wait_for()
                    assert "Grand-Pré" in page.input_value('#first')
                    assert page.input_value('#year')=='2012-13'
                page.set_viewport_size({"width":1280,"height":1000})
                page.goto(root)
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
                assert page.locator(".visit-track").count() > 0
                assert page.locator(".visits tbody a").first.get_attribute("href").startswith("https://")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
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
                for index, name in enumerate(("Banff", "Jasper"), 1):
                    assert page.locator(f"#booking{index}").get_attribute("href") == (
                        f"/campcalendar/booking-dates/#park={name}+National+Park")
                page.locator("#first").select_option("Jasper National Park")
                assert page.locator("#booking2").is_hidden()
                page.locator("#first").select_option("Ivvavik National Park")
                assert page.locator("#booking1").is_hidden()
                assert page.locator("#booking1").get_attribute("href") is None
                assert page.locator("#booking2").is_visible()
                page.locator("#first").select_option("Banff National Park")
                page.locator("#year").select_option("2023-24")
                page.reload()
                page.locator("#explore").wait_for()
                assert page.locator("#year").input_value() == "2023-24"
                page.set_viewport_size({"width":320,"height":800})
                page.goto(root+"?town=Langley%2C+BC#nearby")
                rows = page.locator('#matches li')
                rows.first.wait_for()
                assert rows.count() == 5 and 'Fort Langley' in rows.first.inner_text()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.locator('#more').click()
                assert rows.count() == 10
                page.locator('#town').select_option('Halifax, NS')
                assert 'Halifax Citadel' in rows.first.inner_text()
                rows.first.get_by_role('button', name='Set first place to Halifax Citadel National Historic Site').click()
                assert 'Halifax Citadel' in page.locator('#first').input_value()
                assert page.url.endswith('#explore')
                page.goto(root+'#nearby')
                page.locator('#town').wait_for()
                page.locator('#nearby summary').click()
                page.fill('#latitude','49.10')
                page.fill('#longitude','-122.66')
                page.locator('#coordinates button').click()
                assert 'Fort Langley' in rows.first.inner_text() and '122.66' not in page.url
                page.context.set_geolocation(dict(latitude=44.65, longitude=-63.57))
                page.context.grant_permissions(['geolocation'])
                page.locator('#locate').click()
                page.wait_for_function("document.querySelector('#near-status').textContent.includes('device location.')")
                assert 'Halifax Citadel' in rows.first.inner_text() and '63.57' not in page.url
                page.evaluate("Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition:(ok,fail)=>fail()}})")
                page.locator('#locate').click()
                assert 'unavailable' in page.locator('#near-status').inner_text()
                assert not rows.count()
                page.goto(root)
                page.get_by_role('link',name='Film fees and park revenue').click()
                page.wait_for_selector('#bill strong')
                assert '$1,945.00' in page.inner_text('#bill')
                page.locator('[data-crew="7"]').click()
                assert '$3,978.25' in page.inner_text('#bill')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.fill('#days','0')
                assert page.is_hidden('#share')
                page.fill('#days','3')
                page.select_option('#site','banff')
                page.fill('#crew','16')
                page.goto(page.locator('#share').get_attribute('href'))
                page.reload()
                assert page.input_value('#site')=='banff'
                assert page.input_value('#crew')=='16'
                assert '$844.00' in page.inner_text('#bill')
                assert '$726.229M' in page.inner_text('#revenue')
                page.locator('[data-site=banff]').get_by_role('link',name='Explore attendance at this site →').click()
                page.get_by_role('link',name='What would a commercial film crew pay here?').click()
                page.wait_for_selector('#bill strong')
                assert page.input_value('#site')=='banff'
                page.set_viewport_size({'width':1280,'height':960})
                page.select_option('#site','wapusk')
                page.fill('#crew','16')
                assert '$884.00' in page.inner_text('#bill')
                page.screenshot(path=str(screenshots/'money.png'),full_page=True)
                page.locator('[data-site=wapusk] .flight a').click()
                page.wait_for_selector('[data-place=wapusk]')
                assert page.input_value('#location')=='wapusk'
                page.select_option('#location','banff')
                assert '249 g' in page.inner_text('[data-place=banff]')
                page.click('[data-pick=holiday]')
                assert page.is_visible('[data-case=holiday]')
                assert page.is_hidden('[data-case=film]')
                page.set_viewport_size({'width':320,'height':800})
                page.select_option('#location','fort')
                page.click('[data-pick=research]')
                assert page.is_visible('[data-case=research]')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                for width in (1280, 320):
                    page.set_viewport_size({"width": width, "height": 940})
                    page.goto(root)
                    page.get_by_role('link', name='Canada vs US', exact=True).click()
                    page.locator('#trend svg').wait_for()
                    assert page.locator('#ca option').count() > 100
                    assert page.locator('#us option').count() == 63
                    page.select_option('#year', '2024-25')
                    assert '4,230,156' in page.inner_text('#value1')
                    assert '4,737,240' in page.inner_text('#value2')
                    assert '507,084' in page.inner_text('#finding')
                    assert page.locator('#monthly .month').count() == 12
                    assert 'July' in page.inner_text('#peak')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.screenshot(path=str(screenshots / f'international-{width}.png'), full_page=True)
                    page.locator('#features button').filter(has_text='Picnic area').first.click()
                    assert page.input_value('#stay') == 'day-Picnic area'
                    assert 1 < page.locator('#camatch option').count() < page.locator('#ca option').count()
                    page.click('#similar')
                    assert page.input_value('#us') == 'ROMO'
                    assert 'Rocky Mountain' in page.inner_text('#matched')
                    page.click('[data-pair=border]')
                    page.select_option('#scale','index')
                    assert '100' in page.inner_text('#basis')
                    assert page.input_value('#us') == 'GLAC'
                    page.reload()
                    page.locator('#trend svg').wait_for()
                    assert page.input_value('#ca') == 'Waterton Lakes National Park'
                    assert page.input_value('#scale') == 'index'
                    page.select_option('#year','2025-26')
                    assert 'preliminary' in page.inner_text('#caution')
                    page.locator('#slide').press('ArrowLeft')
                    assert page.input_value('#year') == '2024-25'
                    page.select_option('#stay',value='Camping')
                    assert page.locator('#stays li.chosen').count() > 0
                    page.click('[data-pair=rockies]')
                    page.locator('#mix button').filter(has_text='Campground').click()
                    assert page.input_value('#kind') == 'Campground'
                    page.fill('#term','bridge')
                    assert 'Bridge Bay' in page.inner_text('#listings')
                    assert 'bridge' not in page.url
                    assert page.locator('#listings a').first.get_attribute('href').startswith('https://www.recreation.gov/camping/')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.click('#capage')
                    page.get_by_role('link',name='Compare visits with a US national park').click()
                    page.locator('#trend svg').wait_for()
                    assert page.input_value('#ca') == 'Banff National Park'
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, data, filters and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
