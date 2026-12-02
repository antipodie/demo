# Scene documentation

The demo is a semantically labeled OpenUSD reconstruction of the Technical University of Munich campus and adjacent streets. It includes buildings, road surfaces and markings, sidewalks, courtyards, vegetation, street objects, and static collision geometry for simulation.

## Open the scene

1. Download or clone the complete repository as described in the [README](../README.md). Keep the folder structure so USD can resolve references and textures.
2. Open [scene.usda](../scene.usda) in an OpenUSD-compatible viewer. The default `tiled` representation supports loading individual areas. Start with payloads unloaded, then load `Render` for a view and `Collision` when you need physics. [Tile loading and rebuilds](tiles.md)
3. Use `/World` → `representation=authoring` when editing original geometry, tags, or materials. Select the variant in the USD session layer for a temporary change. [Editing and validation](workflows.md#edit-and-validate-the-scene)

| Guide | What it covers |
| --- | --- |
| [Semantic classes](semantics.md) | Inspect labels in a USD viewer, export them to CSV, and look them up in Unreal |
| [Buildings](buildings.md) | Address folders, asset references, and building identifiers |
| [Roads and junctions](roads.md) | Street IDs, segments, markings, parking guides, and junctions |
| [Tile loading and rebuilds](tiles.md) | Tile coordinates, payload dependencies, and export tools |
| [Workflows](workflows.md) | Viewer setup, editing, collision checks, engine integration, and rendering |
| [Validation report](validation.json) | OpenUSD dependency checks, geometry and payload counts, and load timings |
| [Source credits and reuse terms](../ATTRIBUTION.md) | Survey, map and texture sources, licenses, and outstanding publication checks |

## Repository layout

| Path | Role |
| --- | --- |
| `scene.usda` | Entry point with the `tiled` and `authoring` variants on `/World` |
| `streets/` | Street records, address-based building modules, road segments and related source layers |
| `intersections/` | Junction records, approach links and intersection-specific road segments |
| `shared/` | Campus-wide geometry, buildings without a street-folder assignment, and shared textures, materials, labels, and layers |
| `composition/` | USD layer assembly, prim path relocations, and compiled static surface collision |
| `tiles/` | Derived tile index, manifest, and separate render and collision payloads |
| `tools/` | OpenUSD tools for loading, exporting and validating tiles, plus a Kit smoke check |
| `docs/` | Project guides, source audits and validation records |
| `media/` | The textured and semantic demo flyovers, GIF preview and flyover legend |

## Coordinates and composition

- The default prim is `/World`. The scene is Z-up and `metersPerUnit=1`. Local X and Y are offsets in metres from easting **690866.2964874019**, northing **5335915.7762823785** in UTM zone 32N (EPSG:32632). Add those offsets to local X and Y to obtain projected coordinates. Z uses the reconstruction's local heights. The scene does not assert a separate vertical datum. [Tile manifest](../tiles/manifest.json)
- The authoring variant references USD namespace layers that remap selected original prim paths to English. [Rename plan](../composition/namespace/rename-plan.json) records each original-to-immediate relocation. To find the composed path, account for ancestor relocations as well. [Scene assembly](../composition/scene-content.usda) combines the shared layers with the building and road modules.
- The package has 76 building modules, 195 base road surface patches and 42 tile cells. The tile export references building assets by owner tile and tessellates road and terrain NURBS for display. The source layers retain editable NURBS and their historical layer identifiers. [Validation report](validation.json)
- Raw survey point clouds and the reference photomesh are external inputs. See the [building provenance records](provenance/buildings/) for source evidence and the [attribution file](../ATTRIBUTION.md) for reuse terms.
