import json
from pathlib import Path
from urllib.parse import urlencode
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, metadata


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        shutil.copyfile(ROOT / "tool.json", self.root / "tool.json")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")

    def edit(self, **changes):
        tool = json.loads((self.root / "tool.json").read_text())
        tool.update(changes)
        (self.root / "tool.json").write_text(json.dumps(tool))

    def test_build_is_scoped_to_web_and_escapes_metadata(self):
        (self.root / "private.txt").write_text("must not publish")
        self.edit(title='<img src=x onerror="bad()">')
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img src=x', page)
        self.assertIn('src="./park.webp"', page)
        self.assertNotIn('{{', page)
        self.assertIn('href="./style.css"', page)
        self.assertFalse((self.root / "dist/private.txt").exists())
        self.assertTrue((self.root / "dist/.nojekyll").exists())

    def test_finance_page_is_indexed_and_linked_from_sites(self):
        build(self.root)
        site=self.root/'dist'
        url='https://coolcode.ca/parkvisits/money/'
        html=(site/'money/index.html').read_text()
        self.assertIn(f'rel="canonical" href="{url}"',html)
        self.assertIn(url,(site/'sitemap.xml').read_text())
        self.assertIn('money/?site=banff#film',(site/'places/banff-national-park/index.html').read_text())
        self.assertIn('money/#revenue',(site/'places/ivvavik-national-park/index.html').read_text())
        self.assertIn('Wapusk',html)
        self.assertIn('$1,767.75',html)

    def test_only_reviewed_sites_link_to_reservation_searches(self):
        build(self.root)
        directory = self.root / "dist/places"
        links = json.loads((ROOT / "scripts/park-links.json").read_text())
        self.assertEqual(len(links), len(set(links.values())))
        self.assertEqual(links["Trent-Severn Waterway National Historic Site"],
                         "trentsevern-waterway-national-historic-site")
        for name, key in links.items():
            with self.subTest(name=name):
                markup = (directory / key / "index.html").read_text()
                self.assertIn('/campcalendar/booking-dates/#' + urlencode({"park": name}), markup)
        for key in ("mount-revelstoke-glacier-national-parks", "ivvavik-national-park"):
            self.assertNotIn("/campcalendar/booking-dates/#", (directory / key / "index.html").read_text())

    def test_place_histories_use_one_counter_and_keep_the_finder(self):
        build(self.root)
        directory = self.root / "dist/places"
        for history in directory.glob("*/index.html"):
            markup = history.read_text()
            self.assertEqual(markup.count('/assets/page-views.js'), 1)
            self.assertEqual(markup.count('/assets/tool-finder.js'), 1)
            self.assertNotIn('/assets/tool-metrics.js', markup)
        for other in (directory / "index.html", directory.parent / "index.html"):
            self.assertNotIn('/assets/page-views.js', other.read_text())

    def test_url_matches_tool_id(self):
        self.edit(url="/different/")
        with self.assertRaises(ValueError): metadata(self.root)

    def test_requires_a_source_sentence_and_a_guide_note(self):
        (self.root / "README.md").write_text("# A tool")
        with self.assertRaisesRegex(ValueError, "README note"):
            metadata(self.root)
        self.edit(data_info={"mode": "local", "detail": ""})
        with self.assertRaisesRegex(ValueError, "homepage card"):
            metadata(self.root)

    def test_browser_access_is_explicit(self):
        self.edit(access="install")
        with self.assertRaisesRegex(ValueError, "immediately usable"):
            metadata(self.root)

    def test_failed_build_keeps_existing_output(self):
        build(self.root)
        existing = (self.root / "dist/index.html").read_bytes()
        self.edit(source="javascript:bad()")
        with self.assertRaises(ValueError): build(self.root)
        self.assertEqual((self.root / "dist/index.html").read_bytes(), existing)


if __name__ == "__main__": unittest.main()
