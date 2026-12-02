"""Build OpenUSD tiles from the scene's authoring representation."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import math
import os
from pathlib import Path
import time

import numpy as np
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics, UsdShade, UsdUtils, Vt
from scipy.interpolate import BSpline


def create_stage(path, root_name):
    stage = Usd.Stage.CreateNew(str(path), load=Usd.Stage.LoadNone)
    root = UsdGeom.Xform.Define(stage, "/" + root_name)
    stage.SetDefaultPrim(root.GetPrim())
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    return stage, root


def asset_path(target, layer):
    relative = os.path.relpath(target, Path(layer).parent)
    return relative if relative.startswith(".") else "./" + relative


def simple_name(path):
    return path.name + "_" + sha256(str(path).encode()).hexdigest()[:12]


def world_range(prim, bbox, transforms):
    if prim.IsA(UsdGeom.Cube):
        half = UsdGeom.Cube(prim).GetSizeAttr().Get() / 2
        return Gf.BBox3d(
            Gf.Range3d(Gf.Vec3d(-half), Gf.Vec3d(half)),
            transforms.GetLocalToWorldTransform(prim),
        ).ComputeAlignedRange()
    return bbox.ComputeWorldBound(prim).ComputeAlignedRange()


def simple_collider(prim, transforms, parents):
    """Use the authored transform of a static cube with a single prim spec."""
    if prim.GetTypeName() != "Cube":
        return None
    specs = prim.GetPrimStack()
    if len(specs) != 1 or "PhysicsCollisionAPI" not in specs[0].GetInfo("apiSchemas").GetAppliedItems():
        return None
    spec = specs[0]
    fields = {attr.name: attr for attr in spec.attributes}
    if "xformOpOrder" not in fields:
        return None

    def get(name, default=None):
        entry = fields.get(name)
        return entry.default if entry is not None and entry.default is not None else default

    order = tuple(get("xformOpOrder", ()))
    if order not in {
        ("xformOp:translate", "xformOp:rotateZ", "xformOp:scale"),
        ("xformOp:translate", "xformOp:scale"),
        ("xformOp:translate",),
        ("xformOp:transform",),
    }:
        return None
    for name in ("xformOpOrder", "size", "physics:collisionEnabled", *order):
        entry = fields.get(name)
        if entry is not None and entry.layer.GetNumTimeSamplesForPath(entry.path):
            return None
    parent = prim.GetParent()
    parent_path = parent.GetPath()
    if parent_path not in parents:
        parents[parent_path] = transforms.GetLocalToWorldTransform(parent)
    if order == ("xformOp:transform",):
        matrix = get("xformOp:transform")
    else:
        matrix = Gf.Matrix4d().SetScale(Gf.Vec3d(get("xformOp:scale", Gf.Vec3f(1))))
        rotation = get("xformOp:rotateZ", 0)
        if rotation:
            matrix *= Gf.Matrix4d().SetRotate(Gf.Rotation(Gf.Vec3d(0, 0, 1), rotation))
        matrix.SetTranslateOnly(Gf.Vec3d(get("xformOp:translate")))
    matrix = matrix * parents[parent_path]
    return matrix, get("size", 2.0), get("physics:collisionEnabled", True), fields


def overlap(bounds, tile):
    x0, y0, x1, y1 = tile
    a, b, c, d = bounds
    if c < x0 or a > x1 or d < y0 or b > y1:
        return -1
    return max(0, min(c, x1) - max(a, x0)) * max(0, min(d, y1) - max(b, y0))


class TileGrid(dict):
    def __init__(self, origin_xy, size):
        super().__init__()
        self.origin_xy = origin_xy
        self.size = size
        self.cells = {}

    def indices(self, bounds):
        x, y = self.origin_xy
        x0, y0, x1, y1 = bounds
        size = self.size
        return product(
            range(math.floor((x0 - x) / size), math.floor((x1 - x) / size) + 1),
            range(math.floor((y0 - y) / size), math.floor((y1 - y) / size) + 1),
        )

    def intersecting(self, bounds):
        return [self.cells[index] for index in self.indices(bounds) if index in self.cells]

    def require_owner(self, hits, owner, payload):
        for name in hits:
            if name != owner:
                self[name][payload + "_dependencies"].add(owner)


def trim_polygon(polygon, index, bound, sign):
    if not len(polygon):
        return polygon
    result = []
    a = polygon[-1]
    da = (a[index] - bound) * sign
    for b in polygon:
        db = (b[index] - bound) * sign
        if (da >= 0) != (db >= 0):
            cut = a + da / (da - db) * (b - a)
            cut[index] = bound
            result.append(cut)
        if db >= 0:
            result.append(b)
        a, da = b, db
    return result


def clip_grid(vertices, triangles, bounds):
    x0, y0, x1, y1 = bounds
    if (vertices[:, 0].min() >= x0 and vertices[:, 0].max() <= x1
            and vertices[:, 1].min() >= y0 and vertices[:, 1].max() <= y1):
        return vertices, triangles
    out = []
    indices = []
    vertices_by_coordinates = {}
    polygons = vertices[triangles]
    min_xy = polygons[:, :, :2].min(axis=1)
    max_xy = polygons[:, :, :2].max(axis=1)
    hits = ((max_xy >= (x0, y0)) & (min_xy <= (x1, y1))).all(axis=1)
    for polygon in polygons[hits]:
        for axis, value, sign in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
            polygon = trim_polygon(polygon, axis, value, sign)
        for index in range(1, len(polygon) - 1):
            a, b, c = polygon[0], polygon[index], polygon[index + 1]
            ax, ay, az = b[:3] - a[:3]
            bx, by, bz = c[:3] - a[:3]
            if abs(ay * bz - az * by) + abs(az * bx - ax * bz) + abs(ax * by - ay * bx) < 1e-10:
                continue
            for vertex in (a, b, c):
                key = tuple(np.round(vertex, 10))
                if key not in vertices_by_coordinates:
                    vertices_by_coordinates[key] = len(out)
                    out.append(vertex)
                indices.append(vertices_by_coordinates[key])
    return np.asarray(out).reshape((-1, 5)), np.asarray(indices, dtype=np.int32).reshape((-1, 3))


def sample_patch(source, matrix):
    patch = UsdGeom.NurbsPatch(source)
    if patch.GetTrimCurveCountsAttr().Get():
        raise ValueError("Trimmed NURBS surface requires trim-aware tessellation")
    u_count = patch.GetUVertexCountAttr().Get()
    v_count = patch.GetVVertexCountAttr().Get()
    u_order = patch.GetUOrderAttr().Get()
    v_order = patch.GetVOrderAttr().Get()
    u_knots = np.asarray(patch.GetUKnotsAttr().Get())
    v_knots = np.asarray(patch.GetVKnotsAttr().Get())
    points = np.asarray(patch.GetPointsAttr().Get(), dtype=np.float64).reshape(v_count, u_count, 3)
    authored_weights = patch.GetPointWeightsAttr().Get()
    weights = np.asarray(authored_weights).reshape(v_count, u_count) if authored_weights else np.ones((v_count, u_count))
    u_length = np.linalg.norm(np.diff(points, axis=1), axis=2).sum(axis=1).max()
    v_length = np.linalg.norm(np.diff(points, axis=0), axis=2).sum(axis=0).max()
    nu = min(140, max(u_count * 2, math.ceil(u_length / 0.65) + 1))
    nv = min(140, max(v_count * 2, math.ceil(v_length / 0.65) + 1))
    u_range = patch.GetURangeAttr().Get()
    v_range = patch.GetVRangeAttr().Get()
    u_values = np.linspace(*(u_range or [u_knots[u_order - 1], u_knots[u_count]]), nu)
    v_values = np.linspace(*(v_range or [v_knots[v_order - 1], v_knots[v_count]]), nv)
    bu = BSpline(u_knots, np.eye(u_count), u_order - 1)(u_values)
    bv = BSpline(v_knots, np.eye(v_count), v_order - 1)(v_values)
    denominator = np.einsum("vi,ij,uj->vu", bv, weights, bu)
    vertices = np.einsum("vi,ijk,ij,uj->vuk", bv, points, weights, bu) / denominator[:, :, None]
    vertices = vertices @ matrix[:3, :3] + matrix[3, :3]
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    uv = np.stack((u, v), axis=-1)
    authored_uv = UsdGeom.PrimvarsAPI(source).FindPrimvarWithInheritance("st")
    uv_status = "generated_parameter_uv"
    if authored_uv:
        values = np.asarray(authored_uv.ComputeFlattened())
        interpolation = authored_uv.GetInterpolation()
        if len(values) == 1:
            uv[:] = values[0]
            uv_status = "authored_constant"
        elif interpolation in ("vertex", "faceVarying") and len(values) == u_count * v_count:
            uv = np.einsum("vi,ijk,ij,uj->vuk", bv, values.reshape(v_count, u_count, 2), weights, bu) / denominator[:, :, None]
            uv_status = "authored_vertex"
        elif len(values) == 4:
            a, b, c, d = values
            uv = (1-u)[..., None]*(1-v)[..., None]*a + u[..., None]*(1-v)[..., None]*b + (1-u)[..., None]*v[..., None]*c + u[..., None]*v[..., None]*d
            uv_status = "authored_corners"
        else:
            raise ValueError(f"Unsupported st interpolation {interpolation} with {len(values)} values")
    base = (np.arange(nu - 1)[None, :] + np.arange(nv - 1)[:, None] * nu).flatten()
    faces = np.stack((base, base + 1, base + nu + 1, base, base + nu + 1, base + nu), axis=1).reshape((-1, 3))
    flips = np.linalg.det(matrix[:3, :3]) < 0
    if flips ^ (patch.GetOrientationAttr().Get() == UsdGeom.Tokens.leftHanded):
        faces = faces[:, (0, 2, 1)]
    return np.concatenate((vertices, uv), axis=2).reshape((-1, 5)), faces, uv_status


def copy_labels(source, target):
    for attribute in source.GetAuthoredAttributes():
        name = attribute.GetName()
        if name.startswith(("semantics:labels:", "semantic:")) and attribute.HasValue():
            target.CreateAttribute(name, attribute.GetTypeName(), custom=attribute.IsCustom()).Set(attribute.Get())
    for schema in source.GetAppliedSchemas():
        if schema.startswith("SemanticsLabelsAPI:"):
            target.AddAppliedSchema(schema)


def create_mesh(stage, path, points, faces, source, origin):
    mesh = UsdGeom.Mesh.Define(stage, path)
    coords = points[:, :3] - origin
    mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(coords.astype(np.float32)))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(faces), 3, dtype=np.int32)))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(faces.astype(np.int32).ravel()))
    mesh.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
    mesh.CreateDoubleSidedAttr(UsdGeom.Gprim(source).GetDoubleSidedAttr().Get())
    mesh.CreateExtentAttr([Gf.Vec3f(*coords.min(axis=0)), Gf.Vec3f(*coords.max(axis=0))])
    uv = UsdGeom.PrimvarsAPI(mesh).CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex)
    uv.Set(Vt.Vec2fArray.FromNumpy(points[:, 3:].astype(np.float32)))
    copy_labels(source, mesh.GetPrim())
    for name in ("primvars:displayColor", "primvars:displayOpacity"):
        src = source.GetAttribute(name)
        if src and src.HasAuthoredValueOpinion() and len(src.Get()) == 1:
            attr = mesh.GetPrim().CreateAttribute(name, src.GetTypeName())
            attr.Set(src.Get())
            attr.SetMetadata("interpolation", "constant")
    return mesh.GetPrim()


def copy_properties(source, target, path_map=lambda path: path):
    for schema in source.GetAppliedSchemas():
        target.AddAppliedSchema(schema)
    for key in ("customData", "displayName"):
        if source.HasAuthoredMetadata(key):
            target.SetMetadata(key, source.GetMetadata(key))
    for attr in source.GetAuthoredAttributes():
        name = attr.GetName()
        if name.startswith("xformOp:") or name == "xformOpOrder":
            continue
        result = target.CreateAttribute(name, attr.GetTypeName(), attr.IsCustom(), attr.GetVariability())
        value = attr.Get()
        if isinstance(value, Sdf.AssetPath) and value.resolvedPath:
            value = Sdf.AssetPath(asset_path(value.resolvedPath, target.GetStage().GetRootLayer().realPath))
        if value is not None:
            result.Set(value)
        connections = attr.GetConnections()
        if connections:
            result.SetConnections([path_map(path) for path in connections])
        for key in ("interpolation", "elementSize", "colorSpace"):
            if attr.HasAuthoredMetadata(key):
                result.SetMetadata(key, attr.GetMetadata(key))


def copy_material(source, stage, path):
    old_root = source.GetPath()
    for prim in Usd.PrimRange(source):
        dest = prim.GetPath().ReplacePrefix(old_root, path)
        target = stage.DefinePrim(dest, prim.GetTypeName())
        copy_properties(prim, target, lambda p: p.ReplacePrefix(old_root, path))


def export_shared_instances(source, tiles, bbox, transforms):
    exported = 0
    skipped = []
    prims = iter(Usd.PrimRange.Stage(source))
    for prim in prims:
        path = prim.GetPath()
        if path == Sdf.Path("/World/Buildings"):
            prims.PruneChildren()
            continue
        if not prim.IsInstance():
            continue
        image = UsdGeom.Imageable(prim)
        if not image or image.ComputePurpose() not in ("default", "render") or image.ComputeVisibility() == "invisible":
            continue
        bounds = world_range(prim, bbox, transforms)
        if bounds.IsEmpty():
            continue
        a, b = bounds.GetMin(), bounds.GetMax()
        xy = (a[0], a[1], b[0], b[1])
        hits = tiles.intersecting(xy)
        if not hits:
            continue
        references = [(spec.layer, ref) for spec in prim.GetPrimStack()
                      for ref in spec.referenceList.GetAddedOrExplicitItems()]
        if len(references) != 1 or not references[0][1].assetPath:
            skipped.append(str(path))
            continue
        layer, ref = references[0]
        prototype = Path(Sdf.ComputeAssetPathRelativeToLayer(layer, ref.assetPath))
        if not prototype.is_absolute() or not prototype.is_file():
            skipped.append(str(path))
            continue
        owner = max(hits, key=lambda name: overlap(xy, tiles[name]["bounds"]))
        tile = tiles[owner]
        tiles.require_owner(hits, owner, "render")
        render = tile["render"]
        target = UsdGeom.Xform.Define(render, "/Payload/Geometry/" + simple_name(path))
        target.GetPrim().GetReferences().AddReference(asset_path(prototype, render.GetRootLayer().realPath),
                                                     ref.primPath, ref.layerOffset)
        copy_properties(prim, target.GetPrim())
        matrix = transforms.GetLocalToWorldTransform(prim)
        matrix.SetTranslateOnly(matrix.ExtractTranslation() - Gf.Vec3d(*tile["origin"]))
        target.SetXformOpOrder([target.AddTransformOp(opSuffix="tileLocal")])
        target.GetOrderedXformOps()[0].Set(matrix)
        target.GetPrim().SetInstanceable(True)
        target.GetPrim().SetCustomDataByKey("sourcePrim", str(path))
        tile["counts"]["referenced_instances"] += 1
        if len(hits) > 1:
            tile["spill_xy"].append(xy)
        exported += 1
    return {"exported": exported, "skipped": skipped}


def export_point_instancers(source, tiles, bbox, transforms):
    result = {"exported": 0, "skipped": []}
    prims = iter(Usd.PrimRange.Stage(source))
    for prim in prims:
        path = prim.GetPath()
        if path == Sdf.Path("/World/Buildings"):
            prims.PruneChildren()
            continue
        if not prim.IsA(UsdGeom.PointInstancer):
            continue
        if UsdGeom.Imageable(prim).ComputeVisibility() == "invisible" or UsdGeom.Imageable(prim).ComputePurpose() not in ("default", "render"):
            continue
        box = world_range(prim, bbox, transforms)
        if box.IsEmpty():
            continue
        low, high = box.GetMin(), box.GetMax()
        xy = (low[0], low[1], high[0], high[1])
        hits = tiles.intersecting(xy)
        if not hits:
            continue
        prototypes = UsdGeom.PointInstancer(prim).GetPrototypesRel().GetForwardedTargets()
        if not prototypes or any(not source.GetPrimAtPath(prototype) for prototype in prototypes):
            result["skipped"].append(str(path))
            continue
        owner = max(hits, key=lambda key: overlap(xy, tiles[key]["bounds"]))
        tile = tiles[owner]
        tiles.require_owner(hits, owner, "render")
        render = tile["render"]
        dest = Sdf.Path("/Payload/Geometry").AppendChild(simple_name(path))
        instancer = UsdGeom.PointInstancer.Define(render, dest)
        copy_properties(prim, instancer.GetPrim())
        world = transforms.GetLocalToWorldTransform(prim)
        world.SetTranslateOnly(world.ExtractTranslation() - Gf.Vec3d(*tile["origin"]))
        instancer.AddTransformOp(opSuffix="tileLocal").Set(world)
        instancer.GetPrim().SetCustomDataByKey("sourcePrim", str(path))
        parent = UsdGeom.Scope.Define(render, dest.AppendChild("Prototypes"))
        targets = []
        for prototype_path in prototypes:
            new_root = parent.GetPath().AppendChild(simple_name(prototype_path))
            targets.append(new_root)
            for prototype in Usd.PrimRange(source.GetPrimAtPath(prototype_path), Usd.TraverseInstanceProxies()):
                if prototype.IsA(UsdShade.Material) or prototype.IsA(UsdShade.Shader):
                    continue
                new = render.DefinePrim(prototype.GetPath().ReplacePrefix(prototype_path, new_root), prototype.GetTypeName())
                copy_properties(prototype, new)
                xform = UsdGeom.Xformable(prototype)
                if xform and xform.GetOrderedXformOps():
                    UsdGeom.Xformable(new).AddTransformOp().Set(xform.GetLocalTransformation())
                if prototype.IsA(UsdGeom.Gprim):
                    material = UsdShade.MaterialBindingAPI(prototype).ComputeBoundMaterial()[0]
                    if material:
                        mpath = Sdf.Path("/Payload/Looks").AppendChild(simple_name(material.GetPath()))
                        if not render.GetPrimAtPath(mpath):
                            copy_material(material.GetPrim(), render, mpath)
                        UsdShade.MaterialBindingAPI.Apply(new).Bind(UsdShade.Material.Get(render, mpath))
        instancer.CreatePrototypesRel().SetTargets(targets)
        tile["counts"]["point_instancers"] += 1
        result["exported"] += 1
    return result


def separate_building_collisions(tiles):
    for tile in tiles.values():
        visual, collision = tile["render"], tile["collision"]
        transforms = UsdGeom.XformCache()
        candidates = [prim for prim in visual.Traverse()
                      if prim.IsA(UsdGeom.Gprim) and prim.HasAPI(UsdPhysics.CollisionAPI)]
        for original in candidates:
            if original.GetAttribute("physics:collisionEnabled").Get() is not False:
                path = Sdf.Path("/Payload/Geometry").AppendChild("Building_" + simple_name(original.GetPath()))
                copied = collision.DefinePrim(path, original.GetTypeName())
                copy_properties(original, copied)
                target = UsdGeom.Xformable(copied)
                target.AddTransformOp(opSuffix="tileLocal").Set(transforms.GetLocalToWorldTransform(original))
                UsdGeom.Imageable(copied).CreatePurposeAttr().Set("guide")
                copied.CreateAttribute("physics:collisionEnabled", Sdf.ValueTypeNames.Bool).Set(True)
                copied.SetCustomDataByKey("renderAssetPrim", str(original.GetPath()))
                tile["counts"]["collision_prims"] += 1
                tile["counts"]["asset_collision_prims"] += 1
            original.GetAttribute("physics:collisionEnabled").Set(False)
            original.RemoveAPI(UsdPhysics.CollisionAPI)


def append_surface_collision(prim, tiles, hits, matrix):
    mesh = UsdGeom.Mesh(prim)
    points = np.asarray(mesh.GetPointsAttr().Get(), dtype=np.float64)
    world = points @ matrix[:3, :3] + matrix[3, :3]
    vertices = np.pad(world, ((0, 0), (0, 2)))
    faces = np.asarray(mesh.GetFaceVertexIndicesAttr().Get(), dtype=np.int32).reshape((-1, 3))
    labels = prim.GetAttribute("semantics:labels:class").Get()
    label = str(labels[0]) if labels else "surface"
    for name in hits:
        tile = tiles[name]
        part, triangles = clip_grid(vertices, faces, tile["bounds"])
        if len(triangles):
            tile["surface_colliders"].setdefault(label, []).append((part[:, :3], triangles))


def publish_surface_collisions(tile):
    for label, surfaces in sorted(tile["surface_colliders"].items()):
        parts, indices, offset = [], [], 0
        for points, triangles in surfaces:
            parts.append(points)
            indices.append(triangles + offset)
            offset += len(points)
        vertices = np.vstack(parts) - tile["origin"]
        faces = np.vstack(indices)
        geo = UsdGeom.Mesh.Define(tile["collision"], f"/Payload/Geometry/Visible_{label.title()}")
        geo.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(vertices.astype(np.float32)))
        geo.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(faces), 3, dtype=np.int32)))
        geo.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(faces.astype(np.int32).ravel()))
        geo.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
        geo.CreateExtentAttr([Gf.Vec3f(*vertices.min(axis=0)), Gf.Vec3f(*vertices.max(axis=0))])
        geo.CreatePurposeAttr(UsdGeom.Tokens.guide)
        prim = geo.GetPrim()
        UsdPhysics.CollisionAPI.Apply(prim).CreateCollisionEnabledAttr(True)
        UsdPhysics.MeshCollisionAPI.Apply(prim).CreateApproximationAttr(UsdPhysics.Tokens.none)
        prim.AddAppliedSchema("SemanticsLabelsAPI:class")
        prim.CreateAttribute("semantics:labels:class", Sdf.ValueTypeNames.TokenArray, custom=False).Set([label])
        tile["counts"]["collision_prims"] += 1
        tile["counts"]["visible_surface_collision_meshes"] += 1


def export(root, output, tile_size=100):
    start = time.perf_counter()
    source = Usd.Stage.Open(str(root / "scene.usda"), load=Usd.Stage.LoadNone)
    if not source:
        raise RuntimeError("Unable to open working scene")
    source.SetEditTarget(source.GetSessionLayer())
    variants = source.GetDefaultPrim().GetVariantSet("representation")
    if not variants.SetVariantSelection("authoring") or not source.GetPrimAtPath("/World/Buildings"):
        raise RuntimeError("Unable to select the authoring representation")
    print("Working stage opened", round(time.perf_counter() - start, 1), flush=True)
    output.mkdir(parents=True, exist_ok=False)
    world, _ = create_stage(output / "index.usda", "World")
    UsdPhysics.Scene.Define(world, "/World/PhysicsScene").CreateGravityDirectionAttr(Gf.Vec3f(0, 0, -1))
    UsdPhysics.Scene.Get(world, "/World/PhysicsScene").CreateGravityMagnitudeAttr(9.81)
    world.DefinePrim("/World/Tiles", "Scope")

    transforms = UsdGeom.XformCache()
    bbox = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render", "guide", "proxy"], False, True)
    tiles = TileGrid((0, 0), tile_size)
    bounds = world_range(source.GetDefaultPrim(), bbox, transforms)
    low, high = bounds.GetMin(), bounds.GetMax()
    scene_bounds = (low[0], low[1], high[0], high[1])
    cells = list(tiles.indices(scene_bounds))
    print(f"Source bounds {scene_bounds}; grid contains {len(cells)} cells.", flush=True)
    for i, j in cells:
        x = tiles.origin_xy[0] + i * tiles.size
        y = tiles.origin_xy[1] + j * tiles.size
        name = f"X{i:02}_Y{j:02}".replace("-", "n")
        tiles.cells[i, j] = name
        folder = output / name
        folder.mkdir(parents=True)
        tile, tile_root = create_stage(folder / "tile.usda", "Tile")
        tile_root.AddTranslateOp().Set(Gf.Vec3d(x, y, 0))
        render, _ = create_stage(folder / "render.usdc", "Payload")
        physics, _ = create_stage(folder / "collision.usdc", "Payload")
        for part, stage in (("Render", render), ("Collision", physics)):
            child = tile.DefinePrim("/Tile/" + part, "Xform")
            child.GetPayloads().AddPayload(asset_path(stage.GetRootLayer().realPath, tile.GetRootLayer().realPath), "/Payload")
            stage.DefinePrim("/Payload/Geometry", "Scope")
        tile.DefinePrim("/Tile/Collision", "Xform").CreateAttribute("purpose", Sdf.ValueTypeNames.Token).Set("guide")
        render.DefinePrim("/Payload/Looks", "Scope")
        tile.GetRootLayer().Save()
        summary = world.DefinePrim("/World/Tiles/" + name, "Xform")
        summary.GetReferences().AddReference(asset_path(folder / "tile.usda", world.GetRootLayer().realPath), "/Tile")
        tiles[name] = {"bounds": (x, y, x + tiles.size, y + tiles.size), "origin": np.array([x, y, 0], dtype=float), "render": render,
                       "collision": physics, "materials": {}, "surface_colliders": {}, "counts": Counter(), "spill_xy": [], "asset_owners": [],
                       "render_dependencies": set(), "collision_dependencies": set()}
    world.GetRootLayer().Save()

    presentation_cache = {}

    def presentation(prim):
        path = prim.GetPath()
        if path in presentation_cache:
            return presentation_cache[path]
        visible, purpose = presentation(prim.GetParent()) if path.pathElementCount > 1 else (True, "default")
        if visible:
            visibility = prim.GetAttribute("visibility")
            if visibility and visibility.HasAuthoredValueOpinion():
                visible = visibility.Get() != "invisible"
        attr = prim.GetAttribute("purpose")
        if attr and attr.HasAuthoredValueOpinion():
            purpose = attr.Get() or purpose
        presentation_cache[path] = visible, purpose
        return visible, purpose
    missing = []
    outside = []
    collider_parents = {}
    fast_checked = set()
    read = 0
    uv_status = Counter()
    ownership = {}

    def get_material(src, tile):
        material = UsdShade.MaterialBindingAPI(src).ComputeBoundMaterial()[0]
        if not material:
            return None
        source_path = material.GetPath()
        if source_path not in tile["materials"]:
            stage = tile["render"]
            target = Sdf.Path("/Payload/Looks").AppendChild(simple_name(source_path))
            copy_material(material.GetPrim(), stage, target)
            tile["materials"][source_path] = UsdShade.Material.Get(stage, target)
        return tile["materials"][source_path]

    def bind_material(src, dst, tile):
        material = get_material(src, tile)
        old_binding = dst.GetRelationship("material:binding")
        if material:
            UsdShade.MaterialBindingAPI.Apply(dst).Bind(material)
        elif old_binding:
            old_binding.ClearTargets(True)
        for child in src.GetChildren():
            if child.IsA(UsdGeom.Subset):
                new_child = dst.GetStage().GetPrimAtPath(dst.GetPath().AppendChild(child.GetName()))
                if new_child:
                    mat = get_material(child, tile)
                    if mat:
                        UsdShade.MaterialBindingAPI.Apply(new_child).Bind(mat)

    def copy_geometry(prim, stage, path, tile, visualize):
        target = stage.DefinePrim(path, prim.GetTypeName())
        if not visualize and prim.IsA(UsdGeom.Cube):
            cube = UsdGeom.Cube(target)
            cube.CreateSizeAttr(UsdGeom.Cube(prim).GetSizeAttr().Get())
            collision = UsdPhysics.CollisionAPI.Apply(target)
            collision.CreateCollisionEnabledAttr(True)
            copy_labels(prim, target)
        else:
            copy_properties(prim, target)
        if visualize:
            for child in prim.GetChildren():
                if child.IsA(UsdGeom.Subset):
                    copied = stage.DefinePrim(path.AppendChild(child.GetName()), child.GetTypeName())
                    copy_properties(child, copied)
        xform = UsdGeom.Xformable(target)
        m = transforms.GetLocalToWorldTransform(prim)
        m.SetTranslateOnly(m.ExtractTranslation() - Gf.Vec3d(*tile["origin"]))
        xform.ClearXformOpOrder()
        transform = xform.AddTransformOp(opSuffix="tileLocal")
        transform.Set(m)
        if visualize:
            if target.HasAPI(UsdPhysics.CollisionAPI):
                target.RemoveAPI(UsdPhysics.CollisionAPI)
                target.RemoveProperty("physics:collisionEnabled")
            bind_material(prim, target, tile)
        else:
            UsdGeom.Imageable(target).CreatePurposeAttr().Set("guide")
            if target.HasRelationship("material:binding"):
                target.GetRelationship("material:binding").ClearTargets(True)
            target.SetCustomDataByKey("sourcePrim", str(prim.GetPath()))
        return target

    building_assets = {}
    for pattern in ("streets/*/buildings/*/*", "shared/campus/buildings/*", "shared/unassigned/buildings/*"):
        for folder in root.glob(pattern):
            metadata = json.loads((folder / "metadata.json").read_text())
            if metadata.get("standalone_usd") and metadata.get("standalone_prim_path"):
                building_assets[metadata["usd_prim_path"]] = (folder, metadata)
    parents = {Sdf.Path(path) for path in building_assets}
    converted = 0
    processed = 0
    building_entries = {}
    iterator = iter(Usd.PrimRange.Stage(source))
    for prim in iterator:
        source_path = prim.GetPath()
        if source_path in parents:
            bounds = world_range(prim, bbox, transforms)
            a, b = bounds.GetMin(), bounds.GetMax()
            xy = (a[0], a[1], b[0], b[1])
            intersecting = tiles.intersecting(xy) if not bounds.IsEmpty() else []
            if intersecting:
                name = max(intersecting, key=lambda name: overlap(xy, tiles[name]["bounds"]))
                folder, metadata = building_assets[str(source_path)]
                tile = tiles[name]
                geometry = tile["render"]
                wrapper = UsdGeom.Xform.Define(geometry, "/Payload/Geometry/" + simple_name(source_path))
                wrapper.AddTransformOp().Set(transforms.GetLocalToWorldTransform(prim.GetParent()) * Gf.Matrix4d().SetTranslate(Gf.Vec3d(*(-tile["origin"]))))
                child = geometry.DefinePrim(wrapper.GetPath().AppendChild("Model"))
                child.GetReferences().AddReference(asset_path(folder / metadata["standalone_usd"], geometry.GetRootLayer().realPath),
                                                  metadata["standalone_prim_path"])
                if not child.IsDefined():
                    raise RuntimeError(f"Missing building asset {source_path}")
                wrapper.GetPrim().SetCustomDataByKey("sourcePrim", str(source_path))
                wrapper.GetPrim().SetCustomDataByKey("buildingId", metadata["id"])
                tiles.require_owner(intersecting, name, "render")
                tiles.require_owner(intersecting, name, "collision")
                tile["counts"]["building_models"] += 1
                tile["spill_xy"].append(xy)
                tile["asset_owners"].append(metadata["id"])
                building_entries[metadata["id"]] = {"tile": name, "overlap_tiles": intersecting, "bounds_xy": xy,
                                                     "source_prim": str(source_path)}
                iterator.PruneChildren()
                continue
            if bounds.IsEmpty():
                iterator.PruneChildren()
                continue
        if prim.IsA(UsdGeom.PointInstancer):
            # Its prototype geometry is exported by export_point_instancers.
            iterator.PruneChildren()
            continue
        if not prim.IsA(UsdGeom.Gprim):
            continue
        read += 1
        if read % 10000 == 0:
            print("Scanned", read, "exported", processed, "in", round(time.perf_counter() - start, 1), flush=True)
        fast = simple_collider(prim, transforms, collider_parents)
        if fast:
            matrix, size, enabled, fields = fast
            shown, purpose = presentation(prim.GetParent())
            hidden = (not shown or purpose not in ("default", "render")) and not {"visibility", "purpose"}.intersection(fields)
            if hidden:
                if enabled:
                    extent = Gf.Vec3d(size / 2)
                    bounds = Gf.BBox3d(Gf.Range3d(-extent, extent), matrix).ComputeAlignedRange()
                    a, b = bounds.GetMin(), bounds.GetMax()
                    xy = (a[0], a[1], b[0], b[1])
                    hits = tiles.intersecting(xy)
                    if hits:
                        parent = source_path.GetParentPath()
                        if parent not in fast_checked:
                            reference = transforms.GetLocalToWorldTransform(prim)
                            if not Gf.IsClose(reference, matrix, 1e-7):
                                raise RuntimeError(f"Collision transform differs for {source_path}")
                            fast_checked.add(parent)
                        owner = max(hits, key=lambda name: overlap(xy, tiles[name]["bounds"]))
                        tile = tiles[owner]
                        tiles.require_owner(hits, owner, "collision")
                        path = Sdf.Path("/Payload/Geometry").AppendChild(simple_name(source_path))
                        cube = UsdGeom.Cube.Define(tile["collision"], path)
                        cube.CreateSizeAttr(size)
                        UsdPhysics.CollisionAPI.Apply(cube.GetPrim()).CreateCollisionEnabledAttr(True)
                        for key in ("semantics:labels:class", "semantic:classId"):
                            field = fields.get(key)
                            if field and field.default is not None:
                                cube.GetPrim().CreateAttribute(key, field.typeName, field.custom).Set(field.default)
                        cube.CreatePurposeAttr().Set("guide")
                        matrix.SetTranslateOnly(matrix.ExtractTranslation() - Gf.Vec3d(*tile["origin"]))
                        cube.AddTransformOp(opSuffix="tileLocal").Set(matrix)
                        cube.GetPrim().SetCustomDataByKey("sourcePrim", str(source_path))
                        tile["counts"]["collision_prims"] += 1
                        tile["counts"]["fast_collision_prims"] += 1
                        processed += 1
                    else:
                        outside.append(str(source_path))
                continue
        collision = prim.HasAPI(UsdPhysics.CollisionAPI) and prim.GetAttribute("physics:collisionEnabled").Get() is not False
        shown, purpose = presentation(prim)
        visible = shown and purpose in ("default", "render")
        if not collision and not visible:
            continue
        bounds = world_range(prim, bbox, transforms)
        if bounds.IsEmpty():
            continue
        a, b = bounds.GetMin(), bounds.GetMax()
        xy = (a[0], a[1], b[0], b[1])
        hits = tiles.intersecting(xy)
        if not hits:
            outside.append(str(source_path))
            continue
        owner = max(hits, key=lambda name: overlap(xy, tiles[name]["bounds"]))
        tile = tiles[owner]
        target = Sdf.Path("/Payload/Geometry").AppendChild(simple_name(source_path))
        kind = prim.GetTypeName()
        if collision:
            if prim.IsA(UsdGeom.Mesh) and source_path.HasPrefix(Sdf.Path("/World/StaticSurfaceCollision")):
                append_surface_collision(prim, tiles, hits, np.asarray(transforms.GetLocalToWorldTransform(prim)))
            else:
                copy_geometry(prim, tile["collision"], target, tile, False)
                tile["counts"]["collision_prims"] += 1
                tiles.require_owner(hits, owner, "collision")
        if visible:
            if prim.IsA(UsdGeom.NurbsPatch):
                try:
                    vertices, faces, status = sample_patch(prim, np.asarray(transforms.GetLocalToWorldTransform(prim)))
                except (ValueError, TypeError, IndexError) as error:
                    missing.append({"path": str(source_path), "reason": str(error)})
                    continue
                uv_status[status] += 1
                for name in hits:
                    dst = tiles[name]
                    new_vertices, new_faces = clip_grid(vertices, faces, dst["bounds"])
                    if not len(new_faces):
                        continue
                    obj = create_mesh(dst["render"], target, new_vertices, new_faces, prim, dst["origin"])
                    bind_material(prim, obj, dst)
                    obj.SetCustomDataByKey("sourcePrim", str(source_path))
                    dst["counts"]["mesh_from_nurbs"] += 1
                    dst["counts"]["nurbs_triangles"] += len(new_faces)
                    ownership.setdefault(str(source_path), []).append(name)
                converted += 1
            else:
                mesh = copy_geometry(prim, tile["render"], target, tile, True)
                mesh.SetCustomDataByKey("sourcePrim", str(source_path))
                tile["counts"][f"visual_{kind}"] += 1
                tiles.require_owner(hits, owner, "render")
                if len(hits) > 1:
                    tile["spill_xy"].append(xy)
                    ownership[str(source_path)] = [owner]
        processed += 1
        if processed % 10000 == 0:
            print("Processed", processed, "source prims", round(time.perf_counter() - start, 1), flush=True)

    instances = export_shared_instances(source, tiles, bbox, transforms)
    point_instances = export_point_instancers(source, tiles, bbox, transforms)
    separate_building_collisions(tiles)
    summaries = []
    for name, tile in tiles.items():
        publish_surface_collisions(tile)
        for mode in ("render", "collision"):
            layer = tile[mode].GetRootLayer()

            def rebase(asset):
                path = Path(asset)
                if path.is_absolute() and path.is_relative_to(root):
                    return asset_path(path, layer.realPath)
                return asset

            UsdUtils.ModifyAssetPaths(layer, rebase)
            layer.Save()
        summaries.append({
            "name": name, "bounds_xy": tile["bounds"], "origin_xyz": tile["origin"].tolist(),
            "root_prim": "/World/Tiles/" + name, "counts": dict(tile["counts"]),
            "whole_objects_touching_other_areas": len(tile["spill_xy"]), "building_ids": tile["asset_owners"],
            "render_dependencies": sorted(tile["render_dependencies"]),
            "collision_dependencies": sorted(tile["collision_dependencies"]),
        })
    source_origin = json.loads((root / "docs/osm-spatial-review.json").read_text())["scene_origin_utm32_m"]
    manifest = {
        "schema_version": 2, "source": "scene.usda", "source_variant": "authoring",
        "crs_xy": "EPSG:32632", "source_origin_xy_utm32_m": source_origin,
        "coverage": "full_scene", "tile_size_m": tiles.size,
        "source_bounds_xy": scene_bounds, "outside_grid": outside,
        "scene_vertical_coordinates": "Source Z in metres, Z up. No new vertical datum asserted.",
        "nurbs_sources_converted": converted, "nurbs_uv_status": dict(uv_status), "failed_nurbs": missing,
        "instanced_props": instances, "point_instancers": point_instances, "fast_collider_transform_checks": len(fast_checked), "tiles": summaries, "building_ownership": building_entries,
        "geometry_crossing_tile_edges": ownership,
        "seconds_on_this_machine": round(time.perf_counter() - start, 1),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"Exported {len(summaries)} tiles, {len(building_entries)} building modules, "
          f"and {converted} NURBS surfaces in {manifest['seconds_on_this_machine']:.1f}s.", flush=True)
    if missing:
        raise RuntimeError(f"{len(missing)} NURBS surfaces failed to export: {missing[:8]}")
    if outside:
        raise RuntimeError(f"{len(outside)} source objects outside the grid, including {outside[:8]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True, help="Fresh directory alongside tiles/")
    parser.add_argument("--tile-size", type=int, default=100, help="Tile size in metres")
    args = parser.parse_args()
    root = args.project.resolve()
    if args.tile_size < 1:
        parser.error("--tile-size must be positive")
    output = args.output.resolve()
    if output.parent != root:
        parser.error("--output must be a fresh directory alongside tiles/")
    export(root, output, args.tile_size)
