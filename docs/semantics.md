# Semantic classes

The scene palette has 74 stable IDs, from `0` to `73`. The [palette JSON](semantic-classes.json) maps class names to IDs and sRGB colors. The IDs assigned to individual objects are stored on USD prims. The [legend image](../media/semantic-legend.png) is a visual reference for the palette.

## Inspect a class in a viewer

Open [scene.usda](../scene.usda) in a USD viewer and keep `/World` in the `tiled` representation. Expand `/World/Tiles`, load the relevant tile's `Render` payload and select the mesh in `Geometry`. For a building, expand its `Model` and select the actual piece, such as a window pane. Inspect `semantics:labels:class` and `semantic:classId` in the prim properties. If neither field resolves a class on that mesh, follow the parent prims. [Find the right tile](tiles.md#select-an-area)

## Read labels from USD

| Field | Use |
| --- | --- |
| `semantics:labels:class` | The semantic class token array. The first token is the primary class used by this project's single-class preview. |
| `semantic:classId` | Numeric class ID on prims that provide it. Use it if there is no recognized class token at that level. |
| `semantics:labels:marking_type` | Optional subtype for painted road markings. Keep it separate from the primary class. |
| `customData.sourcePrim` | Optional source path on a tiled prim for tracing the exported geometry back to authoring. |

For a single-class mask, resolve the closest recognized class. Check the prim's own class token first, then its numeric ID, then repeat on successive parents. Normalize legacy aliases `lane_marking` → `road_marking` and `other` → `unknown`. Use `unknown` (`1`) for unclassified visible scene geometry and `background` (`0`) for pixels outside the rendered geometry. This is the demo's mask convention. A USD reader needs to implement the ancestor lookup explicitly when reading raw attributes.

Load the `Render` payloads needed by the frame. Skip invisible geometry and USD purpose `guide`, including collision shapes and diagnostic overlays. Traverse referenced building models to read labels on their own geometry. When a consumer expands instances or point instancers, resolve instance and prototype labels with the renderer's instance information so the class survives that conversion. A prim path or an instance index is useful for tracing an object. A class ID identifies a category shared by many objects.

## Export class labels from USD

Run the following block with [OpenUSD Python](workflows.md#run-the-openusd-tools) from the repository root. It opens the scene, loads the tile containing U-Trakt, prints two window classes, and writes `out/semantic-labels.csv`. The CSV contains a composed USD prim path, class ID, class name, sRGB color, and optional marking subtype for each visible geometry or instance prim in the selection.

```python
import csv
import json
from pathlib import Path

from pxr import Sdf, Usd, UsdGeom

palette = json.loads(Path("docs/semantic-classes.json").read_text())
by_name = {row["name"]: row["id"] for row in palette["classes"]}
by_id = {row["id"]: row for row in palette["classes"]}


def class_id(prim):
    """Resolve a class on a visible prim in the composed stage."""
    while prim and not prim.IsPseudoRoot():
        labels = prim.GetAttribute("semantics:labels:class").Get()
        if labels:
            name = str(labels[0])
            name = palette["aliases"].get(name, name)
            if name in by_name:
                return by_name[name]
        numeric_id = prim.GetAttribute("semantic:classId").Get()
        if numeric_id in by_id:
            return numeric_id
        prim = prim.GetParent()
    return by_name["unknown"]


stage = Usd.Stage.Open("scene.usda", load=Usd.Stage.LoadNone)
render_path = Sdf.Path("/World/Tiles/X01_Y02/Render")
render_paths = [render_path]
stage.LoadAndUnload(set(render_paths), set())

if render_path in render_paths:
    window_path = (
        str(render_path) + "/Geometry/Building_U_Trakt_ec10648b4f71/Model/Geometry"
        "/Facades/CourtFront/Window_009"
    )
    for part in ("Glass", "Transom"):
        prim = stage.GetPrimAtPath(f"{window_path}/{part}")
        if not prim:
            raise RuntimeError(f"Window part not found: {part}")
        entry = by_id[class_id(prim)]
        print(part, entry["id"], entry["name"], entry["color"])

output = Path("out/semantic-labels.csv")
output.parent.mkdir(exist_ok=True)
with output.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["prim_path", "class_id", "class_name", "srgb", "marking_type"])
    for path in render_paths:
        for prim in Usd.PrimRange(stage.GetPrimAtPath(path)):
            if not (prim.IsA(UsdGeom.Gprim) or prim.IsA(UsdGeom.PointInstancer) or prim.IsInstance()):
                continue
            imageable = UsdGeom.Imageable(prim)
            if not imageable or imageable.ComputeVisibility() == UsdGeom.Tokens.invisible:
                continue
            if imageable.ComputePurpose() not in (UsdGeom.Tokens.default_, UsdGeom.Tokens.render):
                continue
            entry = by_id[class_id(prim)]
            marking_type = prim.GetAttribute("semantics:labels:marking_type").Get() or []
            writer.writerow([str(prim.GetPath()), entry["id"], entry["name"], entry["color"],
                             ",".join(marking_type)])
```

The window example prints `Glass 5 window #36B9E8` and `Transom 6 window_frame #166B87`. To export all tiles, set `render_paths = sorted(p for p in stage.FindLoadable() if p.name == "Render")` before the `LoadAndUnload` call. For a smaller area, use the [tile guide](tiles.md#select-an-area) to locate the corresponding payload paths. The CSV describes geometry and instances. A pixel mask requires a semantic render from a specified camera.

## Use the labels in Unreal Engine

Export labels from the same scene revision and representation you opened in Unreal. Join by the full USD prim path. With a USD Stage Actor, use `Get Source Prim Path` to recover the path from an Unreal component or `Get Generated Component` to look up a component from the path. For a native import, use the source path mapping recorded at import or the `UsdAssetUserData.PrimPaths` metadata when available. If an imported component combines several classes, use mapped mesh sections or a separate semantic stage to preserve their boundaries. [Unreal mapping and render example](camera/utrakt-orbit-unreal.md)

For training masks, render integer class IDs to lossless PNG. Generate a colored preview and legend with the palette JSON so the colors match the IDs. Use the same camera and frame range for the textured and semantic passes. [Rendering and verification](workflows.md#render-and-use-semantic-data)

## Labeling conventions

- **Building details.** Use `window` for glazing and window openings, `window_frame` for independently modeled frame pieces, and `door` or `garage_door` for their respective openings. Roof openings use `skylight` where modeled separately. Detail visible only in a façade texture retains the mesh's class in a geometry-based mask.
- **Hardscape and planting.** Use `sidewalk` for dedicated paths, `plaza` for paved public or campus squares, and `road` for the carriageway. Use `grass`, `soil`, or `gravel` where the surface is known. `ground` is the generic ground class. `vegetation` covers planting geometry without a more specific classification. Use `tree` and `shrub` for identifiable plants.
- **Openings and level changes.** A lightwell, its gravel floor, its retaining walls, and the bridge over it can carry separate classes. Keep `stairs`, `ramp` and `landing` distinct wherever they are separately modeled. A railing or fence above a wall remains a separate object.
- **Road paint.** The current stage uses the primary class `road_marking` for paint, with subtypes such as `lane_dashed`, `parking_boundary`, `crosswalk`, `stop_line`, `direction_arrow`, `bicycle_symbol`, and `cycle_crossing_red` on applicable prims. Primary IDs such as `lane_line` and `crosswalk` are available for a finer ontology. Consumers that want those subclasses can map the marking subtypes explicitly in a derived dataset and record that mapping.
- **Street parking.** The parking-zone guides in the authoring variant carry parking metadata. Painted bay and boundary lines are visible `road_marking` geometry. For a dedicated parking-area mask, use validated parking polygons as a separate output. [Parking and markings](roads.md#markings-and-street-parking)

## Coverage of the current scene

An OpenUSD audit of the current fully loaded tiled **render** stage resolved 37 primary classes across 271,244 prims. The counts below include visible geometry inside referenced building modules, along with native instance and point-instancer prims. An instancer counts as one prim. Split patches can contribute several prims, and one class can cover many pixels. The tile report in [validation.json](validation.json) counts direct labels on first-level tile geometry children, so its counts use a narrower scope.

The audit found no disagreement where a recognized primary label and a numeric class ID were authored together on an audited render prim. Three prims use `unknown`. A palette entry can exist without visible geometry in this release. In particular, vehicle and pedestrian classes are available for scenes that add those objects. Granular marking subtypes live on `road_marking` rather than appearing as separate primary classes in this inventory.

## Class reference

`—` indicates that the class was absent from the primary labels resolved in the audited tiled render stage.

| ID | Class | sRGB | Tiled prims | Intended use |
| ---: | --- | --- | ---: | --- |
| 0 | `background` | `#000000` | — | Pixels outside rendered scene geometry |
| 1 | `unknown` | `#FF00FF` | 3 | Visible geometry without a resolved class |
| 2 | `building` | `#A0A0A0` | 9,455 | Building mass or generic building component |
| 3 | `wall` | `#D6B89C` | 61,768 | Building wall or façade surface |
| 4 | `roof` | `#A65E45` | 65,603 | Roof surface or roof component |
| 5 | `window` | `#36B9E8` | 85,834 | Window glazing or opening |
| 6 | `window_frame` | `#166B87` | 16,795 | Independently modeled window frame |
| 7 | `door` | `#8E44AD` | 4,523 | Pedestrian door or doorway component |
| 8 | `garage_door` | `#62417A` | 1 | Vehicle or garage access door |
| 9 | `column` | `#E3C59D` | 265 | Structural column |
| 10 | `pillar` | `#B88B5A` | — | Pillar or pier |
| 11 | `canopy` | `#F2CF98` | 833 | Roofed canopy or shelter |
| 12 | `balcony` | `#D98D62` | 3,221 | Projecting or recessed exterior platform |
| 13 | `skylight` | `#80DBEF` | 3,298 | Window in a roof or rooflight |
| 14 | `chimney` | `#7A4C3A` | 407 | Chimney or flue |
| 15 | `road` | `#555555` | 2,140 | Carriageway surface |
| 16 | `sidewalk` | `#D6C84B` | 1,304 | Dedicated pedestrian pavement |
| 17 | `plaza` | `#F0DD82` | 57 | Paved square or courtyard |
| 18 | `parking` | `#777777` | — | Designated or modeled parking surface |
| 19 | `cycleway` | `#E65B55` | — | Dedicated cycleway surface |
| 20 | `curb` | `#FF9A22` | 1,210 | Raised or flush road edge curb |
| 21 | `shoulder` | `#998E78` | — | Road shoulder or roadside verge |
| 22 | `driveway` | `#8A7770` | — | Vehicle driveway surface |
| 23 | `road_marking` | `#F5F5F5` | 3,464 | Paint or other road surface marking |
| 24 | `lane_line` | `#FFFFFF` | — | Individual lane separation or edge line |
| 25 | `crosswalk` | `#B7E8FF` | — | Pedestrian crossing marking |
| 26 | `road_arrow` | `#FFE880` | — | Directional arrow on the road |
| 27 | `stop_line` | `#E5FFD1` | — | Vehicle stop line |
| 28 | `cycle_symbol` | `#FFB8B8` | — | Painted bicycle symbol |
| 29 | `stairs` | `#E76523` | 1,108 | Stair flight or step geometry |
| 30 | `ramp` | `#C92F4B` | 54 | Inclined access surface |
| 31 | `bridge` | `#BF73D8` | 170 | Bridge, link span or access deck |
| 32 | `landing` | `#EAAE77` | 125 | Flat landing or intermediate platform |
| 33 | `tunnel` | `#514460` | — | Enclosed tunnel geometry |
| 34 | `ceiling` | `#C2B9A8` | — | Ceiling or overhead soffit |
| 35 | `floor` | `#B2A99A` | 1 | Architectural floor surface |
| 36 | `lightwell` | `#9765B4` | 4 | Recess below surrounding grade |
| 37 | `retaining_wall` | `#D584C1` | 618 | Wall retaining a change in grade |
| 38 | `low_wall` | `#B26090` | 2 | Low protective or separating wall |
| 39 | `gravel` | `#C8A476` | 827 | Gravel surface or infill |
| 40 | `railing` | `#FF7BCB` | 5,563 | Handrail or protective railing |
| 41 | `fence` | `#873DA4` | 1,258 | Perimeter fence |
| 42 | `barrier` | `#FF375E` | 69 | Access barrier or gate arm |
| 43 | `bollard` | `#D94391` | — | Short post restricting access |
| 44 | `pole` | `#9162C4` | — | Generic upright pole |
| 45 | `streetlight` | `#FFD15C` | — | Street lighting fixture or assembly |
| 46 | `traffic_sign` | `#FF6D35` | — | Traffic sign |
| 47 | `traffic_light` | `#FF3D3D` | — | Traffic signal |
| 48 | `drain` | `#5698A8` | — | Surface drain or inlet |
| 49 | `manhole` | `#46717D` | — | Manhole or utility cover |
| 50 | `bench` | `#B57035` | 34 | Bench or fixed seating |
| 51 | `bin` | `#764B28` | — | Waste or recycling bin |
| 52 | `bike_rack` | `#C785C8` | — | Bicycle parking rack |
| 53 | `tree` | `#158A40` | 236 | Whole tree |
| 54 | `tree_trunk` | `#785128` | — | Tree trunk component |
| 55 | `tree_crown` | `#28B74B` | — | Tree crown component |
| 56 | `shrub` | `#56C675` | 10 | Shrub or bush |
| 57 | `grass` | `#8BDD5B` | 299 | Grass and lawns |
| 58 | `soil` | `#9B6A3C` | 1 | Exposed soil |
| 59 | `water` | `#1264DC` | — | Water surface |
| 60 | `car` | `#2852D6` | — | Passenger vehicle |
| 61 | `truck` | `#233C91` | — | Truck |
| 62 | `bus` | `#6128C5` | — | Bus |
| 63 | `motorcycle` | `#B042E8` | — | Motorcycle |
| 64 | `bicycle` | `#19B9BA` | — | Bicycle |
| 65 | `scooter` | `#11D2A0` | — | Scooter |
| 66 | `person` | `#F0448A` | — | Person |
| 67 | `cyclist` | `#FF829C` | — | Person riding a bicycle |
| 68 | `scaffolding` | `#B2A1E3` | — | Scaffolding |
| 69 | `temporary_object` | `#F0A8D0` | — | Other temporary object |
| 70 | `sky` | `#76B8F0` | — | Sky when exported as a separate class |
| 71 | `ground` | `#8D785F` | 466 | Generic ground surface |
| 72 | `terrain` | `#6D8B57` | — | Generic landform or terrain surface |
| 73 | `vegetation` | `#238956` | 218 | Vegetation without a more specific label |
