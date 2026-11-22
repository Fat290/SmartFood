"""Builds the Japandi kitchen for Smart Food Guardian, exports it and bakes its lighting.

Outputs, both read by src/components/canvas/KitchenScene.tsx:
  public/models/kitchen_scene.glb      geometry, materials, detail textures, two UV sets
  public/models/kitchen_lightmap.jpg   Cycles-baked sun + sky lighting for the second UV set

Run inside Blender 4.2+ (Scripting tab, the Blender MCP, or `blender -b --python scripts/build_kitchen_scene.py`).
It creates or refills the scene "SFG_Kitchen" and leaves every other scene in the file alone.

All numbers are in the web app's coordinates: metres, Y up, +Z towards the open front of the room,
x -5..5, z -3..4. KitchenScene.tsx (VIEWS, PINS, DOORS) relies on the same numbers and on the object names
Fridge_Door_L / Fridge_Door_R, whose origins are the door hinges.
"""

from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SCENE = "SFG_Kitchen"
PREFIX = "SFG_"  # meshes, materials, images, lights and worlds owned by this script; rebuilt on every run
OUT = Path(__file__).resolve().parent.parent / "public" / "models" / "kitchen_scene.glb"
LIGHTMAP_SIZE = 2048
LIGHTMAP_RANGE = 3.0  # the JPEG stores lighting / LIGHTMAP_RANGE; KitchenScene.tsx multiplies it back

# name: (sRGB hex, roughness, metallic, emission strength)
MATERIALS = {
    "Wall": ("#f6f4f0", 0.9, 0, 0),
    "Tiles": ("#f0eeea", 0.5, 0, 0),
    "Walnut": ("#5e4a3d", 0.6, 0, 0),
    # Black base + emission below the web scene's Bloom threshold (1.1): the panes glow but do not haze
    "Window_Glow": ("#fff0cf", 0.9, 0, 0.95),
    "Sage": ("#79a488", 0.6, 0, 0),
    "Mint": ("#a9cdb6", 0.6, 0, 0),
    "Cab_White": ("#f1eee9", 0.5, 0, 0),
    "Plinth": ("#33413a", 0.7, 0, 0),
    "Black": ("#1f2421", 0.4, 0, 0),
    "Stone": ("#c6c0c4", 0.3, 0, 0),
    "Steel": ("#9a9ea3", 0.3, 1.0, 0),
    "Liner": ("#f4f5f5", 0.4, 0, 0),
    "Shelf": ("#dfe9ea", 0.2, 0, 0),
    "Black_Glass": ("#0b0c0d", 0.08, 0, 0),
    "Burner_Red": ("#ff4a2e", 0.5, 0, 3),
    "Burner_Off": ("#3a3d40", 0.3, 0, 0),
    "LED": ("#ffdfa8", 0.5, 0, 6),  # the one Bloom source: warm strip under the island worktop
    "Slat": ("#6f9c82", 0.6, 0, 0),
    "Wood": ("#96664a", 0.55, 0, 0),
    "Oak": ("#c89d74", 0.55, 0, 0),
    "Cork": ("#d8bc94", 0.95, 0, 0),
    "Paper": ("#f8f6f2", 0.8, 0, 0),
    "Cell": ("#e6e0d6", 0.8, 0, 0),
    "Note_Yellow": ("#ffdfa8", 0.8, 0, 0),
    "Note_Mint": ("#a9c4b2", 0.8, 0, 0),
    "Fresh": ("#3d8b5e", 0.7, 0, 0),
    "Semi": ("#d98a2b", 0.7, 0, 0),
    "Rotten": ("#c84b4b", 0.7, 0, 0),
    "Ceramic": ("#f8f6f2", 0.25, 0, 0),
    "Amber": ("#c98a4b", 0.2, 0, 0),
    "Plate_Sand": ("#e9d8c0", 0.3, 0, 0),
    "Plate_Mint": ("#a9c4b2", 0.3, 0, 0),
    "Plate_Pink": ("#e8b7a8", 0.3, 0, 0),
    "Leaf_A": ("#5a8a4a", 0.7, 0, 0),
    "Leaf_B": ("#7fae62", 0.7, 0, 0),
    "Pot_Clay": ("#c98a6a", 0.8, 0, 0),
    "Fruit_Red": ("#c8452f", 0.4, 0, 0),
    "Fruit_Orange": ("#e08a2b", 0.5, 0, 0),
    "Fruit_Yellow": ("#e6b93a", 0.5, 0, 0),
    "Fruit_Green": ("#7fa650", 0.45, 0, 0),
    "Bottle_Green": ("#2f5a3c", 0.15, 0, 0),
    "Pancake": ("#dba968", 0.7, 0, 0),
    "Subway": ("#f4f2ee", 0.25, 0, 0),
    "Rug": ("#cfd9cc", 0.95, 0, 0),
    "Under_Light": ("#ffe6bd", 0.5, 0, 3),
    "Screen": ("#bfe6d2", 0.3, 0, 1.0),
}

# Surface detail: material -> (greyscale texture, metres per repeat). The texture multiplies the colour above,
# so one image serves several materials. The first UV set is a world-space box projection (Part.finish), which
# keeps the detail the same size on every object and lets the tile joints land on the room's 0.5 m grid.
TEXTURED = {
    "Wall": ("plaster", 2.0),
    "Sage": ("plaster", 1.5),
    "Mint": ("plaster", 1.5),
    "Cab_White": ("grain_soft", 0.7),
    "Stone": ("granite", 0.9),
    "Steel": ("brushed", 1.0),
    "Walnut": ("grain", 0.6),
    "Wood": ("grain", 0.5),
    "Oak": ("grain", 0.6),
    "Tiles": ("tiles", 2.0),
    "Cork": ("granite", 0.3),
    "Slat": ("terrazzo", 0.5),
    "Subway": ("subway", 0.3),
    "Rug": ("plaster", 0.6),
}

_materials = {}
_images = {}


def linear(hex_colour):
    """sRGB hex to the linear RGBA Blender's shader inputs expect."""

    def channel(pair):
        v = int(pair, 16) / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    h = hex_colour.lstrip("#")
    return (channel(h[0:2]), channel(h[2:4]), channel(h[4:6]), 1.0)


def srgb(values):
    """Linear array to sRGB-encoded, the form 8-bit images are stored in."""
    return np.where(values <= 0.0031308, values * 12.92, 1.055 * np.maximum(values, 0) ** (1 / 2.4) - 0.055)


def noise(size, seed, falloff, stretch=(1.0, 1.0)):
    """Tileable noise in 0..1: white noise low-passed in the frequency domain, so it wraps by construction.
    stretch = (along V, along U): a large value smears the pattern along that axis."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None] * stretch[0]
    fx = np.fft.fftfreq(size)[None, :] * stretch[1]
    freq = np.sqrt(fx * fx + fy * fy)
    freq[0, 0] = 1
    field = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((size, size))) / freq**falloff))
    field -= field.min()
    return field / field.max()


def granite():  # worktops: mottled grey stone with pale and dark flecks
    fine = noise(512, 2, 0.3)
    blotch = 0.55 * noise(512, 1, 1.5) + 0.45 * noise(512, 3, 0.9)
    t = 0.55 + 0.45 * (blotch - blotch.min()) / (blotch.max() - blotch.min())
    t[fine > np.quantile(fine, 0.94)] = 1.0
    t[fine < np.quantile(fine, 0.05)] *= 0.72
    return t


def terrazzo():  # island slats: flat colour with dark chips
    chips = noise(512, 11, 0.8)
    t = np.full((512, 512), 0.97)
    t[chips > np.quantile(chips, 0.92)] = 0.5
    return t


def grain(low):  # wood: streaks running along V
    g = 0.65 * noise(512, 4, 1.3, (18, 1)) + 0.35 * noise(512, 5, 0.7, (40, 1))
    g = (g - g.min()) / (g.max() - g.min())
    return low + (1 - low) * g


def tiles():  # 4 x 4 floor tiles per repeat: a tone per tile, stone mottling, thin joints
    size, n = 1024, 4
    cell = size // n
    t = np.kron(np.random.default_rng(8).uniform(0.92, 1.0, (n, n)), np.ones((cell, cell)))
    t *= 0.92 + 0.08 * noise(size, 9, 1.5)
    joint = np.zeros(size, bool)
    for k in range(n):
        joint[k * cell : k * cell + 2] = True
        joint[(k + 1) * cell - 2 : (k + 1) * cell] = True
    t[joint[:, None] | joint[None, :]] = 0.82
    return t


def subway():  # splashback: 15 x 7.5 cm tiles in a half-offset bond (the repeat is 30 cm)
    t = np.full((512, 512), 1.0)
    for row in range(4):
        y = row * 128
        t[y : y + 3, :] = 0.8
        for x in (0, 256):
            x = (x + (128 if row % 2 else 0)) % 512
            t[y : y + 128, x : x + 3] = 0.8
    return t


TEXTURES = {
    "subway": subway,
    "granite": granite,
    "terrazzo": terrazzo,
    "grain": lambda: grain(0.72),
    "grain_soft": lambda: grain(0.93),
    "brushed": lambda: 0.85 + 0.15 * noise(512, 6, 0.6, (80, 1)),
    "plaster": lambda: 0.96 + 0.04 * noise(512, 7, 1.0),
    "tiles": tiles,
}


def texture(name):
    """8-bit greyscale image holding the linear multiplier TEXTURES[name] computes."""
    if name not in _images:
        values = np.clip(TEXTURES[name](), 0, 1)
        size = values.shape[0]
        rgba = np.ones((size, size, 4), np.float32)
        rgba[..., :3] = srgb(values)[..., None]
        image = bpy.data.images.new(PREFIX + name, size, size, alpha=False)
        image.pixels.foreach_set(rgba.ravel())
        image.pack()
        _images[name] = image
    return _images[name]


def material(name):
    if name not in _materials:
        colour, roughness, metallic, emission = MATERIALS[name]
        mat = bpy.data.materials.new(PREFIX + name)
        if mat.node_tree is None:  # before Blender 5 a new material starts without nodes
            mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")  # by type: node names are localised
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1) if name == "Window_Glow" else linear(colour)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission:
            bsdf.inputs["Emission Color"].default_value = linear(colour)
            bsdf.inputs["Emission Strength"].default_value = emission
        if name in TEXTURED:  # Base Color = texture x colour; the glTF exporter writes this as texture + factor
            image = nodes.new("ShaderNodeTexImage")
            image.image = texture(TEXTURED[name][0])
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            sockets = {s.identifier: s for s in mix.inputs}
            sockets["Factor_Float"].default_value = 1.0
            sockets["B_Color"].default_value = linear(colour)
            links.new(image.outputs["Color"], sockets["A_Color"])
            links.new(next(s for s in mix.outputs if s.identifier == "Result_Color"), bsdf.inputs["Base Color"])
        mat.diffuse_color = linear(colour)  # solid-mode viewport colour
        _materials[name] = mat
    return _materials[name]


def b3(p):
    """App point (x, y up, z front) to Blender (x, y back, z up)."""
    return Vector((p[0], -p[2], p[1]))


class Part:
    """One exported object. Geometry is given in world app coordinates; `origin` becomes the object origin."""

    def __init__(self, name, origin=(0, 0, 0)):
        self.name = name
        self.origin = b3(origin)
        self.bm = bmesh.new()
        self.slots = []

    def _paint(self, verts, mat, smooth=""):
        if mat not in self.slots:
            self.slots.append(mat)
        index = self.slots.index(mat)
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = index
            # "sides": only the quads of a cylinder, so its caps keep a hard rim
            f.smooth = smooth == "all" or (smooth == "sides" and len(f.verts) == 4)
        return faces

    def box(self, a, b, mat, bevel=0.0):
        lo, hi = b3(a), b3(b)
        size = (abs(hi.x - lo.x), abs(hi.y - lo.y), abs(hi.z - lo.z), 1)
        matrix = Matrix.Translation((lo + hi) / 2 - self.origin) @ Matrix.Diagonal(size)
        faces = self._paint(bmesh.ops.create_cube(self.bm, size=1, matrix=matrix)["verts"], mat)
        if bevel:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5)

    def rod(self, p0, p1, r, mat, r_top=None, seg=12):
        """Cylinder (or cone frustum) from p0 to p1; r is the radius at p0."""
        a, b = b3(p0), b3(p1)
        turn = Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4()
        verts = bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            cap_tris=False,
            segments=seg,
            radius1=r,
            radius2=r if r_top is None else r_top,
            depth=(b - a).length,
            matrix=Matrix.Translation((a + b) / 2 - self.origin) @ turn,
        )["verts"]
        self._paint(verts, mat, "sides")

    def cyl(self, base, r, h, mat, r_top=None, seg=20):
        """Upright cylinder standing on `base`."""
        self.rod(base, (base[0], base[1] + h, base[2]), r, mat, r_top, seg)

    def ball(self, centre, r, mat, seg=12):
        matrix = Matrix.Translation(b3(centre) - self.origin)
        verts = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=seg // 2 + 2, radius=r, matrix=matrix)["verts"]
        self._paint(verts, mat, "all")

    def quad(self, corners, mat):
        """One face from four local Blender-space points, counter-clockwise seen from its front."""
        verts = [self.bm.verts.new(c) for c in corners]
        self.bm.faces.new(verts)
        self._paint(verts, mat)

    def foliage(self, centre, radius, count, seed):
        """A bush of flat diamond leaves pointing up and out from `centre`."""
        rng = np.random.default_rng(seed)
        c = b3(centre) - self.origin
        for k in range(count):
            out = Vector(rng.normal(size=3))
            out.z = abs(out.z) * 1.2 + 0.2
            out.normalize()
            tip = c + out * radius * rng.uniform(0.55, 1.0)
            along = (out + Vector((0, 0, 0.35))).normalized()
            side = along.cross(Vector(rng.normal(size=3))).normalized()
            length = radius * rng.uniform(0.5, 0.75)
            half = side * length * 0.24
            mid = tip - along * length * 0.5
            self.quad([tip - along * length, mid + half, tip, mid - half], "Leaf_A" if k % 3 else "Leaf_B")

    def finish(self, scene):
        mesh = bpy.data.meshes.new(PREFIX + self.name)
        self.bm.normal_update()
        uv = self.bm.loops.layers.uv.new("UVMap")
        for f in self.bm.faces:  # world-space box projection, scaled per material (see TEXTURED)
            size = TEXTURED.get(self.slots[f.material_index], ("", 1.0))[1]
            ax, ay, az = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
            for loop in f.loops:
                w = loop.vert.co + self.origin
                u, v = (w.x, w.y) if az >= ax and az >= ay else (w.x, w.z) if ay >= ax else (w.y, w.z)
                loop[uv].uv = (u / size, v / size)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for name in self.slots:
            mesh.materials.append(material(name))
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = self.origin
        scene.collection.objects.link(obj)


def handle(part, x, y0, y1, z):
    """Slim black bar, 2 cm proud of a front that faces +z."""
    part.box((x - 0.006, y0, z), (x + 0.006, y1, z + 0.02), "Black")


def herb(part, x, y, z, r, seed):
    """White pot with a leafy bush."""
    part.cyl((x, y, z), r * 0.75, r * 1.5, "Ceramic", r_top=r)
    part.foliage((x, y + r * 1.7, z), r * 1.9, 46, seed)


# --- Room shell: floor slab and the two walls away from the camera (cut-away dollhouse) -----------------


def room():
    p = Part("Room")
    wx0, wx1, wy0, wy1 = -4.3, 1.9, 1.15, 2.8  # window opening in the back wall, above the worktop
    p.box((-5.15, -0.2, -3.15), (5, -0.004, 4), "Wall")  # slab
    p.box((-5.15, -0.004, -3.15), (-5, 3.2, 4), "Wall")  # left wall
    p.box((-5, -0.004, -3.15), (wx0, 3.2, -3), "Wall")  # back wall, four pieces around the opening
    p.box((wx1, -0.004, -3.15), (5, 3.2, -3), "Wall")
    p.box((wx0, -0.004, -3.15), (wx1, wy0, -3), "Wall")
    p.box((wx0, wy1, -3.15), (wx1, 3.2, -3), "Wall")

    p.box((wx0 - 0.05, wy0 - 0.03, -3.0), (wx1 + 0.05, wy0, -2.9), "Walnut")  # window sill
    p.box((-5, 0, -2.34), (-4.985, 0.08, 4), "Cab_White")  # skirting along the left wall
    p.box((-2.6, 0, -2.2), (0.2, 0.012, -1.5), "Rug")  # runner in front of the sink
    for x in (-2.45, 0.0):
        p.box((x, 0.012, -2.2), (x + 0.05, 0.014, -1.5), "Cab_White")
    p.rod((-5, 2.3, -1.6), (-4.975, 2.3, -1.6), 0.2, "Black", seg=28)  # wall clock
    p.rod((-4.975, 2.3, -1.6), (-4.97, 2.3, -1.6), 0.18, "Paper", seg=28)
    p.box((-4.97, 2.3, -1.606), (-4.966, 2.43, -1.594), "Black")
    p.box((-4.97, 2.294, -1.6), (-4.966, 2.306, -1.5), "Black")
    for z, mat in ((2.9, "Plate_Mint"), (3.4, "Plate_Sand")):  # two framed prints
        p.box((-5, 1.5, z), (-4.975, 2.0, z + 0.4), "Walnut")
        p.box((-4.975, 1.54, z + 0.04), (-4.972, 1.96, z + 0.36), mat)

    bar = 0.07
    p.box((wx0, wy0, -3.14), (wx1, wy0 + bar, -2.96), "Walnut")
    p.box((wx0, wy1 - bar, -3.14), (wx1, wy1, -2.96), "Walnut")
    p.box((wx0, wy0, -3.14), (wx0 + bar, wy1, -2.96), "Walnut")
    p.box((wx1 - bar, wy0, -3.14), (wx1, wy1, -2.96), "Walnut")
    for k in range(1, 6):  # grid of muntins: 6 columns, 3 rows
        x = wx0 + k * (wx1 - wx0) / 6
        p.box((x - 0.022, wy0, -3.1), (x + 0.022, wy1, -3.0), "Walnut")
    for k in range(1, 3):
        y = wy0 + k * (wy1 - wy0) / 3
        p.box((wx0, y - 0.022, -3.1), (wx1, y + 0.022, -3.0), "Walnut")
    return p


def window_glass():
    p = Part("Window_Glass")  # its own object: the bake switches off its shadow so the sun gets through
    p.box((-4.3, 1.15, -3.07), (1.9, 2.8, -3.05), "Window_Glow")
    return p


def floor():
    p = Part("Floor")  # one quad; the 0.5 m tiles and their joints are in the "tiles" texture
    p.quad([b3(c) for c in ((-5, 0, 4), (5, 0, 4), (5, 0, -3), (-5, 0, -3))], "Tiles")
    return p


# --- Back wall: base run with the sink under the window, fridge niche, base and wall cabinets ------------


def cabinets():
    p = Part("Cabinets")
    back, front = -3.0, -2.4
    p.box((2.4, 0, back), (2.53, 2.3, -2.36), "Sage")  # tall panels either side of the fridge
    p.box((3.47, 0, back), (3.5, 2.3, -2.36), "Sage")
    p.box((2.53, 1.94, back), (3.47, 2.3, front), "Cab_White")  # cabinet over the fridge
    for x in (2.54, 3.005):
        p.box((x, 1.95, front), (x + 0.455, 2.29, front + 0.02), "Cab_White", 0.004)
    handle(p, 2.95, 1.98, 2.1, front + 0.02)
    handle(p, 3.05, 1.98, 2.1, front + 0.02)

    p.box((3.5, 0.1, back), (5.0, 0.88, front), "Sage")  # base run right of the fridge
    p.box((3.5, 0, back), (5.0, 0.1, front - 0.05), "Plinth")
    p.box((3.48, 0.88, back), (5.0, 0.92, -2.34), "Stone", 0.006)
    p.box((3.5, 1.5, back), (5.0, 2.3, -2.66), "Cab_White")  # wall run
    for k in range(3):
        x = 3.5 + k * 0.5
        p.box((x + 0.008, 0.12, front), (x + 0.492, 0.87, front + 0.02), "Sage", 0.004)
        handle(p, x + 0.44, 0.58, 0.8, front + 0.02)
        p.box((x + 0.008, 1.51, -2.66), (x + 0.492, 2.29, -2.64), "Cab_White", 0.004)
        handle(p, x + 0.44, 1.56, 1.78, -2.64)
    p.box((2.4, 2.3, back), (3.5, 2.45, -2.36), "Mint")  # crown band
    p.box((3.5, 2.3, back), (5.0, 2.45, -2.64), "Mint")

    p.box((3.9, 0.92, -2.9), (4.1, 0.95, -2.6), "Black")  # coffee maker
    p.box((3.92, 0.95, -2.9), (4.08, 1.27, -2.8), "Steel", 0.006)
    p.box((3.92, 1.2, -2.8), (4.08, 1.27, -2.62), "Steel", 0.006)
    p.cyl((4.0, 0.95, -2.7), 0.06, 0.13, "Black_Glass")
    herb(p, 4.68, 0.92, -2.72, 0.075, 21)

    p.box((-5, 0.1, back), (2.4, 0.88, front), "Sage")  # base run under the window
    p.box((-5, 0, back), (2.4, 0.1, front - 0.05), "Plinth")
    width = 7.4 / 12
    for k in range(12):
        x = -5 + k * width
        if k == 11:  # built-in oven next to the fridge
            oven(p, x + 0.008, x + width - 0.008, front)
            continue
        p.box((x + 0.008, 0.12, front), (x + width - 0.008, 0.87, front + 0.02), "Sage", 0.004)
        handle(p, x + (0.07 if k % 2 else width - 0.07), 0.58, 0.8, front + 0.02)
    sx0, sx1, sz0, sz1 = -1.65, -0.95, -2.86, -2.5  # sink cut-out: the worktop is four slabs around it
    p.box((-5, 0.88, back), (sx0, 0.92, -2.34), "Stone")
    p.box((sx1, 0.88, back), (2.42, 0.92, -2.34), "Stone")
    p.box((sx0, 0.88, back), (sx1, 0.92, sz0), "Stone")
    p.box((sx0, 0.88, sz1), (sx1, 0.92, -2.34), "Stone")
    p.box((sx0, 0.74, sz0), (sx1, 0.75, sz1), "Stone")  # basin, cut from the same stone as in the reference
    p.box((sx0, 0.75, sz0), (sx0 + 0.01, 0.915, sz1), "Stone")
    p.box((sx1 - 0.01, 0.75, sz0), (sx1, 0.915, sz1), "Stone")
    p.box((sx0, 0.75, sz0), (sx1, 0.915, sz0 + 0.01), "Stone")
    p.box((sx0, 0.75, sz1 - 0.01), (sx1, 0.915, sz1), "Stone")
    p.rod((-1.3, 0.92, -2.93), (-1.3, 1.22, -2.93), 0.014, "Steel")  # tap
    p.rod((-1.3, 1.22, -2.93), (-1.3, 1.25, -2.74), 0.012, "Steel")
    p.rod((-1.3, 1.25, -2.74), (-1.3, 1.2, -2.74), 0.012, "Steel")
    p.ball((-1.3, 1.22, -2.93), 0.016, "Steel", seg=8)
    for k, (x, r) in enumerate(((-3.5, 0.08), (-3.05, 0.065), (-2.7, 0.075))):  # herbs along the sill
        herb(p, x, 0.92, -2.76, r, 30 + k)
    p.cyl((0.5, 0.92, -2.6), 0.07, 0.008, "Ceramic")  # cup and saucer
    p.cyl((0.5, 0.928, -2.6), 0.035, 0.06, "Ceramic", r_top=0.045)
    p.box((1.55, 0.92, -2.97), (1.95, 1.2, -2.95), "Oak", 0.006)  # chopping board against the wall

    p.box((-5, 0.92, back), (2.4, 1.12, back + 0.008), "Subway")  # splashbacks
    p.box((3.5, 0.92, back), (5.0, 1.5, back + 0.008), "Subway")
    p.box((3.52, 1.485, -2.9), (4.98, 1.5, -2.86), "Under_Light")  # strip under the wall cabinets
    p.cyl((-1.3, 0.75, -2.68), 0.03, 0.003, "Steel")  # sink drain
    p.cyl((-0.85, 0.92, -2.9), 0.03, 0.12, "Plate_Mint")  # soap dispenser
    p.rod((-0.85, 1.04, -2.9), (-0.85, 1.1, -2.9), 0.006, "Steel")
    p.box((-0.87, 1.09, -2.9), (-0.82, 1.1, -2.86), "Steel")
    p.box((-0.75, 0.92, -2.9), (-0.25, 0.935, -2.55), "Cab_White", 0.004)  # drying rack with plates on edge
    for x, mat in ((-0.65, "Ceramic"), (-0.57, "Plate_Sand"), (-0.49, "Ceramic"), (-0.41, "Plate_Mint")):
        p.rod((x, 1.035, -2.72), (x + 0.012, 1.035, -2.72), 0.1, mat, seg=20)
    p.cyl((0.95, 0.92, -2.68), 0.085, 0.16, "Steel", r_top=0.06)  # kettle
    p.cyl((0.95, 1.08, -2.68), 0.06, 0.015, "Black")
    p.ball((0.95, 1.105, -2.68), 0.014, "Black", seg=8)
    p.rod((0.88, 1.0, -2.68), (0.8, 1.06, -2.68), 0.014, "Steel", seg=8)
    p.rod((1.02, 1.06, -2.68), (1.07, 0.98, -2.68), 0.01, "Black", seg=8)
    p.box((1.15, 0.92, -2.8), (1.43, 1.09, -2.63), "Cab_White", 0.02)  # toaster
    for z in (-2.75, -2.69):
        p.box((1.19, 1.09, z), (1.39, 1.092, z + 0.02), "Black")
    p.box((1.43, 0.98, -2.73), (1.45, 1.0, -2.7), "Black")
    p.cyl((2.15, 0.92, -2.75), 0.055, 0.14, "Ceramic")  # utensil crock
    for dx, dz, mat in ((-0.02, 0.01, "Wood"), (0.02, -0.01, "Steel"), (0.0, 0.025, "Wood"), (0.025, 0.02, "Black")):
        p.rod((2.15 + dx, 1.0, -2.75 + dz), (2.15 + dx * 2.5, 1.22, -2.75 + dz * 2.5), 0.007, mat, seg=6)
        p.ball((2.15 + dx * 2.5, 1.23, -2.75 + dz * 2.5), 0.02, mat, seg=8)
    for x, mat, h in ((-4.6, "Bottle_Green", 0.24), (-4.48, "Amber", 0.2)):  # oil bottles
        p.cyl((x, 0.92, -2.8), 0.035, h, mat)
        p.cyl((x, 0.92 + h, -2.8), 0.012, 0.05, mat)
    for x, mat in ((-2.15, "Plate_Pink"), (-2.11, "Note_Mint"), (-2.065, "Semi")):  # cookbooks
        p.box((x, 0.92, -2.97), (x + 0.036, 1.1, -2.83), mat)
    for k in range(4):  # spice jars
        p.cyl((4.26 + k * 0.07, 0.92, -2.92), 0.025, 0.07, "Amber")
        p.cyl((4.26 + k * 0.07, 0.99, -2.92), 0.026, 0.015, "Black")
    return p


def oven(p, x0, x1, z):
    """Steel oven front flush with the cabinet fronts: glass door, bar handle, control strip."""
    p.box((x0, 0.12, z), (x1, 0.87, z + 0.02), "Steel", 0.004)
    p.box((x0 + 0.04, 0.17, z + 0.02), (x1 - 0.04, 0.66, z + 0.026), "Black_Glass")
    p.rod((x0 + 0.05, 0.71, z + 0.055), (x1 - 0.05, 0.71, z + 0.055), 0.012, "Steel")
    for x in (x0 + 0.07, x1 - 0.07):
        p.box((x - 0.008, 0.702, z + 0.02), (x + 0.008, 0.718, z + 0.055), "Steel")
    p.box((x0 + 0.02, 0.76, z + 0.02), (x1 - 0.02, 0.85, z + 0.024), "Black_Glass")
    for k in range(3):
        kx = x0 + 0.09 + k * 0.09
        p.rod((kx, 0.805, z + 0.024), (kx, 0.805, z + 0.045), 0.02, "Steel", seg=16)
    p.box((x1 - 0.2, 0.785, z + 0.024), (x1 - 0.06, 0.825, z + 0.026), "Burner_Red")


def fridge():
    x0, x1, back, face = 2.55, 3.45, -3.0, -2.39  # `face`: front of the carcass, back plane of the doors
    body = Part("Fridge_Body")
    body.box((x0 + 0.02, 0, back + 0.02), (x1 - 0.02, 0.04, face - 0.06), "Plinth")
    body.box((x0 + 0.05, 0.008, face - 0.06), (x1 - 0.05, 0.034, face - 0.054), "Black")  # kick grille
    body.box((x0, 0.04, back), (x0 + 0.03, 1.9, face), "Steel")
    body.box((x1 - 0.03, 0.04, back), (x1, 1.9, face), "Steel")
    body.box((x0, 1.87, back), (x1, 1.9, face), "Steel")
    body.box((x0, 0.04, back), (x1, 0.07, face), "Steel")
    body.box((x0, 0.04, back), (x1, 1.9, back + 0.03), "Steel")
    body.box((x0, 0.7, back), (x1, 0.73, face), "Steel")  # divider: fridge above, freezer below
    for y0, y1 in ((0.73, 1.87), (0.07, 0.7)):  # white liner of both compartments
        body.box((x0 + 0.03, y0, back + 0.03), (x0 + 0.036, y1, face - 0.004), "Liner")
        body.box((x1 - 0.036, y0, back + 0.03), (x1 - 0.03, y1, face - 0.004), "Liner")
        body.box((x0 + 0.03, y0, back + 0.03), (x1 - 0.03, y1, back + 0.036), "Liner")
        body.box((x0 + 0.03, y0, back + 0.03), (x1 - 0.03, y0 + 0.006, face - 0.004), "Liner")
        body.box((x0 + 0.03, y1 - 0.006, back + 0.03), (x1 - 0.03, y1, face - 0.004), "Liner")
    for y in (1.02, 1.3, 1.58):  # glass shelves with a white front trim, short enough to clear the door bins
        body.box((x0 + 0.036, y, back + 0.036), (x1 - 0.036, y + 0.012, face - 0.13), "Shelf")
        body.box((x0 + 0.036, y - 0.004, face - 0.136), (x1 - 0.036, y + 0.016, face - 0.13), "Liner")
    body.box((x0 + 0.2, 1.856, -2.78), (x1 - 0.2, 1.864, -2.62), "Under_Light")  # interior lamp
    for k in range(5):  # air vents on the back wall
        body.box((2.8, 1.66 + k * 0.03, back + 0.036), (3.2, 1.672 + k * 0.03, back + 0.04), "Shelf")
    for cx in (2.6, 3.01):  # two crisper drawers with a grip
        body.box((cx, 0.745, -2.92), (cx + 0.39, 0.95, -2.54), "Shelf", 0.006)
        body.box((cx + 0.1, 0.9, -2.54), (cx + 0.29, 0.92, -2.53), "Liner")

    food = Part("Fridge_Food")
    for x, mat in ((2.7, "Fruit_Red"), (2.83, "Fruit_Red"), (2.98, "Fruit_Orange"), (3.12, "Fruit_Green"), (3.26, "Fruit_Yellow")):
        food.ball((x, 1.032 + 0.05, -2.66), 0.05, mat)
    food.box((2.62, 1.032, -2.9), (2.9, 1.06, -2.74), "Cab_White")  # egg tray
    for i in range(6):
        food.ball((2.665 + (i % 3) * 0.095, 1.075, -2.86 + (i // 3) * 0.08), 0.028, "Plate_Sand", seg=8)
    food.box((2.68, 1.312, -2.76), (2.84, 1.372, -2.6), "Fruit_Yellow", 0.004)
    food.box((2.95, 1.312, -2.82), (3.25, 1.41, -2.58), "Plate_Mint", 0.006)
    food.cyl((3.33, 1.312, -2.7), 0.045, 0.12, "Amber")
    for i in range(4):  # yoghurt pots
        food.cyl((2.66 + i * 0.07, 1.312, -2.88), 0.028, 0.07, "Ceramic", r_top=0.032, seg=12)
    food.box((2.66, 1.592, -2.76), (2.75, 1.81, -2.67), "Ceramic", 0.004)
    food.cyl((2.89, 1.592, -2.7), 0.035, 0.24, "Bottle_Green")
    food.cyl((3.06, 1.592, -2.7), 0.04, 0.2, "Fruit_Orange")
    food.cyl((3.26, 1.592, -2.7), 0.05, 0.14, "Ceramic")
    food.foliage((3.2, 1.6, -2.86), 0.11, 22, 70)  # lettuce

    doors = []
    stock = ("Bottle_Green", "Ceramic", "Amber", "Fruit_Orange", "Plate_Mint", "Fruit_Red", "Fruit_Yellow")
    # French doors: each origin is its hinge, on the outer edge, so the web app can swing it around Y
    for n, (name, hinge, inner) in enumerate((("Fridge_Door_L", x0, x0 + 0.4475), ("Fridge_Door_R", x1, x1 - 0.4475))):
        d = Part(name, origin=(hinge, 0.73, face))
        d.box((hinge, 0.735, face), (inner, 1.9, face + 0.06), "Steel", 0.008)
        toward = 1 if inner > hinge else -1
        d.box((hinge + toward * 0.04, 0.78, face - 0.02), (inner - toward * 0.02, 1.85, face), "Liner")
        hx = inner - toward * 0.04
        d.rod((hx, 0.95, face + 0.095), (hx, 1.68, face + 0.095), 0.012, "Black")
        for y in (0.98, 1.65):
            d.box((hx - 0.01, y - 0.01, face + 0.06), (hx + 0.01, y + 0.01, face + 0.095), "Black")
        b0, b1 = sorted((hinge + toward * 0.07, inner - toward * 0.04))
        for k, y in enumerate((0.82, 1.17, 1.5)):  # door bins: tray, clear front lip, bottles and jars
            d.box((b0, y, face - 0.1), (b1, y + 0.012, face - 0.02), "Liner")
            d.box((b0, y, face - 0.1), (b1, y + 0.07, face - 0.094), "Shelf")
            for bx in (b0, b1 - 0.008):
                d.box((bx, y, face - 0.1), (bx + 0.008, y + 0.07, face - 0.02), "Liner")
            for j in range(3):
                i = n * 3 + k * 2 + j
                d.cyl((b0 + 0.06 + j * 0.105, y + 0.012, face - 0.058), 0.03, (0.2, 0.15, 0.24)[i % 3], stock[i % 7], seg=12)
        if toward == 1:  # water dispenser on the left door
            d.box((hinge + 0.12, 1.35, face + 0.06), (hinge + 0.3, 1.62, face + 0.064), "Black_Glass")
            d.box((hinge + 0.15, 1.38, face + 0.064), (hinge + 0.27, 1.5, face + 0.066), "Steel")
        doors.append(d)

    dr = Part("Fridge_Drawer", origin=(x0, 0.075, face))  # freezer: the web app slides it out along +z
    dr.box((x0, 0.075, face), (x1, 0.695, face + 0.06), "Steel", 0.008)
    dr.rod((x0 + 0.14, 0.6, face + 0.095), (x1 - 0.14, 0.6, face + 0.095), 0.012, "Black")
    for x in (x0 + 0.16, x1 - 0.16):
        dr.box((x - 0.01, 0.59, face + 0.06), (x + 0.01, 0.61, face + 0.095), "Black")
    dr.box((x0 + 0.05, 0.1, face - 0.52), (x1 - 0.05, 0.112, face), "Liner")  # basket
    for bx in (x0 + 0.05, x1 - 0.058):
        dr.box((bx, 0.1, face - 0.52), (bx + 0.008, 0.36, face), "Liner")
    dr.box((x0 + 0.05, 0.1, face - 0.52), (x1 - 0.05, 0.36, face - 0.512), "Liner")
    dr.box((x0 + 0.06, 0.5, face - 0.5), (x1 - 0.06, 0.51, face - 0.06), "Shelf")  # upper tray, high enough to be seen over the front
    frozen = (
        ((2.63, 0.112, -2.86), (2.93, 0.2, -2.6), "Plate_Pink"),
        ((2.97, 0.112, -2.88), (3.2, 0.26, -2.7), "Fruit_Green"),
        ((3.22, 0.112, -2.8), (3.38, 0.22, -2.5), "Plate_Mint"),
        ((2.65, 0.51, -2.82), (2.95, 0.6, -2.55), "Cab_White"),
        ((3.02, 0.51, -2.8), (3.3, 0.66, -2.6), "Note_Yellow"),
    )
    for a, b, mat in frozen:
        dr.box(a, b, mat, 0.006)
    dr.cyl((2.78, 0.2, -2.72), 0.07, 0.1, "Ceramic")  # ice-cream tub
    return [body, food, *doors, dr]


# --- Island: stone top with a waterfall end, speckled slats on the stool side, cooktop -------------------


def island():
    p = Part("Island")
    p.box((-0.65, 0.9, -1.1), (1.85, 0.95, -0.1), "Stone", 0.008)
    p.box((1.8, 0, -1.1), (1.85, 0.9, -0.1), "Stone", 0.008)  # waterfall end, the one the camera sees
    p.box((-0.55, 0.1, -1.0), (1.8, 0.9, -0.22), "Sage")
    p.box((-0.5, 0, -0.95), (1.8, 0.1, -0.27), "Plinth")
    for k in range(34):
        x = -0.54 + k * 0.069
        p.box((x, 0.1, -0.22), (x + 0.04, 0.88, -0.195), "Slat")
    # Low enough under the 9 cm overhang to stay visible from the isometric camera (30 degrees above)
    p.box((-0.55, 0.81, -0.195), (1.8, 0.84, -0.187), "LED")

    p.box((0.8, 0.95, -0.85), (1.55, 0.956, -0.35), "Black_Glass")
    for x, z, mat in ((0.98, -0.72, "Burner_Off"), (1.37, -0.72, "Burner_Red"), (0.98, -0.48, "Burner_Red"), (1.37, -0.48, "Burner_Off")):
        p.cyl((x, 0.956, z), 0.095, 0.002, mat, seg=24)
        p.cyl((x, 0.958, z), 0.068, 0.001, "Black_Glass", seg=24)

    p.cyl((-0.15, 0.95, -0.6), 0.06, 0.085, "Ceramic", r_top=0.17, seg=24)  # fruit bowl: the AI Scanner spot
    for dx, dy, dz, mat in ((-0.05, 0.1, -0.02, "Fruit_Orange"), (0.05, 0.1, 0.03, "Fruit_Red"), (0.02, 0.105, -0.07, "Fruit_Green"), (-0.01, 0.155, 0, "Fruit_Yellow")):
        p.ball((-0.15 + dx, 0.95 + dy, -0.6 + dz), 0.055, mat)
    p.cyl((0.35, 0.95, -0.3), 0.11, 0.012, "Ceramic", seg=24)
    p.cyl((0.35, 0.962, -0.3), 0.06, 0.035, "Pancake", seg=16)
    p.ball((0.35, 1.005, -0.3), 0.016, "Fruit_Red", seg=8)

    p.box((-0.52, 0.95, -0.42), (-0.38, 0.96, -0.34), "Black")  # tablet on a stand: the scanner itself
    p.box((-0.56, 0.96, -0.385), (-0.34, 1.11, -0.375), "Black")
    p.box((-0.55, 0.97, -0.375), (-0.35, 1.1, -0.373), "Screen")
    p.cyl((0.62, 0.95, -0.75), 0.022, 0.1, "Wood")  # salt and pepper mills
    p.cyl((0.68, 0.95, -0.79), 0.022, 0.1, "Black")
    p.cyl((-0.45, 0.95, -0.9), 0.04, 0.16, "Plate_Sand", r_top=0.03)  # vase
    p.foliage((-0.45, 1.1, -0.9), 0.16, 26, 60)
    return p


def stools():
    p = Part("Stools")
    for x in (-0.3, 0.35, 1.0):
        z = 0.2
        p.cyl((x, 0.66, z), 0.19, 0.05, "Wood", seg=24)
        for sx in (-1, 1):
            for sz in (-1, 1):  # splayed legs, thicker at the seat
                p.rod((x + sx * 0.17, 0, z + sz * 0.17), (x + sx * 0.09, 0.66, z + sz * 0.09), 0.013, "Wood", r_top=0.026, seg=8)
        r = 0.138  # where the legs are at footrest height
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            p.rod((x + a[0] * r, 0.26, z + a[1] * r), (x + b[0] * r, 0.26, z + b[1] * r), 0.01, "Wood", seg=6)
    return p


# --- Left wall: open pantry shelves and the expiry pin board ---------------------------------------------


def pantry():
    p = Part("Pantry")
    x0, x1, z0, z1 = -5.0, -4.72, -0.6, 1.0
    x = -4.85
    p.box((x0, 0.75, z0), (x0 + 0.012, 1.9, z1), "Cab_White")
    for z in (z0, z1 - 0.03):
        p.box((x0, 0.75, z), (x1, 1.9, z + 0.03), "Sage")
    for y in (0.75, 1.13, 1.51, 1.87):
        p.box((x0, y, z0), (x1, y + 0.03, z1), "Sage")

    def jar(y, z, mat="Amber", r=0.06, h=0.16):
        p.cyl((x, y, z), r, h, mat)
        p.cyl((x, y + h, z), r * 0.92, 0.025, "Oak")

    def plate(y, z, mat, r=0.12, out=0.0):  # stands on edge, leaning on the back panel
        p.rod((x0 + 0.03 + out, y + r, z), (x0 + 0.044 + out, y + r + 0.004, z), r, mat, seg=24)

    def plant(y, z, seed):
        p.cyl((x, y, z), 0.05, 0.09, "Pot_Clay", r_top=0.065)
        p.foliage((x, y + 0.1, z), 0.11, 26, seed)

    y = 0.78
    jar(y, -0.42, "Ceramic", 0.07, 0.22)
    jar(y, -0.24, "Ceramic", 0.065, 0.18)
    jar(y, -0.03)
    jar(y, 0.13, r=0.05, h=0.13)
    plant(y, 0.42, 41)
    plate(y, 0.7, "Plate_Sand")
    plate(y, 0.84, "Plate_Mint", 0.1, 0.02)
    y = 1.16
    plate(y, -0.4, "Plate_Sand")
    plate(y, -0.24, "Plate_Pink", 0.1, 0.02)
    jar(y, 0.02, r=0.05, h=0.12)
    jar(y, 0.17, "Bottle_Green", 0.05, 0.14)
    jar(y, 0.42, "Ceramic", 0.07, 0.2)
    jar(y, 0.62)
    jar(y, 0.8, "Ceramic", 0.06, 0.15)
    y = 1.54
    plate(y, -0.38, "Plate_Mint")
    plate(y, -0.2, "Plate_Sand", 0.1, 0.02)
    plant(y, 0.08, 42)
    jar(y, 0.34)
    jar(y, 0.5, "Ceramic", 0.065, 0.19)
    plate(y, 0.78, "Plate_Pink")
    return p


def board():
    p = Part("Board")
    p.box((-5.0, 1.275, 1.4), (-4.965, 2.125, 2.6), "Oak", 0.006)
    p.box((-4.966, 1.315, 1.44), (-4.958, 2.085, 2.56), "Cork")
    p.box((-4.958, 1.42, 1.5), (-4.953, 2.0, 2.02), "Paper")  # calendar sheet
    p.box((-4.953, 1.9, 1.5), (-4.951, 2.0, 2.02), "Rotten")
    marks = {(0, 5): "Fresh", (1, 2): "Semi", (2, 4): "Rotten"}  # the three freshness states as marked days
    for row in range(4):
        for col in range(6):
            y, z = 1.86 - row * 0.105, 1.525 + col * 0.08
            p.box((-4.953, y - 0.085, z), (-4.951, y, z + 0.066), marks.get((row, col), "Cell"))
    p.box((-4.958, 1.76, 2.14), (-4.953, 1.98, 2.36), "Note_Yellow")
    p.box((-4.958, 1.42, 2.26), (-4.953, 1.64, 2.48), "Note_Mint")
    for y, z in ((1.96, 2.25), (1.62, 2.37), (2.03, 1.76)):
        p.ball((-4.948, y, z), 0.016, "Rotten", seg=8)
    return p


def bin_():
    p = Part("Bin")
    p.cyl((4.4, 0, -1.6), 0.172, 0.03, "Black", seg=24)
    p.cyl((4.4, 0.03, -1.6), 0.17, 0.55, "Steel", seg=24)
    p.cyl((4.4, 0.58, -1.6), 0.162, 0.02, "Black", seg=24)
    p.cyl((4.4, 0.6, -1.6), 0.174, 0.03, "Steel", seg=24)
    p.box((4.36, 0, -1.43), (4.44, 0.02, -1.38), "Black")  # pedal
    p.cyl((4.0, 0, -1.62), 0.14, 0.46, "Sage", seg=24)  # recycling bin
    p.cyl((4.0, 0.46, -1.62), 0.145, 0.025, "Black", seg=24)
    return p


def corner_plant():
    p = Part("Plant")
    x, z = -4.5, 3.4  # front end of the left wall, past the pin board
    p.cyl((x, 0, z), 0.15, 0.36, "Ceramic", r_top=0.2, seg=24)
    p.rod((x, 0.3, z), (x, 0.75, z), 0.02, "Wood", seg=8)
    p.foliage((x, 0.6, z), 0.55, 130, 50)
    return p


def build():
    scene = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    for obj in list(scene.collection.all_objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.worlds):
        for block in [b for b in blocks if b.name.startswith(PREFIX)]:
            blocks.remove(block)
    _materials.clear()
    _images.clear()

    for part in (room(), window_glass(), floor(), cabinets(), *fridge(), island(), stools(), pantry(), board(), bin_(), corner_plant()):
        part.finish(scene)
    if bpy.context.window:
        bpy.context.window.scene = scene
    return scene


def meshes(scene):
    return [o for o in scene.collection.all_objects if o.type == "MESH"]


def lightmap_uvs(scene):
    """Second UV set: every face of every object unwrapped into one shared 0..1 atlas."""
    objects = meshes(scene)
    for obj in objects:
        obj.data.uv_layers.active = obj.data.uv_layers.new(name="Lightmap")
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
        for obj in objects:
            obj.select_set(True)
        scene.view_layers[0].objects.active = objects[0]
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.003)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(margin=0.003)
        bpy.ops.object.mode_set(mode="OBJECT")


def export(scene):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
        bpy.ops.export_scene.gltf(
            filepath=str(OUT),
            export_format="GLB",
            use_active_scene=True,
            export_apply=True,
            export_yup=True,
            export_cameras=False,
            export_lights=False,
            export_animations=False,
            export_image_format="JPEG",
            export_image_quality=85,
        )
    print(f"exported {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


def bake_lightmap(scene, samples=160):
    """Cycles: warm sun through the window + cool sky over the open top, baked without surface colour."""
    objects = meshes(scene)
    target = bpy.data.images.new(PREFIX + "lightmap_bake", LIGHTMAP_SIZE, LIGHTMAP_SIZE, alpha=False, float_buffer=True)
    bake_nodes = []
    for mat in {slot.material for obj in objects for slot in obj.material_slots}:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = target
        mat.node_tree.nodes.active = node  # Cycles bakes into each material's active image node
        bake_nodes.append((mat, node))

    world = bpy.data.worlds.new(PREFIX + "World")
    if world.node_tree is None:
        world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    sky.inputs["Color"].default_value = linear("#dfe7f5")
    sky.inputs["Strength"].default_value = 1.0
    scene.collection.objects["Window_Glass"].visible_shadow = False
    sun_data = bpy.data.lights.new(PREFIX + "Sun", "SUN")
    sun_data.energy = 2.4
    sun_data.color = linear("#ffd9ab")[:3]
    sun_data.angle = 0.05
    sun = bpy.data.objects.new(PREFIX + "Sun", sun_data)
    # Travels from behind the back wall towards the front left: it only gets in through the window grid
    sun.rotation_euler = b3((-0.3, -0.5, 0.81)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)

    previous = (scene.world, scene.render.engine)
    cycles_prefs = bpy.context.preferences.addons["cycles"].preferences
    device_type = cycles_prefs.compute_device_type
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 4
    try:  # GPU for the bake only; the user's preference is put back below
        cycles_prefs.compute_device_type = "CUDA"
        scene.cycles.device = "GPU"
    except TypeError:
        scene.cycles.device = "CPU"
    try:
        with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
            for obj in objects:
                obj.select_set(True)
            scene.view_layers[0].objects.active = objects[0]
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, uv_layer="Lightmap", margin=8, use_clear=True)
    finally:
        cycles_prefs.compute_device_type = device_type
        scene.world, scene.render.engine = previous
        for mat, node in bake_nodes:
            mat.node_tree.nodes.remove(node)
        bpy.data.objects.remove(sun, do_unlink=True)

    pixels = np.empty(LIGHTMAP_SIZE * LIGHTMAP_SIZE * 4, np.float32)
    target.pixels.foreach_get(pixels)
    light = pixels.reshape(LIGHTMAP_SIZE, LIGHTMAP_SIZE, 4)[..., :3]
    covered = (light.sum(axis=2, keepdims=True) > 0).astype(np.float32)

    def blur(a):  # 1-2-1 on both axes
        a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
        return (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4

    for _ in range(2):  # soften the sampling noise; weighting by coverage keeps island borders from darkening
        light = np.where(covered > 0, blur(light * covered) / np.maximum(blur(covered), 1e-6), 0)
    lum = light.mean(axis=2)[covered[..., 0] > 0]
    print("lightmap luminance quantiles 5/50/95/99.9:", [round(float(q), 2) for q in np.quantile(lum, (0.05, 0.5, 0.95, 0.999))])

    rgba = np.ones((LIGHTMAP_SIZE, LIGHTMAP_SIZE, 4), np.float32)
    rgba[..., :3] = srgb(np.clip(light / LIGHTMAP_RANGE, 0, 1))
    out = bpy.data.images.new(PREFIX + "lightmap", LIGHTMAP_SIZE, LIGHTMAP_SIZE, alpha=False)
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw = str(OUT.with_name("kitchen_lightmap.jpg"))
    out.file_format = "JPEG"
    out.save(quality=92)
    bpy.data.images.remove(target)
    print(f"baked {out.filepath_raw}")


kitchen = build()
lightmap_uvs(kitchen)
if globals().get("EXPORT", True):  # a preview run through the MCP sets EXPORT = False
    export(kitchen)
    bake_lightmap(kitchen)
