"""Select OpenUSD tile payloads by scene coordinates or junction ID."""
import argparse
import json
from pathlib import Path
from time import perf_counter

from pxr import Sdf, Usd


def load_area(stage, manifest, bounds_xy, modes=("render",)):
    """Replace the stage's loaded tile payloads with those covering a rectangle."""
    if not stage.GetPrimAtPath("/World/Tiles"):
        raise ValueError("Select the tiled representation before loading tiles.")
    a, b, c, d = bounds_xy
    if a >= c or b >= d:
        raise ValueError("The requested area must have positive width and length.")
    tiles = {tile["name"]: tile for tile in manifest["tiles"]}
    selected = set()
    for name, tile in tiles.items():
        x0, y0, x1, y1 = tile["bounds_xy"]
        if x0 < c and x1 > a and y0 < d and y1 > b:
            selected.add(name)

    wanted = set()
    managed = set()
    for mode in ("render", "collision"):
        suffix = mode.capitalize()
        paths = {k: Sdf.Path(t["root_prim"]).AppendChild(suffix) for k, t in tiles.items()}
        managed.update(paths.values())
        if mode in modes:
            owners = selected | {owner for tile in selected for owner in tiles[tile][mode + "_dependencies"]}
            wanted.update(paths[owner] for owner in owners)

    active = set(stage.GetLoadSet()) & managed
    stage.LoadAndUnload(wanted - active, active - wanted)
    return sorted(selected), sorted(str(path) for path in wanted)


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    area = parser.add_mutually_exclusive_group(required=True)
    area.add_argument("--junction", help="A junction ID such as jct-0003")
    area.add_argument("--point", nargs=2, type=float, metavar=("X", "Y"), help="Local scene coordinates in metres")
    parser.add_argument("--radius", type=float, default=25, help="Margin in metres")
    parser.add_argument("--mode", choices=("render", "collision", "both"), default="render")
    args = parser.parse_args()
    if args.radius < 0 or (args.radius == 0 and args.point):
        parser.error("Use a nonnegative margin with --junction or a positive radius with --point.")
    if args.junction:
        directory = project / "intersections"
        index = json.loads((directory / "index.json").read_text())["junctions"]
        if args.junction not in index:
            parser.error(f"Unknown junction {args.junction}; choices: {', '.join(index)}")
        a, b, c, d = json.loads((directory / index[args.junction]).read_text())["bounds_xy_m"]
    else:
        a = c = args.point[0]
        b = d = args.point[1]
    bounds = (a - args.radius, b - args.radius, c + args.radius, d + args.radius)
    scene = project / "scene.usda"
    manifest = json.loads((project / "tiles/manifest.json").read_text())
    start = perf_counter()
    stage = Usd.Stage.Open(str(scene), load=Usd.Stage.LoadNone)
    opened = perf_counter()
    if not stage:
        raise RuntimeError(f"Could not open {scene}")
    modes = ("render", "collision") if args.mode == "both" else (args.mode,)
    tiles, payloads = load_area(stage, manifest, bounds, modes)
    print(json.dumps({"tiles": tiles, "payloads": payloads, "open_seconds": round(opened - start, 3),
                      "load_seconds": round(perf_counter() - opened, 3)}, indent=2))
