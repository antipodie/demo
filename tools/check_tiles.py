"""Validate the full OpenUSD tile export and measure independent load operations."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from pxr import Sdf, Usd, UsdGeom, UsdPhysics, UsdUtils
from scipy.spatial import cKDTree

from load_tiles import load_area


def check_seams(parts):
    checked = 0
    tolerance = 0.0001
    for original, meshes in parts.items():
        for i, (a, points_a) in enumerate(meshes):
            for b, points_b in meshes[i + 1:]:
                for axis in (0, 1):
                    if a[1 - axis] != b[1 - axis]:
                        continue
                    if a[axis] == b[axis + 2]:
                        seam = a[axis]
                    elif b[axis] == a[axis + 2]:
                        seam = b[axis]
                    else:
                        continue
                    left = points_a[np.abs(points_a[:, axis] - seam) < 1e-7]
                    right = points_b[np.abs(points_b[:, axis] - seam) < 1e-7]
                    if not len(left) or not len(right):
                        isolated = left if len(left) else right
                        assert len(isolated) < 2 or np.ptp(isolated, axis=0).max() < tolerance, original
                        continue
                    for found, expected in ((left, right), (right, left)):
                        distances, _ = cKDTree(expected).query(found, k=1, p=np.inf)
                        assert distances.max() < tolerance, (original, seam, distances.max())
                    checked += 1
    return checked


def validate(project, tile_directory=None):
    stage_path = tile_directory / "index.usda" if tile_directory else project / "scene.usda"
    manifest = json.loads(((tile_directory or project / "tiles") / "manifest.json").read_text())
    assert manifest["coverage"] == "full_scene"
    assert not manifest["outside_grid"] and not manifest["failed_nurbs"]
    assert not manifest["instanced_props"]["skipped"] and not manifest["point_instancers"]["skipped"]
    entries = manifest["tiles"]
    by_name = {tile["name"]: tile for tile in entries}
    payloads = {
        mode: {Sdf.Path(tile["root_prim"]).AppendChild(mode.capitalize()) for tile in entries}
        for mode in ("render", "collision")
    }
    for tile in entries:
        for mode in payloads:
            assert set(tile[mode + "_dependencies"]) <= by_name.keys()
            assert tile["name"] not in tile[mode + "_dependencies"]

    start = perf_counter()
    stage = Usd.Stage.Open(str(stage_path), load=Usd.Stage.LoadNone)
    open_seconds = perf_counter() - start
    assert stage and not stage.GetCompositionErrors()
    assert set(stage.FindLoadable()) == payloads["render"] | payloads["collision"]
    assert not stage.GetLoadSet()
    unloaded_prims = sum(1 for _ in stage.Traverse())

    junction_dir = project / "intersections"
    index = json.loads((junction_dir / "index.json").read_text())["junctions"]
    street_files = {data["id"]: (path.parent, data) for path in project.glob("streets/*/street.json")
                    for data in [json.loads(path.read_text())]}
    checks = {}
    for ident, filename in index.items():
        path = junction_dir / filename
        jct = json.loads(path.read_text())
        assert jct["id"] == ident
        for segment in jct["junction_segment_ids"]:
            data = json.loads((path.parent / "segments" / segment / "metadata.json").read_text())
            assert data["junction_id"] == ident
        for approach in jct["approaches"]:
            folder, street = street_files[approach["street_id"]]
            assert ident in street["junction_ids"]
            for segment in approach["segment_ids"]:
                data = json.loads((folder / "road" / "segments" / segment / "metadata.json").read_text())
                assert ident in data["junction_ids"]
        stage.Unload()
        start = perf_counter()
        selected, required = load_area(stage, manifest, jct["bounds_xy_m"])
        render_seconds = perf_counter() - start
        assert selected and required
        assert {str(p) for p in stage.GetLoadSet()} == set(required)
        assert all(stage.GetPrimAtPath(p + "/Geometry") for p in required)
        assert not (set(stage.GetLoadSet()) & payloads["collision"])
        checks[ident] = {"direct_tiles": selected, "render_payload_count": len(required),
                         "render_seconds": round(render_seconds, 3)}

    stage.Unload()
    x, y = json.loads((junction_dir / index["jct-0003"]).read_text())["center_xy_m"]
    tile_center = next(tile for tile in entries
                       if tile["bounds_xy"][0] <= x < tile["bounds_xy"][2]
                       and tile["bounds_xy"][1] <= y < tile["bounds_xy"][3])
    root = Sdf.Path(tile_center["root_prim"])
    single_render, single_collision = (root.AppendChild(name) for name in ("Render", "Collision"))
    start = perf_counter()
    stage.Load(single_render)
    single_seconds = perf_counter() - start
    assert set(stage.GetLoadSet()) == {single_render}
    assert stage.GetPrimAtPath(single_render.AppendChild("Geometry")).GetChildren()
    assert not stage.GetPrimAtPath(single_collision.AppendChild("Geometry"))
    start = perf_counter()
    stage.Load(single_collision)
    single_collision_seconds = perf_counter() - start
    assert stage.GetPrimAtPath(single_collision.AppendChild("Geometry")).GetChildren()

    stage.Unload()
    start = perf_counter()
    stage.LoadAndUnload(payloads["render"], set())
    visual_seconds = perf_counter() - start
    assert not stage.GetCompositionErrors()
    assert set(stage.GetLoadSet()) == payloads["render"]
    visual_prims = sum(1 for _ in stage.Traverse())
    buildings = Counter()
    split_patches = set()
    split_parts = defaultdict(list)
    semantic_classes = Counter()
    for path in payloads["render"]:
        cell = by_name[path.GetParentPath().name]
        for prim in stage.GetPrimAtPath(path.AppendChild("Geometry")).GetChildren():
            ident = prim.GetCustomDataByKey("buildingId")
            if ident:
                buildings[ident] += 1
                assert prim.GetChild("Model").IsDefined(), prim.GetPath()
            source = prim.GetCustomDataByKey("sourcePrim")
            assert source
            assert not prim.IsA(UsdGeom.NurbsPatch)
            assert not prim.HasAPI(UsdPhysics.CollisionAPI), prim.GetPath()
            labels = prim.GetAttribute("semantics:labels:class")
            if labels:
                semantic_classes.update(labels.Get() or [])
            owners = manifest["geometry_crossing_tile_edges"].get(source)
            if owners:
                split_patches.add(source)
                if len(owners) > 1:
                    coords = np.asarray(UsdGeom.Mesh(prim).GetPointsAttr().Get(), dtype=np.float64)
                    split_parts[source].append((cell["bounds_xy"], coords + cell["origin_xyz"]))
    assert set(buildings) == manifest["building_ownership"].keys()
    assert buildings and all(value == 1 for value in buildings.values())
    for folder in ("streets/*/buildings/*/*", "shared/campus/buildings/*", "shared/unassigned/buildings/*"):
        for path in project.glob(folder + "/metadata.json"):
            building = json.loads(path.read_text())
            assert building["id"] in buildings, building["id"]
    assert set(manifest["geometry_crossing_tile_edges"]) == split_patches
    seams = check_seams(split_parts)
    assert seams

    start = perf_counter()
    stage.LoadAndUnload(payloads["collision"], payloads["render"])
    physics_seconds = perf_counter() - start
    assert set(stage.GetLoadSet()) == payloads["collision"]
    physics_prims = 0
    for tile in entries:
        path = tile["root_prim"] + "/Collision/Geometry"
        shapes = stage.GetPrimAtPath(path).GetChildren()
        assert all(p.HasAPI(UsdPhysics.CollisionAPI)
                   and p.GetAttribute("physics:collisionEnabled").Get() for p in shapes)
        assert len(shapes) == tile["counts"].get("collision_prims", 0)
        physics_prims += len(shapes)
    assert not stage.GetCompositionErrors()

    layers, assets, unresolved = UsdUtils.ComputeAllDependencies(Sdf.AssetPath(str(stage_path)))
    assert not unresolved, list(unresolved)
    assert all(Path(layer.realPath).is_relative_to(project) for layer in layers)
    assert all(Path(asset).is_relative_to(project) for asset in assets)
    return {
        "tile_count": len(entries), "tile_size_m": manifest["tile_size_m"],
        "payload_count": sum(map(len, payloads.values())),
        "empty_stage_prims": unloaded_prims, "visual_stage_prims": visual_prims,
        "building_modules": len(buildings), "collision_shapes": physics_prims, "semantic_classes": dict(semantic_classes),
        "source_nurbs_converted": manifest["nurbs_sources_converted"], "missing_assets": len(unresolved),
        "matching_nurbs_tile_seams": seams,
        "opening_without_payloads_seconds": round(open_seconds, 3),
        "single_render_payload_seconds": round(single_seconds, 3),
        "single_collision_payload_seconds": round(single_collision_seconds, 3),
        "all_visual_payloads_seconds": round(visual_seconds, 3),
        "switch_from_all_visual_to_all_collision_seconds": round(physics_seconds, 3),
        "junction_tests": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiles", type=Path, help="Check a freshly built sibling of tiles/")
    args = parser.parse_args()
    project = Path(__file__).resolve().parents[1]
    print(json.dumps(validate(project, args.tiles.resolve() if args.tiles else None), indent=2))
