"""Voxel props for Voxel Warehouse 4v4. Run headless:
blender.exe -b --factory-startup -noaudio --python make_voxel_models.py -- <output_dir>
Builds three models out of cubes (VoxelCrate, VoxelBarrel, VoxelBuffy), saves .blend, .glb files and a preview render.
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ clean start
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PALETTE = {
    "wood1": (0.72, 0.50, 0.26), "wood2": (0.60, 0.40, 0.20), "wooddark": (0.40, 0.26, 0.13),
    "metal": (0.30, 0.33, 0.38), "metallight": (0.55, 0.58, 0.63),
    "yellow": (0.90, 0.72, 0.12), "red": (0.78, 0.20, 0.14),
    "bluegrey": (0.25, 0.36, 0.47), "bluegrey2": (0.21, 0.31, 0.41),
    "cyan": (0.12, 0.75, 0.95), "screen": (0.04, 0.06, 0.10),
    "shell": (0.86, 0.88, 0.90), "shellgrey": (0.70, 0.73, 0.77),
    "pink": (1.0, 0.30, 0.80), "dark": (0.12, 0.13, 0.15),
}
MATS = {}
def material(name):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new("vx_" + name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    c = PALETTE[name]
    bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    MATS[name] = m
    return m

def voxels_to_object(name, voxels, cell):
    """voxels: dict {(i,j,k): colour_name}. One merged mesh, origin at the bottom centre."""
    names = sorted(set(voxels.values()))
    me = bpy.data.meshes.new(name)
    for n in names:
        me.materials.append(material(n))
    idx = {n: i for i, n in enumerate(names)}
    bm = bmesh.new()
    xs = [v[0] for v in voxels]; ys = [v[1] for v in voxels]; zs = [v[2] for v in voxels]
    ox = (min(xs) + max(xs) + 1) / 2 * cell; oy = (min(ys) + max(ys) + 1) / 2 * cell; oz = min(zs) * cell
    # only draw faces that are on the outside (neighbour empty), so the mesh is clean and light
    for (i, j, k), cname in voxels.items():
        x0 = i * cell - ox; y0 = j * cell - oy; z0 = k * cell - oz; s = cell
        faces = [
            ((0, 1, 1), ((x0, y0, z0 + s), (x0 + s, y0, z0 + s), (x0 + s, y0 + s, z0 + s), (x0, y0 + s, z0 + s))),  # top
            ((0, 1, -1), ((x0, y0, z0), (x0, y0 + s, z0), (x0 + s, y0 + s, z0), (x0 + s, y0, z0))),                  # bottom
            ((1, 0, 0), ((x0 + s, y0, z0), (x0 + s, y0 + s, z0), (x0 + s, y0 + s, z0 + s), (x0 + s, y0, z0 + s))),
            ((-1, 0, 0), ((x0, y0, z0), (x0, y0, z0 + s), (x0, y0 + s, z0 + s), (x0, y0 + s, z0))),
            ((0, 1, 0), ((x0, y0 + s, z0), (x0, y0 + s, z0 + s), (x0 + s, y0 + s, z0 + s), (x0 + s, y0 + s, z0))),
            ((0, -1, 0), ((x0, y0, z0), (x0 + s, y0, z0), (x0 + s, y0, z0 + s), (x0, y0, z0 + s))),
        ]
        for (d, corners) in faces:
            if (i + d[0], j + d[1], k + d[2]) in voxels:
                continue
            vs = [bm.verts.new(p) for p in corners]
            f = bm.faces.new(vs)
            f.material_index = idx[cname]
            f.smooth = False
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

# ------------------------------------------------------------------ model 1: crate
def build_crate():
    v = {}
    for i in range(8):
        for j in range(8):
            for k in range(8):
                on = i in (0, 7) or j in (0, 7) or k in (0, 7)
                if not on:
                    continue
                edges = (i in (0, 7)) + (j in (0, 7)) + (k in (0, 7))
                if edges >= 2:
                    c = "wooddark"
                elif k in (0, 7):
                    c = "wood1" if ((i // 2 + j // 2) % 2 == 0) else "wood2"
                elif i in (0, 7):
                    c = "metal" if k in (2, 5) else ("wood1" if (j // 2 + k // 3) % 2 == 0 else "wood2")
                elif j in (0, 7):
                    c = "metal" if k in (2, 5) else ("wood2" if (i // 2 + k // 3) % 2 == 0 else "wood1")
                else:
                    c = "wood1"
                v[(i, j, k)] = c
    # corner metal plates
    for (i, j) in [(0, 0), (7, 0), (0, 7), (7, 7)]:
        for k in (0, 7):
            v[(i, j, k)] = "metallight"
    return voxels_to_object("VoxelCrate", v, 0.14)

# ------------------------------------------------------------------ model 2: barrel
def build_barrel():
    v = {}
    for k in range(14):
        rim = k in (0, 1, 12, 13)
        rmax = 4.35 if rim else 5.25
        for i in range(11):
            for j in range(11):
                d = math.hypot(i - 5, j - 5)
                if d > rmax:
                    continue
                if k in (13,):
                    c = "metal" if d > 3.4 else "screen"
                elif k in (12, 0):
                    c = "metal"
                elif k in (11, 1):
                    c = "metallight"
                elif 4 <= k <= 8:
                    c = "red" if ((i + j) % 4 < 2) else "yellow"
                else:
                    c = "bluegrey" if ((i + j + k) % 2 == 0) else "bluegrey2"
                v[(i, j, k)] = c
    return voxels_to_object("VoxelBarrel", v, 0.13)

# ------------------------------------------------------------------ model 3: Buffy bot
def build_buffy():
    v = {}
    # head shell: 9 wide x 7 deep x 8 tall
    for i in range(9):
        for j in range(7):
            for k in range(8):
                on = i in (0, 8) or j in (0, 6) or k in (0, 7)
                if not on:
                    continue
                c = "shellgrey" if (i in (0, 8) or j in (0, 6) or k in (0, 7)) else "shell"
                if j == 6 and not (i in (0, 8) or k in (0, 7)):
                    c = "screen"
                v[(i, j, k + 6)] = c
    # face (front is j == 6): eyes + smile
    for (ei, ek) in [(1, 3), (2, 3), (1, 4), (2, 4), (6, 3), (7, 3), (6, 4), (7, 4)]:
        v[(ei, 6, ek + 6)] = "cyan"
    for si in (3, 4, 5):
        v[(si, 6, 2 + 6)] = "cyan"
    for (si, sk) in [(2, 2), (6, 2)]:
        v[(si, 6, sk + 6)] = "cyan"
    # side ear blocks
    for k in (8, 9, 10):
        for j in (2, 3, 4):
            v[(-1, j, k)] = "shellgrey"; v[(9, j, k)] = "shellgrey"
    # antenna
    v[(4, 3, 14)] = "metal"; v[(4, 3, 15)] = "pink"
    # legs
    for i in (2, 3, 5, 6):
        for j in (1, 2, 3, 4):
            for k in range(0, 6):
                v[(i, j, k)] = "dark"
    return voxels_to_object("VoxelBuffy", v, 0.12)

crate = build_crate()
barrel = build_barrel()
buffy = build_buffy()

# lay them out side by side for the preview
crate.location = (-1.35, 0.55, 0)
barrel.location = (0.25, 0.9, 0)
buffy.location = (1.75, -0.25, 0)
buffy.rotation_euler = (0, 0, math.radians(162))
crate.rotation_euler = (0, 0, math.radians(-16))
barrel.rotation_euler = (0, 0, math.radians(12))

# ------------------------------------------------------------------ save each model as .glb (before adding scene props)
bpy.ops.object.select_all(action='DESELECT')
for ob in (crate, barrel, buffy):
    loc = ob.location.copy(); rot = ob.rotation_euler.copy()
    ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True)
    ob.location = loc; ob.rotation_euler = rot
    bpy.context.view_layer.update()
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# ------------------------------------------------------------------ preview scene
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.002))
ground = bpy.context.active_object; ground.name = "PreviewGround"
gm = bpy.data.materials.new("PreviewGround"); gm.use_nodes = True
gb = gm.node_tree.nodes.get("Principled BSDF"); gb.inputs["Base Color"].default_value = (0.20, 0.22, 0.26, 1); gb.inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gm)

sun_data = bpy.data.lights.new("PreviewSun", 'SUN'); sun_data.energy = 4.0; sun_data.angle = math.radians(6)
sun = bpy.data.objects.new("PreviewSun", sun_data); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(35))

cam_data = bpy.data.cameras.new("PreviewCam"); cam_data.lens = 46
cam = bpy.data.objects.new("PreviewCam", cam_data); scene.collection.objects.link(cam)
cam.location = (3.7, -6.6, 3.05)
target = Vector((0.15, 0.35, 0.78))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

world = bpy.data.worlds.new("PreviewWorld"); world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.13, 0.18, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene.world = world

scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    try:
        scene.render.engine = 'BLENDER_EEVEE'
    except Exception:
        scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.filepath = os.path.join(OUT, "voxel_models_preview.png")
try:
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)
except Exception as e:
    print("RENDER FAILED", e)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "voxel_models.blend"))
print("SAVED", os.path.join(OUT, "voxel_models.blend"))
print("DONE")
