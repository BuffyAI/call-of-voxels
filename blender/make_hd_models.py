"""High-detail voxel models for Call of Voxels (HD soldier, HD rifle, HD crate, HD barrier).
Run headless:
blender.exe -b --factory-startup -noaudio --python make_hd_models.py -- <output_dir>
Writes: VoxelSoldierHDBlue.glb, VoxelSoldierHDRed.glb, VoxelRifleHD.glb, VoxelCrateHD.glb,
VoxelBarrierHD.glb, hd_soldier_rifle_preview.png, hd_props_preview.png, hd_models.blend
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {
    "boot": (0.13, 0.14, 0.16), "boot2": (0.20, 0.22, 0.25), "dark": (0.08, 0.09, 0.11),
    "pants": (0.24, 0.27, 0.32), "pants2": (0.17, 0.19, 0.23),
    "skin": (0.82, 0.63, 0.47), "skin2": (0.68, 0.50, 0.36),
    "visor": (0.04, 0.06, 0.09), "glove": (0.10, 0.11, 0.13),
    "vest": (0.32, 0.34, 0.38), "vest2": (0.23, 0.25, 0.29), "pack": (0.29, 0.31, 0.35),
    "blue": (0.23, 0.48, 0.84), "blue_d": (0.14, 0.32, 0.62), "blue_l": (0.45, 0.70, 0.98),
    "red": (0.84, 0.29, 0.23), "red_d": (0.60, 0.18, 0.14), "red_l": (0.98, 0.48, 0.38),
    "gun": (0.13, 0.14, 0.17), "gun2": (0.21, 0.23, 0.27), "metal": (0.48, 0.51, 0.56),
    "metallight": (0.70, 0.73, 0.78), "cyan": (0.12, 0.78, 0.98), "yellow": (0.93, 0.74, 0.12),
    "wood1": (0.72, 0.50, 0.26), "wood2": (0.60, 0.40, 0.20), "wooddark": (0.40, 0.26, 0.13),
    "rope": (0.64, 0.50, 0.30), "conc": (0.62, 0.63, 0.64), "conc2": (0.52, 0.53, 0.55),
    "conc3": (0.42, 0.43, 0.45),
}
MATS = {}
def material(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new("hd_" + name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); c = PAL[name]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    b.inputs["Roughness"].default_value = 0.62 if name not in ("metal", "metallight", "gun", "gun2") else 0.38
    if name in ("metal", "metallight", "gun", "gun2"):
        b.inputs["Metallic"].default_value = 0.55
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
            ((0, -1, 0), ((x0, y0, z0), (x0, y0, z0), (x0 + s, y0, z0 + s), (x0, y0, z0 + s))),
        ]
        # fix the back face winding (y0 -> y0+s is handled by the -y face below)
        faces[5] = ((0, -1, 0), ((x0, y0, z0), (x0, y0, z0 + s), (x0 + s, y0, z0 + s), (x0 + s, y0, z0)))
        for (d, corners) in faces:
            if (i + d[0], j + d[1], k + d[2]) in voxels: continue
            f = bm.faces.new([bm.verts.new(p) for p in corners]); f.material_index = idx[cn]; f.smooth = False
    bm.normal_update(); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob

class Grid:
    def __init__(self): self.v = {}
    def box(self, i0, i1, j0, j1, k0, k1, c):
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                for k in range(k0, k1 + 1):
                    self.v[(i, j, k)] = c
    def one(self, i, j, k, c): self.v[(i, j, k)] = c

# ================================================================== HD soldier (cell 0.04, 45 voxels = 1.8 m)
def build_soldier(team):
    T = team; D = team + "_d"; L = team + "_l"
    g = Grid()
    # ---- boots (left i 2..7, right i 12..17), front is +j
    for (a, b) in [(2, 7), (12, 17)]:
        g.box(a, b, 0, 8, 0, 0, "dark")            # sole
        g.box(a, b, 0, 7, 1, 3, "boot")            # boot body
        g.box(a, b, 8, 8, 1, 2, "boot2")           # toe cap
        g.box(a, b, 7, 7, 3, 3, "boot2")           # tongue
        for li in (a + 2, a + 4):                  # laces
            g.one(li, 7, 2, "yellow")
        g.box(a, b, 0, 0, 3, 3, "boot2")           # heel counter
    # ---- legs k 4..15
    for (a, b, outer) in [(2, 7, 2), (12, 17, 17)]:
        g.box(a, b, 1, 6, 4, 15, "pants")
        g.box(a, b, 6, 6, 4, 7, "pants2")          # shin guard dark
        g.box(outer, outer, 3, 5, 7, 10, "pants2") # cargo pocket
        g.box(outer, outer, 3, 5, 10, 10, "vest2") # pocket flap
        g.box(a, b, 6, 6, 10, 12, "vest2")         # knee pad
        g.box(a + 1, b - 1, 6, 6, 11, 11, D)       # knee team stripe
        g.box(outer, outer, 3, 5, 13, 13, "dark")  # thigh strap
    # ---- hips + belt k 16..18
    g.box(1, 18, 1, 6, 16, 16, "pants2")
    g.box(1, 18, 1, 6, 17, 18, "vest2")
    g.box(9, 10, 6, 6, 17, 18, "metal")            # buckle
    g.one(9, 6, 18, "yellow"); g.one(10, 6, 18, "yellow")
    g.box(15, 17, 4, 6, 14, 17, "pack")            # hip pouch
    g.box(15, 17, 4, 6, 17, 17, "vest2")
    g.one(16, 6, 16, "metal")
    g.box(2, 4, 5, 6, 14, 16, "gun")               # holster
    g.box(2, 4, 5, 6, 16, 16, "gun2")
    # ---- torso k 19..30
    g.box(1, 18, 1, 6, 19, 30, T)
    g.box(3, 16, 6, 6, 20, 28, "vest")             # chest plate
    g.box(3, 16, 6, 6, 28, 28, "vest2")
    g.box(8, 11, 6, 6, 23, 25, L)                  # bright chest square
    g.box(8, 11, 6, 6, 22, 22, D)
    g.box(3, 3, 6, 6, 19, 28, D); g.box(16, 16, 6, 6, 19, 28, D)  # straps
    for (p0, p1) in [(4, 6), (8, 10), (12, 14)]:   # MOLLE pouches
        g.box(p0, p1, 6, 7, 19, 22, "pack")
        g.box(p0, p1, 7, 7, 22, 22, "vest2")
        g.one((p0 + p1) // 2, 7, 21, "metal")
    g.box(1, 18, 6, 6, 29, 30, "vest2")            # collar band
    # side plates
    g.box(1, 1, 2, 5, 22, 27, "vest2"); g.box(18, 18, 2, 5, 22, 27, "vest2")
    # ---- arms: right side i -2..0, left side i 19..21
    for (a, b) in [(-2, 0), (19, 21)]:
        g.box(a, b, 1, 6, 28, 30, D)              # shoulder pad
        g.box(a, b, 1, 6, 30, 30, T)              # pad rim
        g.box(a, b, 2, 5, 23, 27, T)              # upper arm
        g.box(a, b, 2, 6, 21, 21, "vest2")        # elbow pad
        g.box(a, b, 2, 5, 18, 20, T)              # forearm
        g.box(a, b, 2, 5, 17, 17, "dark")         # wrist strap
    # ---- backpack
    g.box(3, 16, -3, 0, 19, 29, "pack")
    g.box(3, 16, -3, -3, 29, 30, "vest2")          # top flap
    g.box(5, 6, -3, -3, 19, 28, "vest2"); g.box(13, 14, -3, -3, 19, 28, "vest2")  # straps
    g.box(7, 12, -3, -3, 21, 25, D)                # team panel on pack
    g.box(13, 16, -4, -4, 26, 31, "dark")          # radio
    g.box(14, 15, -4, -4, 30, 31, "metal")         # knobs
    g.box(15, 15, -4, -4, 32, 37, "metal")         # antenna
    g.one(15, -4, 38, "cyan")                      # antenna tip
    g.box(4, 9, -4, -4, 24, 27, "pants2")          # rolled mat on pack
    g.box(4, 9, -4, -4, 24, 24, "dark")
    # ---- neck
    g.box(7, 12, 2, 5, 31, 32, "skin2")
    # ---- head k 33..40
    g.box(6, 13, 1, 6, 33, 40, "skin")
    g.box(7, 12, 6, 6, 33, 34, "skin2")            # jaw shade
    g.box(8, 11, 6, 6, 34, 34, "skin2")            # mouth line
    g.box(5, 5, 2, 5, 35, 39, "skin2"); g.box(14, 14, 2, 5, 35, 39, "skin2")  # ears (mostly hidden)
    # goggles + strap
    g.box(6, 13, 6, 6, 38, 39, "visor")
    g.box(8, 11, 6, 6, 39, 39, "cyan")             # lens
    g.box(9, 10, 6, 6, 38, 38, "cyan")
    g.box(5, 5, 2, 5, 39, 39, "dark"); g.box(14, 14, 2, 5, 39, 39, "dark")   # goggle strap
    g.box(6, 6, 6, 6, 38, 39, "metal"); g.box(13, 13, 6, 6, 38, 39, "metal")  # goggle hinges
    # ---- helmet k 40..44
    g.box(4, 15, 0, 8, 40, 40, D)                  # brim (wide)
    g.box(5, 14, 0, 8, 41, 42, D)
    g.box(6, 13, 1, 7, 43, 43, T)                  # top crown
    g.box(9, 10, 1, 7, 44, 44, T)                  # top ridge
    g.box(5, 6, 2, 6, 41, 42, "vest2"); g.box(13, 14, 2, 6, 41, 42, "vest2")  # side rails
    g.box(9, 10, 8, 8, 41, 42, D)                  # front mount
    g.box(9, 10, 9, 9, 42, 42, "metal")            # lamp body
    g.one(9, 9, 42, "cyan"); g.one(10, 9, 42, "cyan")  # lamp lens
    g.box(5, 5, 0, 0, 41, 42, L); g.box(14, 14, 0, 0, 41, 42, L)  # rear reflector
    # ---- headset (left ear cup i=5, right ear cup i=14)
    g.box(4, 5, 2, 4, 35, 38, "dark"); g.box(14, 15, 2, 4, 35, 38, "dark")
    g.one(4, 3, 37, "cyan"); g.one(15, 3, 37, "cyan")
    g.box(5, 5, 4, 6, 35, 35, "dark")              # mic boom
    g.box(6, 8, 6, 7, 34, 34, "dark")
    g.box(8, 9, 7, 7, 34, 34, "metal")             # mic tip
    # ---- rifle held across the chest (pointing +i, right side) + gloved hands
    g.box(3, 15, 6, 8, 22, 24, "gun")              # receiver
    g.box(3, 15, 7, 7, 25, 25, "gun2")             # top rail
    g.box(0, 2, 6, 7, 21, 23, "gun2")              # stock
    g.box(0, 0, 6, 7, 20, 23, "dark")              # butt pad
    g.box(16, 22, 7, 7, 23, 23, "metal")           # barrel
    g.box(16, 18, 6, 8, 22, 24, "gun2")            # handguard
    g.box(22, 23, 6, 8, 22, 24, "gun2")            # muzzle brake
    g.box(8, 9, 6, 8, 18, 21, "gun")               # magazine
    g.box(8, 9, 6, 8, 18, 18, "yellow")            # mag base
    g.box(5, 6, 5, 7, 20, 21, "gun")               # grip
    g.box(10, 11, 7, 7, 26, 26, "gun2")            # rear sight
    g.one(10, 7, 27, "cyan")
    g.box(19, 19, 7, 7, 25, 26, "gun2")            # front sight
    g.box(4, 6, 7, 9, 19, 21, "glove")             # right hand on grip
    g.box(16, 18, 7, 9, 21, 23, "glove")           # left hand on handguard
    g.box(4, 6, 9, 9, 20, 20, "dark"); g.box(16, 18, 9, 9, 22, 22, "dark")  # knuckle lines
    ob = voxels_to_object("VoxelSoldierHD" + ("Blue" if team == "blue" else "Red"), g.v, 0.04)
    return ob

# ================================================================== HD rifle (cell 0.018, points along +j, centre i=3)
def build_rifle():
    g = Grid()
    # butt pad + stock
    g.box(0, 6, 0, 1, 1, 9, "dark")
    g.box(0, 6, 2, 12, 2, 8, "gun2")
    g.box(1, 5, 3, 11, 9, 10, "gun")               # cheek rest
    g.box(0, 0, 5, 9, 4, 6, "dark"); g.box(6, 6, 5, 9, 4, 6, "dark")   # stock cut-outs
    g.box(1, 5, 2, 2, 3, 7, "gun")
    g.box(2, 4, 12, 15, 5, 7, "gun")               # buffer tube
    # receiver
    g.box(0, 6, 15, 33, 4, 9, "gun")
    g.box(1, 5, 16, 32, 9, 9, "gun2")              # upper shade
    g.box(0, 0, 16, 33, 5, 8, "gun2"); g.box(6, 6, 16, 33, 5, 8, "gun2")
    g.box(6, 6, 24, 27, 7, 8, "metal")             # ejection port
    g.box(6, 6, 25, 26, 7, 7, "dark")
    g.box(7, 8, 21, 22, 8, 8, "metal")             # charging handle
    g.one(8, 21, 8, "metallight")
    g.box(1, 5, 30, 31, 5, 7, "dark")              # selector marks / stamp
    g.one(3, 23, 8, "cyan"); g.one(2, 23, 8, "cyan")  # small status light
    # trigger group
    g.box(2, 4, 20, 23, 2, 2, "gun")
    g.box(3, 3, 21, 21, 2, 3, "metal")
    g.box(2, 4, 17, 20, 0, 3, "gun")               # pistol grip
    g.box(3, 3, 17, 20, 0, 1, "dark")
    # magazine (curved forward at the bottom)
    g.box(2, 4, 26, 29, -4, 3, "gun2")
    g.box(2, 4, 27, 30, -5, -4, "gun2")
    g.box(2, 4, 27, 30, -6, -6, "dark")
    for kk in (-3, -1, 1):
        g.one(2, 28, kk, "gun"); g.one(4, 28, kk, "gun")
    g.box(2, 4, 26, 26, -4, -3, "yellow")
    # picatinny top rail with teeth
    for j in range(16, 47):
        c = "gun2" if (j // 2) % 2 == 0 else "gun"
        g.box(2, 4, j, j, 10, 10, c)
    # rear sight
    g.box(2, 4, 17, 19, 11, 12, "gun2")
    g.box(2, 2, 17, 19, 13, 13, "gun"); g.box(4, 4, 17, 19, 13, 13, "gun")
    g.box(3, 3, 18, 18, 11, 13, "metal")
    # holographic sight
    g.box(1, 5, 24, 30, 11, 11, "gun")
    g.box(1, 5, 24, 30, 12, 12, "gun2")
    g.box(1, 5, 24, 24, 12, 16, "gun2"); g.box(1, 5, 30, 30, 12, 16, "gun2")
    g.box(1, 5, 25, 29, 16, 16, "gun2")
    g.box(1, 1, 25, 29, 13, 15, "dark"); g.box(5, 5, 25, 29, 13, 15, "dark")
    g.box(2, 4, 24, 24, 13, 15, "cyan"); g.box(2, 4, 30, 30, 13, 15, "cyan")
    g.one(3, 29, 13, "cyan"); g.one(3, 25, 13, "cyan")
    g.box(2, 4, 26, 28, 11, 11, "dark")
    g.one(3, 26, 23 - 8, "gun") if False else None
    # front sight
    g.box(2, 4, 40, 41, 11, 12, "gun2")
    g.box(2, 2, 40, 41, 13, 14, "gun"); g.box(4, 4, 40, 41, 13, 14, "gun")
    g.box(3, 3, 40, 41, 13, 14, "metal")
    # handguard
    g.box(0, 6, 33, 46, 4, 9, "gun2")
    g.box(1, 5, 34, 45, 9, 9, "gun")
    for j in (35, 37, 39, 41, 43, 45):
        g.box(0, 0, j, j, 6, 7, "dark"); g.box(6, 6, j, j, 6, 7, "dark")
        g.box(j - 30 + 2, j - 30 + 2, 34, 45, 9, 9, "gun") if False else None
    g.box(2, 4, 34, 46, 3, 3, "gun")               # bottom rail
    g.box(1, 5, 36, 44, 3, 3, "gun2")
    g.box(0, 0, 37, 43, 8, 8, "cyan"); g.box(6, 6, 37, 43, 8, 8, "cyan")  # side accent strips
    g.box(0, 1, 36, 44, 4, 4, "gun"); g.box(5, 6, 36, 44, 4, 4, "gun")
    # vertical foregrip
    g.box(2, 4, 40, 42, -1, 3, "gun")
    g.box(3, 3, 41, 41, -1, 2, "dark")
    g.box(2, 4, 40, 42, -2, -2, "gun2")
    # sling mounts
    g.box(0, 1, 2, 3, 9, 10, "metal"); g.box(5, 6, 2, 3, 9, 10, "metal")
    g.box(0, 1, 44, 45, 5, 6, "metal"); g.box(5, 6, 44, 45, 5, 6, "metal")
    # gas block + barrel + muzzle brake
    g.box(2, 4, 47, 49, 5, 9, "gun")
    g.box(3, 3, 47, 53, 8, 8, "metal")             # gas tube
    g.box(2, 4, 46, 55, 6, 7, "metal")
    g.box(1, 5, 52, 53, 5, 8, "gun2")              # barrel band
    g.box(1, 5, 55, 59, 5, 8, "gun2")              # muzzle brake
    g.box(1, 1, 57, 58, 6, 7, "dark"); g.box(5, 5, 57, 58, 6, 7, "dark")
    g.box(3, 3, 57, 58, 5, 5, "dark")
    g.box(2, 4, 60, 60, 6, 7, "dark")              # bore
    return voxels_to_object("VoxelRifleHD", g.v, 0.018)

# ================================================================== HD crate (cell 0.075, 16^3 = 1.2 m)
def build_crate():
    g = Grid(); N = 15
    for i in range(16):
        for j in range(16):
            for k in range(16):
                if not (i in (0, N) or j in (0, N) or k in (0, N)): continue
                edges = (i in (0, N)) + (j in (0, N)) + (k in (0, N))
                c = None
                if edges >= 2:
                    c = "wooddark"                                    # frame beams
                    if (i in (0, N) and j in (0, N)) or (k in (0, N) and (i in (0, N) or j in (0, N))):
                        c = "wooddark"
                elif k in (0, N):
                    c = "wood1" if ((j // 2) % 2 == 0) else "wood2"  # top/bottom planks
                elif i in (0, N):
                    c = "wood1" if ((j // 2 + k // 3) % 2 == 0) else "wood2"
                else:
                    c = "wood2" if ((i // 2 + k // 3) % 2 == 0) else "wood1"
                g.v[(i, j, k)] = c
    # metal corner brackets with rivets
    for (ci, cj) in [(0, 0), (N, 0), (0, N), (N, N)]:
        for k in (0, 1, N - 1, N):
            g.v[(ci, cj, k)] = "metallight"
    for (a, b) in [((0, 0), (N, 0)), ((0, N), (N, N))]:  # top/bottom front+back rails
        for k in (0, N):
            for u in (2, 4, 11, 13):
                g.v[(u, a[1], k)] = "metal"; g.v[(u, b[1], k)] = "metal"
    for (ci, cj) in [(0, 0), (N, 0), (0, N), (N, N)]:
        g.v[(ci, cj, 2)] = "metal"; g.v[(ci, cj, N - 2)] = "metal"
    # diagonal X braces on the 4 sides
    for u in range(2, N - 1):
        for k in range(2, N - 1):
            if (u + k) % (N - 3) in (0, 1) or (u - k) % (N - 3) in (0, 1):
                g.v[(0, u, k)] = "wooddark"; g.v[(N, u, k)] = "wooddark"
                g.v[(u, 0, k)] = "wooddark"; g.v[(u, N, k)] = "wooddark"
    # steel latch plates + lock on the front and back
    for j in (0, N):
        g.box(7, 8, j, j, 4, 11, "metal")
        g.box(7, 8, j, j, 4, 4, "metallight"); g.box(7, 8, j, j, 11, 11, "metallight")
        g.one(7, j, 7, "dark"); g.one(8, j, 7, "dark"); g.one(7, j, 8, "dark"); g.one(8, j, 8, "dark")
        g.one(7, j, 10, "yellow"); g.one(8, j, 10, "yellow")
    # rope handles on left and right
    for i in (0, N):
        for u in (5, 6, 9, 10):
            g.v[(i, u, 9)] = "rope"; g.v[(i, u, 10)] = "rope"
        g.v[(i, 5, 11)] = "rope"; g.v[(i, 10, 11)] = "rope"
        g.v[(i, 5, 8)] = "rope"; g.v[(i, 10, 8)] = "rope"
    # painted yellow warning band across the top planks on the sides
    for i in range(3, 13):
        if i not in (7, 8):
            g.v[(i, 0, 13)] = "yellow"; g.v[(i, N, 13)] = "yellow"
    # rivets on the top face corners
    for (ci, cj) in [(2, 2), (N - 2, 2), (2, N - 2), (N - 2, N - 2)]:
        g.v[(ci, cj, N)] = "metal"
    return voxels_to_object("VoxelCrateHD", g.v, 0.075)

# ================================================================== HD concrete barrier (cell 0.06, 36 x 8 x 16)
def build_barrier():
    g = Grid(); L = 35
    def half(j, k):
        if k <= 5: return j, 7          # wide base
        if k <= 11: return 1, 6          # mid slope
        return 2, 5                      # top
    for k in range(16):
        j0, j1 = half(3, k)
        for j in range(j0, j1 + 1):
            for i in range(L + 1):
                # chipped corners
                if (i <= 1 and k >= 14) or (i >= L - 1 and k >= 15) or (k == 0 and i in (0, L)):
                    continue
                c = "conc" if ((i + j + k) % 5) else "conc2"
                if j in (j0, j1) or k in (0, 15): c = "conc2"
                if k in (0, 1): c = "conc3" if j in (j0, j1) else "conc2"
                g.v[(i, j, k)] = c
    # chipped notch detail
    for (ci, ck) in [(4, 15), (17, 15), (29, 14), (12, 0)]:
        for dj in range(0, 2):
            g.v.pop((ci, 2 + dj, ck), None); g.v.pop((ci + 1, 2 + dj, ck), None)
        g.v[(ci, 2, ck - 1)] = "conc3"
    # hazard stripes on both top slopes (k 12..14)
    for i in range(2, L - 1):
        for k in (12, 13, 14):
            if ((i + k) % 8) < 4:
                for j in (2, 5):
                    if (i, j, k) in g.v: g.v[(i, j, k)] = "yellow" if ((i + k) % 8) < 2 else "dark"
    # steel rebar lifting loops
    for base in (6, 26):
        for i in range(base, base + 4):
            g.v[(i, 3, 16)] = "metal"; g.v[(i, 4, 16)] = "metal"
        g.v[(base, 3, 17)] = "metal"; g.v[(base, 4, 17)] = "metal"
        g.v[(base + 3, 3, 17)] = "metal"; g.v[(base + 3, 4, 17)] = "metal"
        g.v[(base + 1, 3, 17)] = "metal"; g.v[(base + 2, 3, 17)] = "metal"
    # drain slots along the base + reflector dots
    for i in range(4, L - 3, 6):
        for j in (0, 7):
            if (i, j, 3) in g.v:
                g.v[(i, j, 3)] = "dark"; g.v[(i + 1, j, 3)] = "dark"
    for i in (3, 18, 32):
        g.v[(i, 1, 12)] = "cyan"; g.v[(i, 6, 12)] = "cyan"
    # dark rubber feet
    for i in (2, 11, 23, 33):
        g.v[(i, 1, 0)] = "dark"; g.v[(i, 6, 0)] = "dark"
    return voxels_to_object("VoxelBarrierHD", g.v, 0.06)

blue = build_soldier("blue"); red = build_soldier("red"); rifle = build_rifle()
crate = build_crate(); barrier = build_barrier()
MODELS = [blue, red, rifle, crate, barrier]
for ob in MODELS:
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, ob.name + ".glb"), export_format='GLB', use_selection=True)
    print("EXPORTED", ob.name, len(ob.data.polygons), "faces")

# ================================================================== previews
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.002)); ground = bpy.context.active_object
gm = bpy.data.materials.new("PreviewGround"); gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.16, 0.18, 0.22, 1)
gm.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.9
ground.data.materials.append(gm)
sd = bpy.data.lights.new("KeySun", 'SUN'); sd.energy = 1.6; sd.angle = math.radians(8)
sun = bpy.data.objects.new("KeySun", sd); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(35))
sd2 = bpy.data.lights.new("FillSun", 'SUN'); sd2.energy = 0.7; sd2.angle = math.radians(20)
fill = bpy.data.objects.new("FillSun", sd2); scene.collection.objects.link(fill); fill.rotation_euler = (math.radians(60), 0, math.radians(-120))
cd = bpy.data.cameras.new("PrevCam"); cd.lens = 40
cam = bpy.data.objects.new("PrevCam", cd); scene.collection.objects.link(cam); scene.camera = cam
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.13, 0.19, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene.world = w
scene.render.resolution_x = 1000; scene.render.resolution_y = 620
scene.view_settings.view_transform = 'Standard'
try: scene.render.engine = 'BLENDER_EEVEE'
except Exception: scene.render.engine = 'BLENDER_EEVEE_NEXT'

def look(loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

# --- preview 1: soldiers + rifle
blue.location = (-1.05, 0.25, 0); blue.rotation_euler = (0, 0, math.radians(24))
red.location = (1.05, 0.25, 0); red.rotation_euler = (0, 0, math.radians(-24))
rifle.location = (0.0, -1.25, 0.62); rifle.rotation_euler = (math.radians(72), 0, math.radians(18)); rifle.scale = (1.55, 1.55, 1.55)
crate.hide_render = True; barrier.hide_render = True
look((0.55, -5.0, 1.85), (0.0, -0.15, 0.92))
scene.render.filepath = os.path.join(OUT, "hd_soldier_rifle_preview.png")
try:
    bpy.ops.render.render(write_still=True); print("RENDERED soldier preview")
except Exception as e:
    print("RENDER FAILED 1", e)

# --- preview 2: crate + barrier
rifle.scale = (1.55, 1.55, 1.55)
for ob in (blue, red, rifle): ob.hide_render = True
crate.hide_render = False; barrier.hide_render = False
crate.location = (-0.95, -0.35, 0); crate.rotation_euler = (0, 0, math.radians(-24))
barrier.location = (0.75, 0.95, 0); barrier.rotation_euler = (0, 0, math.radians(8))
look((2.35, -5.2, 2.55), (0.1, 0.25, 0.62))
scene.render.filepath = os.path.join(OUT, "hd_props_preview.png")
try:
    bpy.ops.render.render(write_still=True); print("RENDERED props preview")
except Exception as e:
    print("RENDER FAILED 2", e)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "hd_models.blend")); print("SAVED"); print("DONE")
