"""Run with Python from an Omniverse Kit session that has omni.usd enabled."""
import json
import time
from pathlib import Path

import omni.usd
from pxr import UsdPhysics


async def check_kit(project_path):
    """Open the tiled representation and exercise independent Load/Unload in Kit."""
    project = Path(project_path).resolve()
    scene = project / "scene.usda"
    tiles = json.loads((project / "tiles/manifest.json").read_text())["tiles"]
    sample = next(tile for tile in tiles if tile["counts"].get("mesh_from_nurbs") and tile["counts"].get("collision_prims"))
    context = omni.usd.get_context()
    start = time.perf_counter()
    ok, error = await context.open_stage_async(str(scene), load_set=omni.usd.UsdContextInitialLoadSet.LOAD_NONE)
    if not ok:
        raise RuntimeError(error)
    stage = context.get_stage()
    root = sample["root_prim"]
    render = root + "/Render"
    collision = root + "/Collision"
    assert len(stage.FindLoadable()) == len(tiles) * 2
    assert not stage.GetPrimAtPath(render + "/Geometry")
    empty_open = time.perf_counter() - start
    stage.Load(render)
    await context.next_frame_async()
    assert stage.GetPrimAtPath(render + "/Geometry")
    assert not stage.GetPrimAtPath(collision + "/Geometry")
    stage.Load(collision)
    await context.next_frame_async()
    physics = list(stage.GetPrimAtPath(collision + "/Geometry").GetChildren())
    assert physics and all(prim.HasAPI(UsdPhysics.CollisionAPI) for prim in physics)
    stage.Unload(collision)
    await context.next_frame_async()
    assert not stage.GetPrimAtPath(collision + "/Geometry")
    print(f"Kit opened the tiled representation in {empty_open:.3f}s with payloads unloaded.")
    print(f"Independent visual and {len(physics)} collision payload prims checked; visual payload left loaded.")
