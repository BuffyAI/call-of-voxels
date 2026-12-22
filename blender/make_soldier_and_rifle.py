"""Voxel soldier (blue + red) and voxel rifle for Voxel Warehouse 4v4. Run headless:
blender.exe -b --factory-startup -noaudio --python make_soldier_and_rifle.py -- <output_dir>
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "boot": (0.13, 0.14, 0.16), "pants": (0.22, 0.25, 0.30), "pants2": (0.18, 0.20, 0.24),
    "skin": (0.80, 0.62, 0.46), "skin2": (0.70, 0.53, 0.39),
    "visor": (0.05, 0.07, 0.10), "glove": (0.10, 0.11, 0.13),
    "vest": (0.30, 0.32, 0.36), "vest2": (0.24, 0.26, 0.30), "pack": (0.26, 0.28, 0.32),
    "blue": (0.23, 0.48, 0.84), "blue_d": (0.16, 0.36, 0.66), "blue_l": (0.40, 0.65, 0.96),
    "red": (0.84, 0.29, 0.23), "red_d": (0.62, 0.20, 0.16), "red_l": (0.96, 0.45, 0.36),
    "gun": (0.16, 0.17, 0.20), "gun2": (0.24, 0.26, 0.30), "metal": (0.50, 0.53, 0.58),
    "cyan": (0.12, 0.75, 0.95), "yellow": (0.90, 0.72, 0.12), "screen": (0.04, 0.05, 0.08),
}
MATS = {}
def material(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new("vx_" + name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0); b.inputs["Roughness"].default_value = 0.7
    m.diffuse_color = (c[0], c[1], c[2], 1.0); MATS[name] = m; return m

def voxels_to_object(name, voxels, cell):
    names = sorted(set(voxels.values())); me = bpy.data.meshes.new(name)
    for n in names: me.materials.append(material(n))
    idx = {n: i for i, n in enumerate(names)}; bm = bmesh.new()
    xs = [v[0] for v in voxels]; ys = [v[1] for v in voxels]; zs = [v[2] for v in voxels]
    ox = (min(xs) + max(xs) + 1) / 2 * cell; oy = (min(ys) + max(ys) + 1) / 2 * cell; oz = min(zs) * cell
    for (i, j, k), cn in voxels.items():
        x0 = i * cell - ox; y0 = j * cell - oy; z0 = k * cell - oz; s = cell
        faces = [
            ((0, 1, 1), ((x0, y0, z0 + s), (x0 + s, y0, z0 + s), (x0 + s, y0 + s, z0 + s), (x0, y0 + s, z0 + s))),
            ((0, 1, -1), ((x0, y0, z0), (x0, y0 + s, z0), (x0 + s, y0 + s, z0), (x0 + s, y0, z0))),
            ((1, 0, 0), ((x0 + s, y0, z0), (x0 + s, y0 + s, z0), (x0 + s, y0 + s, z0 + s), (x0 + s, y0, z0 + s))),
            ((-1, 0, 0), ((x0, y0, z0), (x0, y0, z0 + s), (x0, y0 + s, z0 + s), (x0, y0 + s, z0))),
            ((0, 1, 0), ((x0, y0 + s, z0), (x0, y0 + s, z0 + s), (x0 + s, y0 + s, z0 + s), (x0 + s, y0 + s, z0))),
            ((0, -1, 0), ((x0, y0, z0), (x0 + s, y0, z0), (x0 + s, y0, z0 + s), (x0, y0, z0 + s))),
        ]
        for (d, corners) in faces:
            if (i + d[0], j + d[1], k + d[2]) in voxels: continue
            f = bm.faces.new([bm.verts.new(p) for p in corners]); f.material_index = idx[cn]; f.smooth = False
    bm.normal_update(); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob

# ------------------------------------------------------------------ soldier
def build_soldier(team):
    T = team; D = team + "_d"; L = team + "_l"
    v = {}
    def box(i0, i1, j0, j1, k0, k1, c):
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    v[(i, j, k)] = c
    # boots and legs (front is +j)
    for (a, b) in [(1, 2), (5, 6)]:
        box(a, b, 1, 3, 0, 1, "boot")
        box(a, b, 1, 3, 2, 5, "pants")
        box(a, b, 3, 3, 2, 2, D)          # team knee stripe
        box(a, b, 1, 3, 4, 5, "pants2")
    # belt
    box(0, 7, 1, 3, 6, 6, "vest2")
    v[(3, 3, 6)] = "yellow"; v[(4, 3, 6)] = "yellow"
    # torso: team vest with chest plate and straps
    box(0, 7, 1, 3, 7, 10, T)
    box(1, 6, 3, 3, 7, 9, "vest")
    box(1, 6, 3, 3, 9, 9, "vest2")
    box(2, 5, 3, 3, 8, 8, L)            # bright chest square
    box(1, 1, 3, 3, 7, 9, D); box(6, 6, 3, 3, 7, 9, D)  # straps
    # shoulder pads
    box(-1, -1, 1, 3, 9, 10, D); box(8, 8, 1, 3, 9, 10, D)
    # arms
    box(-1, -1, 1, 3, 6, 8, T); box(8, 8, 1, 3, 6, 8, T)
    box(-1, -1, 1, 3, 5, 5, "glove"); box(8, 8, 1, 3, 5, 5, "glove")
    # backpack
    box(1, 6, 0, 0, 7, 10, "pack")
    box(2, 5, 0, 0, 9, 9, D)
    # head + helmet
    box(2, 5, 1, 3, 11, 12, "skin")
    box(2, 5, 3, 3, 11, 11, "skin2")
    box(2, 5, 3, 3, 12, 12, "visor")      # visor band
    box(1, 6, 0, 4, 13, 14, D)             # helmet
    box(2, 5, 0, 4, 15, 15, T)             # helmet top ridge
    # gun held in front right
    box(6, 6, 4, 7, 8, 9, "gun")
    box(6, 6, 8, 8, 9, 9, "metal")
    box(6, 6, 5, 5, 7, 7, "gun2")
    v[(6, 5, 9)] = "cyan"
    return voxels_to_object("VoxelSoldier" + ("Blue" if team == "blue" else "Red"), v, 0.12)

# ------------------------------------------------------------------ rifle viewmodel (points along +j)
def build_rifle():
    v = {}
    def box(i0, i1, j0, j1, k0, k1, c):
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    v[(i, j, k)] = c
    box(0, 2, 0, 3, 1, 3, "gun2")        # stock
    box(0, 2, 0, 0, 1, 3, "gun")
    box(0, 2, 4, 11, 1, 3, "gun")        # receiver
    box(0, 2, 5, 9, 4, 4, "gun2")        # top rail
    box(1, 1, 12, 16, 2, 2, "metal")     # barrel
    box(0, 2, 17, 17, 1, 3, "gun2")      # muzzle brake
    box(0, 2, 10, 13, 0, 2, "gun2")      # handguard
    box(1, 1, 8, 8, -2, 0, "gun")        # magazine
    box(1, 1, 8, 8, -2, -2, "yellow")
    box(1, 1, 2, 4, 0, 0, "gun")         # grip
    box(0, 2, 6, 6, 5, 5, "cyan")        # sight lens
    box(0, 0, 7, 10, 3, 3, "blue")       # energy cell strip on the left side
    box(2, 2, 7, 10, 3, 3, "blue")       # and on the right
    return voxels_to_object("VoxelRifle", v, 0.055)

blue = build_soldier("blue"); red = build_soldier("red"); rifle = build_rifle()

# ------------------------------------------------------------------ export .glb
for ob in (blue, red, rifle):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# ------------------------------------------------------------------ preview
blue.location = (-0.75, 0.1, 0); blue.rotation_euler = (0, 0, math.radians(200))
red.location = (0.8, 0.1, 0); red.rotation_euler = (0, 0, math.radians(160))
rifle.location = (0.0, -1.05, 0.55); rifle.rotation_euler = (math.radians(74), 0, math.radians(16)); rifle.scale = (1.3, 1.3, 1.3)

bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("PreviewGround"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.20, 0.22, 0.26, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gm)
sd = bpy.data.lights.new("PreviewSun", 'SUN'); sd.energy = 4.0; sd.angle = math.radians(6)
sun = bpy.data.objects.new("PreviewSun", sd); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), math.radians(8), math.radians(35))
cd = bpy.data.cameras.new("PreviewCam"); cd.lens = 42
cam = bpy.data.objects.new("PreviewCam", cd); scene.collection.objects.link(cam)
cam.location = (2.1, -4.4, 1.85); target = Vector((0.0, -0.2, 0.85))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.13, 0.18, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = os.path.join(OUT, "soldier_rifle_preview.png")
bpy.ops.render.render(write_still=True); print("RENDERED")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "soldier_rifle.blend")); print("SAVED"); print("DONE")
