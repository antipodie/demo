# Road modules

The [static collision layer](../composition/static-surface-collision.usdc) derives many road, sidewalk, curb and wall colliders from visible geometry. Collision for geometric exceptions is authored separately in shared layers. Segment metadata lists shared collision layers by path.

The scene has **195 base road surface patches**, organised under street and intersection directories. Each patch is authored once in `surface.usdc`. The [road assembly layer](../composition/road-modules.usda) references it and binds the scene's shared road material. There is also a supplemental Arcisstraße–Heßstraße intersection grouping for existing objects outside those base patches.

Each base segment contains:

```text
streets/<street>/road/segments/<segment-id>/
  metadata.json                   # scene paths, bounds, assigned component counts and layer list
  surface.usdc                    # base surface, openable on its own and used by the main scene
  elements/                       # per-source layers containing assigned authored opinions
```

Junction segments live under `intersections/<junction>/segments/`. The supplemental intersection grouping has `metadata.json` and `elements/`; it does not add a new surface. In the full scene, the component layers are included by the same original source layers as before, in order to preserve opinion strength, inherited materials and USD relocations. They retain the original authored paths; English paths are supplied by the scene's existing namespace relocations. **An individual `elements` file is not a complete standalone street scene.** Open the root `scene.usda` to see the complete scene.

The original spatial pass assigned 109281 road-related objects to 196 segment groupings. Current geometry and marking layers stay with their segments. Objects lying on ambiguous segment boundaries, spanning multiple patches, or outside the measured road areas remain in their original shared layers; the complete inventory and reasons are in [shared/unassigned-road-components.json](../shared/roads/unassigned-road-components.json). Campus roads and plazas are not automatically attributed to nearby public streets. The Arcis–Heß supplemental grouping uses the extent of existing intersection collision objects, not an exact surveyed boundary.

The [segment footprints](road-segment-footprints.geojson) show the road module extents. OSM way IDs in `street.json` are source identifiers and do not correspond one-to-one with USD road segments.

## Junction and street IDs

The [junction index](../intersections/index.json) resolves each `jct-*` ID to a `junction.json`. Each record lists its scene-space location, the source OpenStreetMap nodes, its own segment IDs and the nearest mapped approach segments. Street records use `str-*` IDs and list their junction IDs. Keep established IDs when labels, folders or source node references change. Assign a new ID to each separate junction, including when the same streets meet again. Approach links describe the mapped scene and are separate from the OSM source topology.

## Markings and street parking

Visible paint uses `road_marking` and can carry `semantics:labels:marking_type`. Examples include `lane_line`, `lane_dashed`, `stop_line`, `crosswalk`, `parking_boundary`, `bicycle_symbol`, and `direction_arrow`. See the [semantic guide](semantics.md#labeling-conventions) before mapping those subtypes to separate training labels.

The authoring variant contains approximate street parking zones with `parking:*` metadata. For example, `/World/ParkingStreet20261128` contains guide footprints for a group of longitudinal parking zones. Use the recorded source and confidence, along with the scene and map evidence, when editing the guides. Parking zone extents in this demo do not establish legal parking designations. Painted parking boundaries are visible in the tiled render stage as road markings. The tiled stage has no dedicated `parking` surface class.

Validation results are recorded in the [validation report](validation.json). The scene still needs a runtime check in the target Unreal Engine project.
