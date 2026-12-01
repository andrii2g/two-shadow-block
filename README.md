# Two Shadow Block

Draw two perpendicular silhouettes on 8×8 grids and turn them into a voxel sculpture. The SVG report shows the sculpture in isometric view alongside its actual front and side shadows. A red × marks each requested pixel that no cube can produce.

## SVG examples

### Exact match

The 194-cube sculpture fills every position allowed by the two drawings and reproduces both shadows.

![Isometric sculpture and its two matching shadows](examples/exact.svg)

### Same shadows, fewer cubes

From the exact match, keep each cube that sits in column 4 in either view. This leaves **63 cubes** in two intersecting walls. Every requested cell still has a cube behind it, so both shadows are identical to those of the 194-cube sculpture.

![Two intersecting voxel walls casting the same shadows as the 194-cube sculpture](examples/same-shadows.svg)

### Conflicting row

The front drawing fills row 2 while the side drawing leaves it empty. The other rows produce a 190-cube sculpture. The eight red × marks show where the front shadow falls short. Fill any cell in side row 2 to keep the front drawing, or clear front row 2 to keep the side drawing.

![Isometric sculpture and a front shadow with eight red marks across row 2](examples/conflict.svg)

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

## Test

```sh
python -m unittest discover -s tests -v
```
