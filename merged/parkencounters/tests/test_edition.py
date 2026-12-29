import json, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import import_data as archive


class Editions(unittest.TestCase):
    def test_reproduce(self):
        blobs = archive.read_inputs(False)
        for name, data in archive.generate(blobs).items():
            self.assertEqual((archive.ROOT / "web" / name).read_text(), data)
        with self.assertRaises(ValueError):
            archive.authenticate(blobs[0][:-1], archive.CONFIG["sources"][0])

    def test_more_presets(self):
        values = archive.CONFIG["presets"]
        values.append(["One more", values[-1][1]])
        self.addCleanup(values.pop)
        data = archive.generate(archive.read_inputs(False))
        self.assertEqual(json.loads(data["series.json"])["presets"][-1][0], "One more")

    def test_every_report_and_hours_link_points_to_the_original_record(self):
        files = [archive.rows(blob) for blob in archive.read_inputs(False)]
        edition = json.loads((archive.ROOT / "web/series.json").read_text())
        self.assertEqual(edition["sourceRows"]["Beaver"], [24, 24])
        self.assertEqual(edition["sourceRows"]["Wolf"], [372, 372])
        for name, year, *values in edition["rows"]:
            for i, pos in enumerate(edition["sourceRows"][name]):
                record = files[i][pos - 1]
                self.assertEqual(name, record[0].strip())
                cell = record[year - 2010 + 1]
                self.assertEqual(values[i], int(cell) if cell else None)
