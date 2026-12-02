# U-Trakt orbit and underpasses in Unreal Engine

Give the Unreal agent access to the full scene repository and attach [utrakt-orbit.csv](utrakt-orbit.csv) with the prompt below. The class fields and resolver are in the [semantic guide](../semantics.md#read-labels-from-usd). The class IDs and colors are in the [palette JSON](../semantic-classes.json). The same animation is available as [utrakt-orbit.usda](utrakt-orbit.usda), a camera-only layer with the prim `/World/OrbitUTrakt`. It can be added as a sublayer to a separate shot stage alongside the scene.

```text
Work in the open Unreal Engine project and campus level. Create a Level Sequence
named TUM_Orbit_UTrakt with one Cine Camera Actor. Preserve the scene assets.
Record one continuous 46.6-second shot at 30 fps.

Use utrakt-orbit.csv as the source of the camera position, forward vector and
focal length at every frame. The camera is also baked in utrakt-orbit.usda.
Positions are in local scene metres with Z up. Apply the actual stage-to-Unreal
transform, including units, axes and stage anchor. Apply the linear transform
only to direction vectors, then normalize them. Validate against the road and
both bridges. Keep zero roll, a 36 × 20.25 mm filmback, and a 16:9 frame.

0–22.0 s: Orbit clockwise once, radius 228 m, Z = 167 m. Look toward the
campus around (117, 203, 12) m. The orbit starts and returns near
(-69.966, 333.490, 167) m. Use 32 mm framing.

22.0–32.6 s: Turn and descend along the Theresienstraße axis in one smooth
move. Shift from 32 to 24 mm according to the baked focal-length track.
Reach (78.47, 275.79, 2.80) m.

32.6–46.6 s: Fly west to east below both U-Trakt spans. The first passage is
at roughly 35.3–36.4 s and the second at 43.6–45.7 s. Hold the horizon steady,
follow the road and gradually slow down toward (185.41, 234.22, 2.80) m.

Preload the tiles needed for the orbit and street section. Preview frames 0,
330, 1074 and 1335. Scrub both passages and the descent, verifying that frames
1074 and 1335 are under the western and eastern spans, respectively. Check the
near clip, shadows, road paint and materials in the target project.

Render frames 0–1397 using Movie Render Queue, at 1920 × 1080 or 3840 × 2160.
The CSV also includes frame 1398 as the terminal transform key. Use consistent
daylight, locked exposure and restrained motion blur. Deliver the textured
pass as tum-utrakt-flythrough.mp4 and include stills beneath both spans.

SEMANTIC PASS

1. Read the labels directly from the composed OpenUSD stage with Python pxr.
   Use the same scene revision, representation and payload selection that
   Unreal uses. For the tiled scene, open scene.usda in the tiled variant
   and load the Render payloads that cover the shot. Traverse referenced
   building children, visible geometry and rendered instances. Exclude
   collision payloads, invisible geometry and purpose=guide.

2. Resolve a class for each renderable prim using docs/semantic-classes.json
   and the resolver in docs/semantics.md. Use the first entry of
   semantics:labels:class as the primary token, applying any palette alias.
   If it is absent or unrecognized, try semantic:classId on that prim. If
   neither resolves, repeat on the parent. Use ID 1 (unknown) for unresolved
   visible geometry and report those paths. Reserve ID 0 for the background.
   Keep semantics:labels:marking_type separate from the primary class.
   Write a mapping of composed USD prim path to class name and class ID.

3. If the level is linked through a USD Stage Actor, use Get Generated
   Component (Python get_generated_component) with the full prim path. To
   look up the source of a generated component, use Get Source Prim Path
   (get_source_prim_path). In a native-asset import, recover the original
   paths from UsdAssetUserData.PrimPaths where present or retain the mapping
   at import. Check the stage and component mapping explicitly. A shared
   asset or a collapsed component can represent several source prims.
   For mixed-class components, preserve class boundaries using per-section
   overrides where the sections map unambiguously to labels. Otherwise,
   use a separate semantic USD stage or reimport that geometry without
   merging unlike classes. Log missing and ambiguous mappings.

4. Render with the same Level Sequence, lens, resolution and frame range.
   Use a separate, depth-tested semantic pass with flat class colors or a
   class-ID pass. Show modeled window glazing as a solid window label in
   this pass. If using Custom Depth Stencil, assign one ID per component
   only when it contains a single class, and validate visibility against the
   main scene depth so occluded geometry cannot show through. Use the exact
   palette colors for the preview. Save lossless class-ID masks separately,
   without temporal blending, tone mapping, motion blur or the legend.
   Add the legend only to the semantic preview video.

5. Before rendering the whole shot, inspect frames 330, 1074 and 1335 in
   both passes. Check that window glazing (5), window frames (6), and walls
   (3) are distinct where modeled separately, and that carriageway (15),
   sidewalks (16) and road paint (23) stay separate. Check depth occlusion
   under both spans. Return the Level Sequence, render paths, the class
   mapping and any unresolved prims or stage-alignment corrections.
```

## Verify the labels before import

From the scene repository root with OpenUSD Python available, this example prints the class labels on two real U-Trakt prims:

```python
from pxr import Usd

stage = Usd.Stage.Open("scene.usda", load=Usd.Stage.LoadNone)
tile = "/World/Tiles/X01_Y02/Render"
stage.Load(tile)
window = tile + (
    "/Geometry/Building_U_Trakt_ec10648b4f71/Model/Geometry"
    "/Facades/CourtFront/Window_009"
)
for part in ("Glass", "Transom"):
    prim = stage.GetPrimAtPath(f"{window}/{part}")
    print(prim.GetAttribute("semantics:labels:class").Get(),
          prim.GetAttribute("semantic:classId").Get())
```

Expected results are `window` (`5`) for the glazing and `window_frame` (`6`) for the transom. To trace the same prims in Unreal, use the Stage Actor's prim-path lookups or the import mapping. [Unreal USD Stage Actor API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/UsdStageActor?application_version=5.6) · [Unreal asset source paths](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/USDClasses/UUsdAssetUserData)
