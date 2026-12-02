# Buildings

Buildings with an assigned street address live in `streets/<street>/buildings/<number>/<asset>/`. Campus structures without a street-folder assignment live in `shared/campus/buildings/`. Other unidentified placements live in `shared/unassigned/buildings/`. For example, [U-Trakt](../streets/theresienstrasse/buildings/90/u-trakt/metadata.json) is grouped under Theresienstraße 90 and has the stable ID `building-u-trakt`.

Each directory contains a `building.usdc` module in shared scene coordinates, `metadata.json` and local textures where needed. Deduplicated textures live in `shared/textures/`. Keep the repository structure when opening a standalone model. The authoring stage composes building modules through [the building assembly layer](../composition/building-modules.usda). The tile export references them from their owner tiles.

The N9 standalone snapshot uses English child paths. Its `building.composition.usdc` retains the original paths for composition; the root stage maps those paths to English.

Addresses were checked against an OpenStreetMap extract retrieved from the official API on 29 November 2026. See [the address audit](address-audit.json) and [spatial review](osm-spatial-review.json); bounding-box overlap is not proof of address ownership.

## Add or update a building

1. Give each building its own stable `building-*` ID. Buildings can share a house number and keep separate asset folders. Copy a nearby `metadata.json` as a starting point and record the address evidence and verification status.
2. Provide usable `usd_prim_path`, `standalone_usd` and `standalone_prim_path` values in the metadata. Add or update the building reference in the assembly layer and align the model in scene coordinates. Use relative texture references and the [semantic labeling conventions](semantics.md#labeling-conventions).
3. Record survey, texture and map sources in [provenance](provenance/buildings/). Rebuild the tiles so the manifest records the owner tile and access from neighboring tiles. [Tile rebuilds](tiles.md#rebuild-tiles)
