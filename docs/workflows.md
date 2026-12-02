# Viewing, editing and rendering

## Run the OpenUSD tools

Run these commands from the repository root. Use a Python environment with the OpenUSD bindings (`pxr`), NumPy and SciPy. The Python tools were exercised with OpenUSD 26.11 on macOS arm64. If your environment already provides native USD bindings, use that environment for the tools.

```sh
python -m pip install usd-core numpy scipy
python tools/load_tiles.py --junction jct-0003 --mode both
python tools/check_tiles.py
```

The first project command opens a stage in Python, then reports the selected tiles, loaded payloads and timing. For a visual check, open [scene.usda](../scene.usda) in a viewer and load those same payload roots. `check_tiles.py` checks dependencies inside the project, independent payload loading, junction links, module ownership, matching road and terrain seams, and authored collision shapes. See the [tile guide](tiles.md) for API and rebuild examples.

## Edit and validate the scene

1. Use the authoring variant and choose the smallest source layer that owns the object. A rendered tile prim's `customData.sourcePrim` points to its source location when present. A building wrapper also has `customData.buildingId` and references the model under `Model`. Use [building metadata](buildings.md) or the [road segment index](roads.md) to find the owning files.
2. Make the change in the source. Preserve semantic IDs, relative references and shared material paths. For roads or terrain, inspect height and continuity at joins. For walls, fences and ramps, check where the visible surface and physical boundary meet. Review the relevant locations against source evidence where available.
3. Export to `tiles-next/`, then run `python tools/check_tiles.py --tiles tiles-next`. Promote the checked directory to `tiles/`, then verify the published entry point with `python tools/check_tiles.py`. The [tile guide](tiles.md#rebuild-tiles) lists the full commands.
4. Inspect the affected area with render and collision payloads loaded. Check a neighboring tile if geometry crosses its border. For a transferable release, open the extracted copy in a separate directory and rerun the checks there. Keep the `scene.usda` entry point and its dependencies at the same relative paths.

## Use the scene in Unreal Engine or Omniverse

**Unreal Engine.** Enable the USD Importer plugin, open the USD Stage window, and open `scene.usda`. Start with the tiled representation and a small area. Inspect materials and transforms before using the stage as a level reference or importing its objects as native assets. When importing for simulation, verify blocking and walkability in Play In Editor and confirm that the semantic metadata your workflow needs is read or transferred. [Epic's USD Stage quick start](https://dev.epicgames.com/documentation/unreal-engine/usd-stage-editor-quick-start-in-unreal-engine)

**Omniverse Kit.** Open `scene.usda` with payloads unloaded, then load `Render` and `Collision` independently as needed. `tools/check_kit.py` provides the async `check_kit(project_path)` smoke check for a Kit session with `omni.usd` enabled. It tests opening the stage, loading and unloading payloads, and the presence of `UsdPhysics` shapes. [Omniverse payload operations](https://docs.omniverse.nvidia.com/usd/latest/usdview/menu_edit.html)

To run the check from a Kit script editor, set the path to the extracted or cloned repo:

```python
import asyncio
import runpy
from pathlib import Path

project = Path("/path/to/demo")
checks = runpy.run_path(str(project / "tools" / "check_kit.py"))
asyncio.ensure_future(checks["check_kit"](project))
```

The published [validation report](validation.json) covers OpenUSD structure and composition. Runtime physics and the engine-specific import of materials and metadata still need a check in the target project. Useful test areas include the Theresienstraße underpasses, stairs and ramps at changes in grade, and a crossing between two tiles. Walk across the surface and towards walls and railings from both sides, and inspect the collision view for gaps or extra blockers.

## Render and use semantic data

The [textured flyover](../media/flyover-textured.mp4) and [semantic flyover](../media/flyover-semantic.mp4) are paired renders of the same 46.6-second shot at 1920 × 1080 and 30 fps. The README preview pairs matching excerpts from the aerial orbit and the street-level flight. Use the [semantic class guide](semantics.md) to inspect labels, [export them to CSV](semantics.md#export-class-labels-from-usd), or look up a color in the [legend image](../media/semantic-legend.png).

For synthetic training data, capture RGB and semantic output from the same stage state, camera poses, lens, resolution and frame range. Save class IDs to a lossless target such as a single-channel uint8 PNG, or export exact palette colors as lossless RGB PNG in a separate pass. Disable effects that alter class values, including tone mapping, motion blur and edge blending, in that pass. Export a manifest with frame indices, camera intrinsics, the camera-to-scene transform, label palette version, and selected tile or scene revision. A lossless class-ID mask and the legend can be generated from the same [palette JSON](semantic-classes.json).

**U-Trakt orbit.** Reproduce the path around the campus and under both Theresienstraße spans with the [camera CSV](camera/utrakt-orbit.csv) and the [Unreal rendering prompt](camera/utrakt-orbit-unreal.md).
