# Tile loading and rebuilds

Open [scene.usda](../scene.usda) with payloads unloaded for a lightweight view of the campus grid. In the `representation` variant set on `/World`, `tiled` is the default and `authoring` exposes the editable source geometry. Select the variant in the session layer for a temporary view and set your edit target to the source layer you intend to change.

The [tile manifest](../tiles/manifest.json) indexes the grid of 100 × 100 m cells in scene coordinates. For example, `X02_Y02` starts at X=200 m and Y=200 m. `Xn1` denotes X index −1. Each cell has a `tile.usda` wrapper with its origin and two independently loadable USD payloads:

| Payload | File | Contents |
| --- | --- | --- |
| `Render` | `render.usdc` | Visual geometry, materials, source object paths and semantic labels |
| `Collision` | `collision.usdc` | Static physics shapes |

Buildings reference their original asset files from one owner tile. If a building crosses a cell boundary, area loading includes its owner's payload. Whole objects can likewise have owner dependencies. The manifest lists these dependencies separately for `Render` and `Collision`. Road and terrain NURBS are sampled as triangles and cut at tile boundaries for browsing. Their editable surfaces are authored in the source layers.

## Select an area

From the project directory, with the [OpenUSD Python environment](workflows.md#run-the-openusd-tools) active, load the Arcisstraße–Theresienstraße junction or an area around scene coordinates:

```sh
python tools/load_tiles.py --junction jct-0003
python tools/load_tiles.py --junction jct-0003 --mode both
python tools/load_tiles.py --point 230 215 --radius 20
```

These commands open the stage in a Python process and measure the load time. `--radius` is a rectangular margin in metres. In an existing viewer stage, call `load_area` from that script with the stage, manifest, requested XY bounds `(xmin, ymin, xmax, ymax)` and modes to switch the active area. The call unloads previously selected tile payloads outside the new selection. The [junction index](../intersections/index.json) provides bounds for each junction ID. For manual loading in a viewer, follow the reported payload paths or the dependencies listed in the manifest.

## Rebuild tiles

The exporter uses OpenUSD Python bindings, NumPy and SciPy. After editing the scene, build and check a fresh sibling of `tiles/`:

```sh
python tools/export_tiles.py --output tiles-next
python tools/check_tiles.py --tiles tiles-next
```

After validation, replace `tiles/` with the new directory. The exporter reads the authoring representation through a USD session layer, so the saved default remains `tiled`. Run `python tools/check_tiles.py` to validate the published grid. Use only one tile grid in the distributed scene. The [validation report](validation.json) records OpenUSD loading and composition checks, including the timing method.
