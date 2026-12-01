"""Render the exposed cube faces and their two orthographic shadows."""

from math import sqrt
from xml.etree import ElementTree as ET

from shadow_geometry import SIZE, Sculpture, Shadow, Voxel


# The camera sees the positive x, y, and z faces.
FACES = (
    ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), "#397784"),
    ((0, 1, 0), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), "#64a4aa"),
    ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), "#b1dfdc"),
)


def element(parent: ET.Element, tag: str, **attributes: str | int) -> ET.Element:
    return ET.SubElement(parent, tag, {key.replace("_", "-"): str(value) for key, value in attributes.items()})


def label(parent: ET.Element, x: int, y: int, text: str, **attributes: str | int) -> None:
    element(parent, "text", x=x, y=y, **attributes).text = text


def panel(root: ET.Element, name: str, x: int, width: int, heading: str) -> ET.Element:
    group = element(root, "g", id=name)
    element(group, "rect", x=x, y=94, width=width, height=406, rx=16, fill="#fff", stroke="#d5e1e4")
    label(group, x + 22, 132, heading, font_size=19, font_weight=700)
    return group


def isometric(x: int, y: int, z: int) -> tuple[float, float]:
    return 20 * sqrt(3) / 2 * (x - y), 20 * ((x + y) / 2 - z)


def draw_sculpture(group: ET.Element, voxels: frozenset[Voxel]) -> None:
    count = len(voxels)
    label(group, 490, 132, f"{count} {'cube' if count == 1 else 'cubes'}", text_anchor="end", fill="#435b63")
    if not voxels:
        label(group, 272, 316, "No cubes fit both drawings", text_anchor="middle", fill="#435b63")
        return

    polygons = []
    # Along any camera ray x, y, and z all increase toward the viewer.
    for x, y, z in sorted(voxels, key=lambda voxel: (sum(voxel), voxel)):
        for (dx, dy, dz), corners, color in FACES:
            if (x + dx, y + dy, z + dz) not in voxels:
                points = [isometric(x + cx, y + cy, z + cz) for cx, cy, cz in corners]
                polygons.append((points, color))

    xs, ys = zip(*(point for points, _ in polygons for point in points))
    offset_x = 272 - (min(xs) + max(xs)) / 2
    offset_y = 316 - (min(ys) + max(ys)) / 2
    faces = element(group, "g", stroke="#28535b", stroke_width="0.8", stroke_linejoin="round")
    for points, color in polygons:
        coordinates = " ".join(f"{x + offset_x:.2f},{y + offset_y:.2f}" for x, y in points)
        element(faces, "polygon", points=coordinates, fill=color)


def draw_shadow(group: ET.Element, shadow: Shadow, panel_x: int) -> None:
    grid_x, grid_y, cell = panel_x + 32, 182, 22
    for index in range(SIZE):
        label(group, grid_x + index * cell + 11, grid_y - 10, str(index + 1),
              text_anchor="middle", font_size=11, fill="#51666c")
        label(group, grid_x - 13, grid_y + index * cell + 15, str(index + 1),
              text_anchor="middle", font_size=11, fill="#51666c")

    for row in range(SIZE):
        for column in range(SIZE):
            pixel = (row, column)
            x, y = grid_x + column * cell, grid_y + row * cell
            if pixel in shadow.actual:
                color = "#287985"
            elif pixel in shadow.missing:
                color = "#ffebe7"
            else:
                color = "#f0f5f5"
            element(group, "rect", x=x, y=y, width=cell, height=cell, fill=color, stroke="#c8dadd")
            if pixel in shadow.missing:
                element(group, "path", d=f"M {x + 6} {y + 6} l 10 10 m -10 0 l 10 -10", fill="none",
                        stroke="#af3025", stroke_width=2, stroke_linecap="round",
                        data_row=row + 1, data_column=column + 1)

    missing = len(shadow.missing)
    if missing:
        pixels = "pixel" if missing == 1 else "pixels"
        label(group, panel_x + 22, 393, f"{missing} requested {pixels} missing", fill="#af3025", font_weight=700)
    else:
        label(group, panel_x + 22, 393, "Matches drawing", fill="#435b63")


def render_svg(sculpture: Sculpture) -> bytes:
    root = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "viewBox": "0 0 1040 532",
        "width": "1040",
        "height": "532",
        "role": "img",
        "aria-labelledby": "report-title report-description",
        "font-family": "system-ui, sans-serif",
        "font-size": "14",
        "fill": "#16333f",
    })
    element(root, "title", id="report-title").text = "Two Shadow Block"
    element(root, "desc", id="report-description").text = (
        f"Isometric sculpture with {len(sculpture.voxels)} cubes. "
        f"The front shadow has {len(sculpture.front.missing)} missing pixels "
        f"and the side shadow has {len(sculpture.side.missing)}."
    )
    element(root, "rect", width=1040, height=532, fill="#f4f8f8")
    label(root, 32, 63, "Two Shadow Block", font_size=35, font_weight=700)
    draw_sculpture(panel(root, "sculpture", 32, 480, "Sculpture"), sculpture.voxels)
    draw_shadow(panel(root, "front-shadow", 532, 228, "Front shadow"), sculpture.front, 532)
    draw_shadow(panel(root, "side-shadow", 780, 228, "Side shadow"), sculpture.side, 780)
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
