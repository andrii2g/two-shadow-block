# Two Shadow Block

Draw two perpendicular silhouettes on 8×8 grids and turn them into a voxel sculpture. The SVG report shows the sculpture in isometric view alongside its actual front and side shadows. A red × marks each requested pixel that no cube can produce.

## Run

Requires Python 3.10 or newer. The project uses only the Python standard library.

```sh
python two_shadow_block.py fixtures/exact/front.txt fixtures/exact/side.txt -o exact.svg
python two_shadow_block.py fixtures/conflict/front.txt fixtures/conflict/side.txt -o conflict.svg
```

Open either SVG in a browser. Omit `-o` to write `sculpture.svg` in the current directory.

## Draw your own masks

Use a separate text file for each view. Each file needs eight lines of eight characters, with `#` for a filled cell and `.` for an empty one. Draw both grids top to bottom and align the rows at the same heights. Front columns give positions along the width. Side columns give positions along the depth.

At each height, every filled front cell can pair with every filled side cell to make a cube. Together these cubes form the largest sculpture allowed by the two drawings. A row can match exactly when both views have filled cells there or both are empty. If one row is empty, every filled cell on the corresponding row in the other view is impossible. [Visual hull and voxel carving reference](https://www.sci.utah.edu/~gerig/CS6320-S2013/Materials/pvh-polyhedron-vis-hull-matusik.pdf#page=2)

## Examples

| Fixture | Cubes | Result |
| --- | ---: | --- |
| [Exact match](examples/exact.svg) | 194 | Both shadows reproduce their drawings. |
| [Conflicting row](examples/conflict.svg) | 190 | All eight requested cells on front row 2 are impossible because side row 2 is empty. |

In the exact case, the four cubes in the 2×2 layer on row 2 cast two pixels in each view. Remove any one of those cubes and both shadows still match. To repair the conflicting case while preserving the front drawing, fill any cell in side row 2. To preserve the side drawing, clear front row 2.

![Isometric sculpture and projected shadows for the conflicting fixture](examples/conflict.svg)

## Test

```sh
python -m unittest discover -s tests -v
```
