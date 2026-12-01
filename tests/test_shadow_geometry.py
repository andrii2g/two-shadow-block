from pathlib import Path
from unittest import TestCase

from shadow_geometry import carve, parse_mask, project


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def load_fixture(name):
    folder = FIXTURES / name
    return tuple(parse_mask((folder / f"{view}.txt").read_text()) for view in ("front", "side"))


class ShadowGeometryTests(TestCase):
    def test_exact_fixture_reproduces_both_drawings(self):
        front, side = load_fixture("exact")
        sculpture = carve(front, side)

        self.assertEqual(len(sculpture.voxels), 194)
        self.assertEqual(sculpture.front.actual, front)
        self.assertEqual(sculpture.side.actual, side)
        self.assertFalse(sculpture.front.missing | sculpture.side.missing)

        smaller = project(sculpture.voxels - {(3, 3, 6)}, front, side)
        self.assertEqual(len(smaller.voxels), 193)
        self.assertEqual(smaller.front, sculpture.front)
        self.assertEqual(smaller.side, sculpture.side)

    def test_conflicting_row_loses_only_the_unsupported_pixels(self):
        front, side = load_fixture("conflict")
        sculpture = carve(front, side)
        unsupported = {(1, column) for column in range(8)}

        self.assertEqual(len(sculpture.voxels), 190)
        self.assertEqual(sculpture.front.missing, unsupported)
        self.assertEqual(sculpture.front.actual, front - unsupported)
        self.assertEqual(sculpture.side.actual, side)
        self.assertFalse(sculpture.side.missing)

        reversed_views = carve(side, front)
        self.assertEqual(reversed_views.front, sculpture.side)
        self.assertEqual(reversed_views.side, sculpture.front)

    def test_pixel_axes_and_height(self):
        sculpture = carve(frozenset({(0, 7)}), frozenset({(0, 2)}))

        self.assertEqual(sculpture.voxels, {(7, 2, 7)})

    def test_invalid_mask_reports_the_problem_location(self):
        with self.assertRaisesRegex(ValueError, "expected 8 rows, found 7"):
            parse_mask("........\n" * 7)
        with self.assertRaisesRegex(ValueError, "row 8 must contain 8 cells, found 9"):
            parse_mask("........\n" * 7 + ".........")
        with self.assertRaisesRegex(ValueError, "row 8, column 4"):
            parse_mask("........\n" * 7 + "...X....")
