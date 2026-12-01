from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from xml.etree import ElementTree as ET

from shadow_geometry import carve
from svg_report import render_svg


ROOT = Path(__file__).resolve().parents[1]
SVG = {"svg": "http://www.w3.org/2000/svg"}


class CliTests(TestCase):
    def run_cli(self, front, side, output):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "two_shadow_block.py"), str(front), str(side), "-o", str(output)],
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_bundled_fixtures_export_sculpture_and_shadows(self):
        for name, cube_count, missing_count in (("exact", 194, 0), ("conflict", 190, 8)):
            with self.subTest(fixture=name), TemporaryDirectory() as folder:
                fixture = ROOT / "fixtures" / name
                output = Path(folder) / "sculpture.svg"
                result = self.run_cli(fixture / "front.txt", fixture / "side.txt", output)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"{cube_count} cubes", result.stdout)
                root = ET.parse(output).getroot()
                self.assertTrue(root.findall(".//svg:g[@id='sculpture']//svg:polygon", SVG))
                for view in ("front", "side"):
                    with self.subTest(view=view):
                        group = root.find(f"svg:g[@id='{view}-shadow']", SVG)
                        self.assertEqual(len(group.findall("svg:rect[@width='22']", SVG)), 64)
                        pixels = {(int(mark.attrib["data-row"]), int(mark.attrib["data-column"]))
                                  for mark in group.findall("svg:path", SVG)}
                        expected = {(2, column) for column in range(1, missing_count + 1)} if view == "front" else set()
                        self.assertEqual(pixels, expected)

    def test_bad_input_exits_with_filename_and_leaves_output_untouched(self):
        with TemporaryDirectory() as folder:
            front = Path(folder) / "bad-front.txt"
            front.write_text("........\n" * 7 + "...X....", encoding="utf-8")
            output = Path(folder) / "sculpture.svg"

            result = self.run_cli(front, ROOT / "fixtures/exact/side.txt", output)

            self.assertEqual(result.returncode, 2)
            self.assertIn("bad-front.txt", result.stderr)
            self.assertIn("row 8, column 4", result.stderr)
            self.assertFalse(output.exists())

    def test_adjacent_cubes_share_a_face_and_empty_volume_exports(self):
        for front, expected_face_count in ((frozenset({(7, 0), (7, 1)}), 5), (frozenset(), 0)):
            with self.subTest(expected_face_count=expected_face_count):
                root = ET.fromstring(render_svg(carve(front, frozenset({(7, 2)}))))
                self.assertEqual(len(root.findall(".//svg:polygon", SVG)), expected_face_count)
