"""Carve and project an 8×8×8 volume from two orthographic masks."""

from dataclasses import dataclass

SIZE = 8
Pixel = tuple[int, int]  # Row and column, counted from the top left.
Mask = frozenset[Pixel]
Voxel = tuple[int, int, int]  # x and y follow mask columns, z increases upward.


@dataclass(frozen=True)
class Shadow:
    actual: Mask
    missing: Mask


@dataclass(frozen=True)
class Sculpture:
    voxels: frozenset[Voxel]
    front: Shadow
    side: Shadow


def parse_mask(text: str) -> Mask:
    rows = text.splitlines()
    if len(rows) != SIZE:
        raise ValueError(f"expected {SIZE} rows, found {len(rows)}")

    filled = set()
    for row, line in enumerate(rows):
        if len(line) != SIZE:
            raise ValueError(f"row {row + 1} must contain {SIZE} cells, found {len(line)}")
        for column, cell in enumerate(line):
            if cell == "#":
                filled.add((row, column))
            elif cell != ".":
                raise ValueError(f"row {row + 1}, column {column + 1}: expected '#' or '.'")
    return frozenset(filled)


def carve(front: Mask, side: Mask) -> Sculpture:
    voxels = frozenset(
        (x, y, SIZE - 1 - row)
        for row, x in front
        for y in range(SIZE)
        if (row, y) in side
    )
    return project(voxels, front, side)


def project(voxels: frozenset[Voxel], front: Mask, side: Mask) -> Sculpture:
    front_actual = frozenset((SIZE - 1 - z, x) for x, _, z in voxels)
    side_actual = frozenset((SIZE - 1 - z, y) for _, y, z in voxels)
    return Sculpture(
        voxels,
        Shadow(front_actual, front - front_actual),
        Shadow(side_actual, side - side_actual),
    )
