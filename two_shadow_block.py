"""Generate a sculpture and report from front and side silhouette masks."""

import argparse
from pathlib import Path

from shadow_geometry import carve, parse_mask
from svg_report import render_svg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("front", type=Path, help="8×8 front mask text file")
    parser.add_argument("side", type=Path, help="8×8 side mask text file")
    parser.add_argument("--output", "-o", type=Path, default=Path("sculpture.svg"), help="output SVG (default: %(default)s)")
    args = parser.parse_args()

    masks = []
    for path in (args.front, args.side):
        try:
            masks.append(parse_mask(path.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError) as error:
            parser.error(f"{path}: {error}")

    try:
        if args.output.resolve() in (args.front.resolve(), args.side.resolve()):
            parser.error("the output path must differ from both input paths")
        sculpture = carve(*masks)
        args.output.write_bytes(render_svg(sculpture))
    except OSError as error:
        parser.error(f"{args.output}: {error}")

    print(
        f"Wrote {args.output} ({len(sculpture.voxels)} cubes, "
        f"{len(sculpture.front.missing)} missing front pixels, "
        f"{len(sculpture.side.missing)} missing side pixels)."
    )


if __name__ == "__main__":
    main()
