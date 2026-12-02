"""Builds the cosy kitchen for Smart Food Guardian (v2, 2026-11-27), exports it and bakes its lighting.

v2 keeps v1's layout (scripts/build_kitchen_scene.py, kept as the backup with its kitchen_scene.glb and
kitchen_lightmap.jpg) and follows the user's second reference: peach walls, a coral-and-cream striped splashback and
checker floor, light oak worktops and shelves, white cabinets with brass knobs, copper pendants, black appliances.
It adds a pantry cabinet over the fridge (pin 03) and finer small things: leafy plants in potted soil, labelled bottles,
jars that show what is in them, cartons, eggs and vegetables in the fridge.

Outputs, both read by src/components/canvas/KitchenScene.tsx:
  public/models/kitchen_scene_v2.glb      geometry, materials, detail textures, two UV sets
  public/models/kitchen_lightmap_v2.jpg   Cycles-baked sun + sky lighting for the second UV set

Run inside Blender 4.2+ (Scripting tab, the Blender MCP, or `blender -b --python scripts/build_kitchen_scene_v2.py`).
It creates or refills the scene "SFG_Kitchen" and leaves every other scene in the file alone.

All numbers are in the web app's coordinates: metres, Y up, +Z towards the open front of the room,
x -5..5, z -3..4. KitchenScene.tsx (VIEWS, PINS, FRIDGE_MOTION, PANTRY_MOTION) relies on the same numbers and on
the object names Fridge_Door_L / Fridge_Door_R / Pantry_Door_L / Pantry_Door_R, whose origins are the door hinges,
and Fridge_*, Pantry_* and Board for what a click opens.
"""

from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SCENE = "SFG_Kitchen"
PREFIX = "SFG_"  # meshes, materials, images, lights and worlds owned by this script; rebuilt on every run
OUT = Path(__file__).resolve().parent.parent / "public" / "models" / "kitchen_scene_v2.glb"
LIGHTMAP_OUT = OUT.with_name("kitchen_lightmap_v2.jpg")
LIGHTMAP_SIZE = 2048
LIGHTMAP_RANGE = 3.0  # the JPEG stores lighting / LIGHTMAP_RANGE; KitchenScene.tsx multiplies it back

# name: (sRGB hex, roughness, metallic, emission strength)
# White ("#ffffff") where the colour is in the texture (MAPS, stripes, gingham), so the factor leaves it as it is.
MATERIALS = {
    "Wall": ("#efc3ae", 0.9, 0, 0),  # peach paint
    "Stripes": ("#ffffff", 0.35, 0, 0),  # glazed splashback
    "Checker": ("#ffffff", 0.3, 0, 0),  # floor tiles
    "Counter": ("#ffffff", 0.4, 0, 0),  # light oak worktops
    "Trim": ("#c28c58", 0.5, 0, 0),  # oak: slab edge, window frame, skirting, shelves, slats
    "Appliance": ("#1e1e20", 0.32, 0, 0),  # matt black fridge and oven fronts
    "Sink": ("#f2efe9", 0.3, 0, 0),  # white ceramic basin, as in the reference
    "Bulb": ("#ffe2b0", 0.5, 0, 2.5),  # under the pendant shades
    # Black base + emission below the web scene's Bloom threshold (1.1): the panes glow but do not haze
    "Window_Glow": ("#fff0cf", 0.9, 0, 0.95),
    "Cab_White": ("#f1ede6", 0.6, 0, 0),
    "Plinth": ("#e0d8cc", 0.7, 0, 0),
    "Black": ("#1f2421", 0.4, 0, 0),
    "Steel": ("#9a9ea3", 0.3, 1.0, 0),
    "Brass": ("#c9a24a", 0.3, 1.0, 0),
    "Foil": ("#d9dadc", 0.3, 1.0, 0),
    "Copper": ("#cf7a52", 0.45, 0, 0),
    "Liner": ("#f4f5f5", 0.4, 0, 0),
    "Shelf": ("#dfe9ea", 0.2, 0, 0),
    "Black_Glass": ("#0b0c0d", 0.08, 0, 0),
    "Burner_Red": ("#ff4a2e", 0.5, 0, 3),
    "Burner_Off": ("#3a3d40", 0.3, 0, 0),
    "LED": ("#ffdfa8", 0.5, 0, 6),  # the one Bloom source: warm strip under the island worktop
    "Wood": ("#96664a", 0.55, 0, 0),
    "Oak": ("#d2a476", 0.55, 0, 0),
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
    "Leaf_A": ("#4f8a42", 0.6, 0, 0),
    "Leaf_B": ("#7fae62", 0.6, 0, 0),
    "Leaf_C": ("#356b38", 0.6, 0, 0),
    "Stem": ("#6a8a40", 0.7, 0, 0),
    "Soil": ("#4a3426", 0.95, 0, 0),
    "Pot_Clay": ("#c9714f", 0.8, 0, 0),
    "Vase_Red": ("#b8262f", 0.25, 0, 0),
    "Flower_Red": ("#d23a3f", 0.6, 0, 0),
    "Fruit_Red": ("#c8452f", 0.4, 0, 0),
    "Fruit_Orange": ("#e08a2b", 0.5, 0, 0),
    "Fruit_Yellow": ("#e6b93a", 0.5, 0, 0),
    "Fruit_Green": ("#7fa650", 0.45, 0, 0),
    "Tomato": ("#d93a2b", 0.3, 0, 0),
    "Carrot": ("#e8772e", 0.5, 0, 0),
    "Broccoli": ("#4f7f3a", 0.8, 0, 0),
    "Egg": ("#f1e4cf", 0.6, 0, 0),
    "Milk": ("#f7f7f5", 0.5, 0, 0),
    "Cheese": ("#f2c94c", 0.6, 0, 0),
    "Label_Blue": ("#3f6fb5", 0.6, 0, 0),
    "Label_Red": ("#d0433a", 0.6, 0, 0),
    "Rice": ("#efe8d8", 0.9, 0, 0),
    "Pasta": ("#e7c27a", 0.8, 0, 0),
    "Beans": ("#8b3a2f", 0.6, 0, 0),
    "Lentil": ("#d98b3a", 0.8, 0, 0),
    "Cereal": ("#e8b23a", 0.7, 0, 0),
    "Bottle_Green": ("#2f5a3c", 0.15, 0, 0),
    "Pancake": ("#dba968", 0.7, 0, 0),
    "Rug": ("#f3e3d3", 0.95, 0, 0),
    "Gingham": ("#ffffff", 0.9, 0, 0),  # stool cushions
    "Under_Light": ("#ffe6bd", 0.5, 0, 3),
    "Screen": ("#bfe6d2", 0.3, 0, 1.0),
}

# Surface detail: material -> (texture, metres per repeat). A greyscale texture multiplies the colour above, so one
# image serves several materials. The first UV set is a world-space box projection (Part.finish), which keeps the
# detail the same size on every object and lets the floor tiles land on the room's 0.5 m grid.
TEXTURED = {
    "Wall": ("plaster", 2.0),
    "Stripes": ("stripes", 0.4),
    "Checker": ("checker", 1.0),
    "Counter": ("counter", 1.2),
    "Cab_White": ("plaster", 1.0),
    "Steel": ("brushed", 1.0),
    "Trim": ("grain", 0.6),
    "Wood": ("grain", 0.5),
    "Oak": ("grain", 0.6),
    "Cork": ("granite", 0.3),
    "Rug": ("plaster", 0.6),
    "Gingham": ("gingham", 0.12),
}

# Colour textures that also get a normal map from their height (joints, grain), so the env light catches them
MAPS = {
    "counter": lambda: wood(14, "#b98450", "#e5b682", 6, 1, True),  # 20 cm oak staves along the run
    "checker": lambda: checker(15, "#e9775c", "#f7e8dc", 2),  # 50 cm coral and cream tiles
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


def grain(low):  # wood: streaks running along V
    g = 0.65 * noise(512, 4, 1.3, (18, 1)) + 0.35 * noise(512, 5, 0.7, (40, 1))
    g = (g - g.min()) / (g.max() - g.min())
    return low + (1 - low) * g


def wood(seed, dark, light, rows, pieces, along_u, size=1024):
    """Boards with grain, built with the grain along V and turned for along_u. Returns linear RGB and a height map
    that is 0 in the joints between boards."""
    rng = np.random.default_rng(seed)
    g = 0.6 * noise(size, seed, 1.3, (30, 1)) + 0.4 * noise(size, seed + 1, 0.7, (70, 1))
    g = (g - g.min()) / (g.max() - g.min())
    pores = noise(size, seed + 2, 0.2, (8, 1))
    width, length = size // rows, size // pieces
    tone = np.zeros((size, size))
    height = np.ones((size, size))
    for c in range(rows):
        cols = slice(c * width, (c + 1) * width)
        start = int(rng.integers(length))
        for k in range(pieces):  # each piece of the board its own shade
            a = (start + k * length) % size
            idx = (np.arange(length) + a) % size
            tone[idx, cols] = rng.uniform(-0.11, 0.11)
            if pieces > 1:
                height[idx[:2], cols] = 0  # end joint
        height[:, c * width : c * width + 2] = 0  # long joint
    t = np.clip(0.2 + 0.6 * g + tone + 0.08 * (pores - 0.5), 0, 1)
    lo, hi = np.array(linear(dark)[:3]), np.array(linear(light)[:3])
    rgb = lo + (hi - lo) * t[..., None]
    rgb[height == 0] *= 0.35
    height = height - 0.15 * g  # the soft grain, below the joints
    if along_u:
        rgb, height = rgb.transpose(1, 0, 2), height.T
    return rgb, height


def checker(seed, a, b, n, size=1024):
    """n x n tiles per repeat in two colours, each tile its own slight shade, with grout joints (height 0)."""
    rng = np.random.default_rng(seed)
    cell = size // n
    i = np.arange(size) // cell
    pick = ((i[:, None] + i[None, :]) % 2).astype(float)
    shade = np.kron(rng.uniform(0.94, 1.0, (n, n)), np.ones((cell, cell))) * (0.96 + 0.04 * noise(size, seed, 1.2))
    lo, hi = np.array(linear(a)[:3]), np.array(linear(b)[:3])
    rgb = (lo + (hi - lo) * pick[..., None]) * shade[..., None]
    joint = np.zeros(size, bool)
    for k in range(n):
        joint[k * cell : k * cell + 3] = True
    grout = joint[:, None] | joint[None, :]
    rgb[grout] = linear("#d9c8bd")[:3]
    return rgb, np.where(grout, 0.0, 1.0)


def stripes(a, b, n, size=512):
    """n stripes of each colour across U, running up the wall."""
    u = (np.arange(size) * 2 * n // size) % 2
    row = np.where(u[:, None] == 0, np.array(linear(a)[:3]), np.array(linear(b)[:3]))
    return np.broadcast_to(row[None], (size, size, 3)) * (0.97 + 0.03 * noise(size, 16, 1.0))[..., None]


def gingham(size=256, n=4):
    """Red and white check: white, pink where one band crosses, red where both do."""
    band = (np.arange(size) * 2 * n // size) % 2
    tones = np.array([linear(c)[:3] for c in ("#f8f3ee", "#e79b97", "#c8373a")])
    return tones[band[:, None] + band[None, :]]


def normal_from(height, strength=2.5):
    """Tangent-space normal map (OpenGL / glTF: +Y along V) as 0..1 values."""
    du = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    dv = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    n = np.stack([-du * strength, -dv * strength, np.ones_like(height)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


TEXTURES = {
    "granite": granite,
    "grain": lambda: grain(0.72),
    "brushed": lambda: 0.85 + 0.15 * noise(512, 6, 0.6, (80, 1)),
    "plaster": lambda: 0.97 + 0.03 * noise(512, 7, 1.0),
    "stripes": lambda: stripes("#ec8466", "#f8eee6", 2),  # 10 cm stripes
    "gingham": gingham,
    **{k: (lambda k=k: MAPS[k]()[0]) for k in MAPS},
    **{k + "_n": (lambda k=k: normal_from(MAPS[k]()[1])) for k in MAPS},
}


def texture(name):
    """8-bit image holding what TEXTURES[name] computes: a linear greyscale multiplier, linear RGB colour, or (names
    ending in _n) a normal map, stored as it is (Non-Color)."""
    if name not in _images:
        values = np.clip(TEXTURES[name](), 0, 1)
        size = values.shape[0]
        rgba = np.ones((size, size, 4), np.float32)
        normal = name.endswith("_n")
        rgba[..., :3] = values if normal else srgb(values) if values.ndim == 3 else srgb(values)[..., None]
        image = bpy.data.images.new(PREFIX + name, size, size, alpha=False)
        if normal:
            image.colorspace_settings.name = "Non-Color"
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
            if TEXTURED[name][0] in MAPS:
                bump = nodes.new("ShaderNodeTexImage")
                bump.image = texture(TEXTURED[name][0] + "_n")
                normal_map = nodes.new("ShaderNodeNormalMap")
                links.new(bump.outputs["Color"], normal_map.inputs["Color"])
                links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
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

    def rod(self, p0, p1, r, mat, r_top=None, seg=16):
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

    def cyl(self, base, r, h, mat, r_top=None, seg=32):
        """Upright cylinder standing on `base`."""
        self.rod(base, (base[0], base[1] + h, base[2]), r, mat, r_top, seg)

    def ball(self, centre, r, mat, seg=16, scale=(1, 1, 1)):
        """Sphere, or with `scale` (app x, y, z) an ellipsoid: eggs, tomatoes."""
        matrix = Matrix.Translation(b3(centre) - self.origin) @ Matrix.Diagonal((scale[0], scale[2], scale[1], 1))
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

    def leafy(self, centre, count, length, width, seed, stalk=0.0, droop=0.6, mats=("Leaf_A", "Leaf_B", "Leaf_C")):
        """Leaves on stalks around `centre`. Each blade follows a spine that leans out and bends down, is widest in
        the middle and has a raised midrib, so it shades like a leaf instead of a flat diamond."""
        rng = np.random.default_rng(seed)
        c = b3(centre) - self.origin
        for k in range(count):
            a = rng.uniform(0, 2 * np.pi)
            lean = rng.uniform(0.15, 1.2)  # from vertical
            horiz = Vector((np.cos(a), np.sin(a), 0))
            side = Vector((-np.sin(a), np.cos(a), 0))
            out = horiz * np.sin(lean) + Vector((0, 0, np.cos(lean)))
            base = c + out * stalk * rng.uniform(0.5, 1.0)
            if stalk:
                self.rod(self._app(c), self._app(base), max(width * 0.06, 0.002), "Stem", seg=5)
            n, step, w = 6, length * rng.uniform(0.7, 1.0) / 6, width * rng.uniform(0.8, 1.1)
            spine, rows = base.copy(), []
            for i in range(n + 1):
                t = i / n
                d = (out * (1 - t * droop) + horiz * 0.6 * t + Vector((0, 0, -droop * t * t))).normalized()
                normal = side.cross(d).normalized()
                half = w * max(np.sin(np.pi * t) ** 0.7, 0.04)
                rows.append([self.bm.verts.new(v) for v in (spine + side * half, spine + normal * half * 0.25, spine - side * half)])
                spine = spine + d * step
            verts = [v for row in rows for v in row]
            for i in range(n):
                for j in range(2):
                    self.bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            self._paint(verts, mats[k % len(mats)], "all")

    def _app(self, local):
        """Local Blender point back to app coordinates (the inverse of b3, plus the origin)."""
        w = local + self.origin
        return (w.x, w.z, -w.y)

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
    """Brass knob on a front that faces +z: near the top of a base door, near the bottom of a wall door."""
    y = y1 if y1 < 1.2 else y0
    part.rod((x, y, z), (x, y, z + 0.022), 0.006, "Brass", seg=10)
    part.ball((x, y, z + 0.03), 0.014, "Brass", seg=12)


def pot(part, x, y, z, r, h, mat="Ceramic"):
    """Tapered pot with a rim, soil and a saucer. Returns the height of the soil."""
    part.cyl((x, y, z), r * 0.85, 0.012, mat)
    part.cyl((x, y + 0.012, z), r * 0.72, h, mat, r_top=r)
    part.cyl((x, y + h - 0.006, z), r * 1.06, 0.018, mat)
    part.cyl((x, y + h - 0.004, z), r * 0.94, 0.008, "Soil")
    return y + h


def herb(part, x, y, z, r, seed):
    """Small white pot of basil: short oval leaves on thin stalks."""
    top = pot(part, x, y, z, r, r * 1.4)
    part.leafy((x, top, z), 26, r * 1.1, r * 0.42, seed, stalk=r * 1.3, droop=0.5)


def bottle(part, x, y, z, r, h, mat, cap="Black", label="Paper"):
    """Bottle with a shoulder, neck, cap and (unless label is None) a paper band."""
    body = h * 0.62
    part.cyl((x, y, z), r, body, mat)
    part.cyl((x, y + body, z), r, h * 0.16, mat, r_top=r * 0.38)
    part.cyl((x, y + body + h * 0.16, z), r * 0.36, h * 0.14, mat)
    part.cyl((x, y + h * 0.92, z), r * 0.42, h * 0.08, cap)
    if label:
        part.cyl((x, y + body * 0.3, z), r * 1.03, body * 0.45, label)


def glass_jar(part, x, y, z, r, h, fill, lid="Trim"):
    """Jar that shows what is in it (rice, pasta, beans...), with a paper label and a lid."""
    part.cyl((x, y, z), r, h, fill)
    part.cyl((x, y + h * 0.35, z), r * 1.02, h * 0.3, "Paper")
    part.cyl((x, y + h, z), r * 1.05, 0.025, lid)


def can(part, x, y, z, r, h, label):
    part.cyl((x, y, z), r, h, "Steel")
    part.cyl((x, y + h * 0.12, z), r * 1.02, h * 0.76, label)


def carton(part, x, y, z, w, h, label):
    """Milk or juice carton: white box, coloured band, gable ridge and a cap."""
    part.box((x - w / 2, y, z - w / 2), (x + w / 2, y + h, z + w / 2), "Milk", 0.003)
    part.box((x - w / 2 - 0.002, y + h * 0.25, z - w / 2 - 0.002), (x + w / 2 + 0.002, y + h * 0.7, z + w / 2 + 0.002), label)
    part.box((x - w / 2, y + h, z - 0.008), (x + w / 2, y + h + 0.035, z + 0.008), "Milk")
    part.cyl((x, y + h, z + w * 0.3), 0.012, 0.014, label)


def broccoli(part, x, y, z, r):
    part.rod((x, y, z), (x, y + r * 1.2, z), r * 0.3, "Fruit_Green", r_top=r * 0.45, seg=8)
    for k in range(9):  # florets on a sunflower spiral
        d = r * 0.6 * ((k + 0.5) / 9) ** 0.5
        part.ball((x + d * np.cos(k * 2.4), y + r * (1.5 - 0.3 * k / 9), z + d * np.sin(k * 2.4)), r * 0.45, "Broccoli", seg=10)


# --- Room shell: floor slab and the two walls away from the camera (cut-away dollhouse) -----------------


def room():
    p = Part("Room")
    wx0, wx1, wy0, wy1 = -4.3, 1.9, 1.15, 2.8  # window opening in the back wall, above the worktop
    p.box((-5.15, -0.2, -3.15), (5, -0.004, 4), "Trim")  # slab
    p.box((-5.15, -0.004, -3.15), (-5, 3.2, 4), "Wall")  # left wall
    p.box((-5, -0.004, -3.15), (wx0, 3.2, -3), "Wall")  # back wall, four pieces around the opening
    p.box((wx1, -0.004, -3.15), (5, 3.2, -3), "Wall")
    p.box((wx0, -0.004, -3.15), (wx1, wy0, -3), "Wall")
    p.box((wx0, wy1, -3.15), (wx1, 3.2, -3), "Wall")

    p.box((wx0 - 0.05, wy0 - 0.03, -3.0), (wx1 + 0.05, wy0, -2.9), "Trim", 0.004)  # window sill
    p.box((-5, 0, -2.34), (-4.982, 0.09, 4), "Trim", 0.003)  # skirting along the left wall
    p.box((-2.6, 0, -2.2), (0.2, 0.012, -1.5), "Rug")  # runner in front of the sink
    for x in (-2.45, 0.0):
        p.box((x, 0.012, -2.2), (x + 0.05, 0.014, -1.5), "Cab_White")
    p.rod((-5, 2.3, -1.6), (-4.975, 2.3, -1.6), 0.2, "Black", seg=28)  # wall clock
    p.rod((-4.975, 2.3, -1.6), (-4.97, 2.3, -1.6), 0.18, "Paper", seg=28)
    p.box((-4.97, 2.3, -1.606), (-4.966, 2.43, -1.594), "Black")
    p.box((-4.97, 2.294, -1.6), (-4.966, 2.306, -1.5), "Black")
    for z, mat in ((2.9, "Plate_Mint"), (3.4, "Plate_Sand")):  # two framed prints
        p.box((-5, 1.5, z), (-4.975, 2.0, z + 0.4), "Black", 0.003)
        p.box((-4.975, 1.54, z + 0.04), (-4.972, 1.96, z + 0.36), mat)

    bar = 0.07
    p.box((wx0, wy0, -3.14), (wx1, wy0 + bar, -2.96), "Trim")
    p.box((wx0, wy1 - bar, -3.14), (wx1, wy1, -2.96), "Trim")
    p.box((wx0, wy0, -3.14), (wx0 + bar, wy1, -2.96), "Trim")
    p.box((wx1 - bar, wy0, -3.14), (wx1, wy1, -2.96), "Trim")
    for k in range(1, 6):  # grid of muntins: 6 columns, 3 rows
        x = wx0 + k * (wx1 - wx0) / 6
        p.box((x - 0.022, wy0, -3.1), (x + 0.022, wy1, -3.0), "Trim")
    for k in range(1, 3):
        y = wy0 + k * (wy1 - wy0) / 3
        p.box((wx0, y - 0.022, -3.1), (wx1, y + 0.022, -3.0), "Trim")
    return p


def window_glass():
    p = Part("Window_Glass")  # its own object: the bake switches off its shadow so the sun gets through
    p.box((-4.3, 1.15, -3.07), (1.9, 2.8, -3.05), "Window_Glow")
    return p


def floor():
    p = Part("Floor")  # one quad; the tiles and their joints are in the "checker" texture
    p.quad([b3(c) for c in ((-5, 0, 4), (5, 0, 4), (5, 0, -3), (-5, 0, -3))], "Checker")
    return p


# --- Back wall: base run with the sink under the window, fridge niche, base and wall cabinets ------------


def cabinets():
    p = Part("Cabinets")
    back, front = -3.0, -2.4
    top = 2.75  # the wall run and the pantry over the fridge share this top; the crown band runs above it
    p.box((2.4, 0, back), (2.53, top, -2.36), "Cab_White", 0.003)  # tall panels either side of the fridge
    p.box((3.47, 0, back), (3.5, top, -2.36), "Cab_White", 0.003)
    # Pantry over the fridge (pin 03): an open box behind two doors (pantry_cabinet), one shelf
    p.box((2.53, 1.94, back), (3.47, 1.97, front), "Cab_White")
    p.box((2.53, top - 0.03, back), (3.47, top, front), "Cab_White")
    p.box((2.53, 1.97, back), (3.47, top - 0.03, back + 0.02), "Liner")
    p.box((2.55, 2.33, back + 0.02), (3.45, 2.35, front - 0.02), "Trim", 0.002)

    p.box((3.5, 0.1, back), (5.0, 0.88, front), "Cab_White")  # base run right of the fridge
    p.box((3.5, 0, back), (5.0, 0.1, front - 0.05), "Plinth")
    p.box((3.48, 0.88, back), (5.0, 0.92, -2.34), "Counter", 0.006)
    p.box((3.5, 1.5, back), (5.0, top, -2.66), "Cab_White")  # wall run
    for k in range(3):
        x = 3.5 + k * 0.5
        p.box((x + 0.008, 0.12, front), (x + 0.492, 0.87, front + 0.02), "Cab_White", 0.004)
        handle(p, x + 0.44, 0.58, 0.8, front + 0.02)
        p.box((x + 0.008, 1.51, -2.66), (x + 0.492, top - 0.01, -2.64), "Cab_White", 0.004)
        handle(p, x + 0.44, 1.56, 1.78, -2.64)
    p.box((2.4, top, back), (3.5, top + 0.15, -2.36), "Cab_White", 0.003)  # crown band
    p.box((3.5, top, back), (5.0, top + 0.15, -2.64), "Cab_White", 0.003)

    p.box((3.9, 0.92, -2.9), (4.1, 0.95, -2.6), "Black")  # coffee maker
    p.box((3.92, 0.95, -2.9), (4.08, 1.27, -2.8), "Steel", 0.006)
    p.box((3.92, 1.2, -2.8), (4.08, 1.27, -2.62), "Steel", 0.006)
    p.cyl((4.0, 0.95, -2.7), 0.06, 0.13, "Black_Glass")
    herb(p, 4.68, 0.92, -2.72, 0.075, 21)

    p.box((-5, 0.1, back), (2.4, 0.88, front), "Cab_White")  # base run under the window
    p.box((-5, 0, back), (2.4, 0.1, front - 0.05), "Plinth")
    width = 7.4 / 12
    for k in range(12):
        x = -5 + k * width
        if k == 11:  # built-in oven next to the fridge
            oven(p, x + 0.008, x + width - 0.008, front)
            continue
        p.box((x + 0.008, 0.12, front), (x + width - 0.008, 0.87, front + 0.02), "Cab_White", 0.004)
        handle(p, x + (0.07 if k % 2 else width - 0.07), 0.58, 0.8, front + 0.02)
    sx0, sx1, sz0, sz1 = -1.65, -0.95, -2.86, -2.5  # sink cut-out: the worktop is four slabs around it
    p.box((-5, 0.88, back), (sx0, 0.92, -2.34), "Counter", 0.004)
    p.box((sx1, 0.88, back), (2.42, 0.92, -2.34), "Counter", 0.004)
    p.box((sx0, 0.88, back), (sx1, 0.92, sz0), "Counter")
    p.box((sx0, 0.88, sz1), (sx1, 0.92, -2.34), "Counter")
    p.box((sx0, 0.74, sz0), (sx1, 0.75, sz1), "Sink")  # black composite basin, as in the reference
    p.box((sx0, 0.75, sz0), (sx0 + 0.01, 0.925, sz1), "Sink")
    p.box((sx1 - 0.01, 0.75, sz0), (sx1, 0.925, sz1), "Sink")
    p.box((sx0, 0.75, sz0), (sx1, 0.925, sz0 + 0.01), "Sink")
    p.box((sx0, 0.75, sz1 - 0.01), (sx1, 0.925, sz1), "Sink")
    p.rod((-1.3, 0.92, -2.93), (-1.3, 1.22, -2.93), 0.014, "Black")  # tap
    p.rod((-1.3, 1.22, -2.93), (-1.3, 1.25, -2.74), 0.012, "Black")
    p.rod((-1.3, 1.25, -2.74), (-1.3, 1.2, -2.74), 0.012, "Black")
    p.ball((-1.3, 1.22, -2.93), 0.016, "Black", seg=8)
    p.rod((-1.2, 0.92, -2.93), (-1.2, 1.0, -2.93), 0.012, "Black")  # mixer lever
    p.rod((-1.2, 1.0, -2.93), (-1.2, 1.02, -2.84), 0.006, "Black", seg=8)
    for k, (x, r) in enumerate(((-3.5, 0.08), (-3.05, 0.065), (-2.7, 0.075))):  # herbs along the sill
        herb(p, x, 0.92, -2.76, r, 30 + k)
    p.cyl((0.5, 0.92, -2.6), 0.07, 0.008, "Ceramic")  # cup and saucer
    p.cyl((0.5, 0.928, -2.6), 0.035, 0.06, "Ceramic", r_top=0.045)
    p.box((1.55, 0.92, -2.97), (1.95, 1.2, -2.95), "Oak", 0.006)  # chopping board against the wall

    # Striped splashback (the reference): coral and cream 10 cm stripes from the worktop up, round the window
    for a, b in (((-5, 0.92), (-4.3, 1.9)), ((-4.3, 0.92), (1.9, 1.12)), ((1.9, 0.92), (2.4, 1.9)), ((3.5, 0.92), (5.0, 1.5))):
        p.box((a[0], a[1], back), (b[0], b[1], back + 0.006), "Stripes")
    for y in (1.45, 1.85):  # two floating oak shelves left of the window, with bowls and jars
        p.box((-5, y, back), (-4.42, y + 0.035, back + 0.24), "Trim", 0.003)
    for x, mat in ((-4.85, "Ceramic"), (-4.7, "Plate_Sand")):
        p.cyl((x, 1.485, -2.88), 0.05, 0.07, mat, r_top=0.07)
    glass_jar(p, -4.55, 1.485, -2.88, 0.04, 0.14, "Pasta")
    for k in range(3):
        p.rod((-4.92 + k * 0.03, 1.885 + 0.1, -2.95), (-4.9 + k * 0.03, 1.885 + 0.1, -2.95), 0.1, ("Plate_Pink", "Ceramic", "Plate_Mint")[k], seg=24)
    herb(p, -4.6, 1.885, -2.88, 0.06, 33)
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
    for x, mat, h in ((-4.6, "Bottle_Green", 0.29), (-4.48, "Amber", 0.25)):  # oil and soy sauce
        bottle(p, x, 0.92, -2.8, 0.035, h, mat, cap="Brass")
    p.cyl((-4.05, 0.92, -2.78), 0.05, 0.14, "Vase_Red", r_top=0.03)  # red vase of flowers, as in the reference
    p.cyl((-4.05, 1.06, -2.78), 0.03, 0.05, "Vase_Red", r_top=0.035)
    rng = np.random.default_rng(80)
    for k in range(5):
        tip = (-4.05 + rng.uniform(-0.08, 0.08), 1.27 + rng.uniform(0, 0.1), -2.78 + rng.uniform(-0.05, 0.05))
        p.rod((-4.05, 1.08, -2.78), tip, 0.004, "Stem", seg=5)
        for j in range(5):
            a = j * 1.257
            p.ball((tip[0] + 0.016 * np.cos(a), tip[1], tip[2] + 0.016 * np.sin(a)), 0.015, "Flower_Red", seg=8)
        p.ball(tip, 0.01, "Fruit_Yellow", seg=8)
    p.leafy((-4.05, 1.1, -2.78), 6, 0.08, 0.022, 81, droop=0.3)
    p.box((-1.93, 0.92, -2.93), (-1.83, 1.1, -2.83), "Trim", 0.006)  # knife block
    for k in range(4):
        x = -1.915 + k * 0.023
        p.rod((x, 1.1, -2.88), (x, 1.18, -2.875), 0.008, "Black", seg=8)
    p.cyl((0.15, 0.92, -2.68), 0.06, 0.07, "Trim", r_top=0.13)  # wooden bowl of oranges
    for dx, dz, dy in ((-0.05, 0.0, 0.07), (0.04, 0.03, 0.07), (0.02, -0.05, 0.07), (-0.005, 0.0, 0.12)):
        p.ball((0.15 + dx, 0.92 + dy, -2.68 + dz), 0.045, "Fruit_Orange")
    p.cyl((4.45, 0.92, -2.62), 0.05, 0.01, "Plate_Pink")  # cake on a pink stand
    p.cyl((4.45, 0.93, -2.62), 0.012, 0.07, "Plate_Pink")
    p.cyl((4.45, 1.0, -2.62), 0.1, 0.01, "Plate_Pink")
    p.cyl((4.45, 1.01, -2.62), 0.075, 0.07, "Note_Yellow")
    p.cyl((4.45, 1.08, -2.62), 0.077, 0.012, "Plate_Pink")
    for k in range(6):
        p.ball((4.45 + 0.05 * np.cos(k * 1.05), 1.1, -2.62 + 0.05 * np.sin(k * 1.05)), 0.01, "Fruit_Red", seg=8)
    for x, mat in ((-2.15, "Plate_Pink"), (-2.11, "Note_Mint"), (-2.065, "Semi")):  # cookbooks
        p.box((x, 0.92, -2.97), (x + 0.036, 1.1, -2.83), mat)
    for k in range(4):  # spice jars
        glass_jar(p, 4.26 + k * 0.07, 0.92, -2.92, 0.025, 0.07, ("Lentil", "Fruit_Red", "Fruit_Green", "Rice")[k], lid="Black")
    return p


def oven(p, x0, x1, z):
    """Steel oven front flush with the cabinet fronts: glass door, bar handle, control strip."""
    p.box((x0, 0.12, z), (x1, 0.87, z + 0.02), "Appliance", 0.004)
    p.box((x0 + 0.04, 0.17, z + 0.02), (x1 - 0.04, 0.66, z + 0.026), "Black_Glass")
    p.rod((x0 + 0.06, 0.64, z + 0.075), (x1 - 0.06, 0.64, z + 0.075), 0.03, "Paper", seg=12)  # tea towel on the bar
    p.box((x0 + 0.08, 0.5, z + 0.07), (x1 - 0.08, 0.69, z + 0.078), "Paper")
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
    body.box((x0, 0.04, back), (x0 + 0.03, 1.9, face), "Appliance")
    body.box((x1 - 0.03, 0.04, back), (x1, 1.9, face), "Appliance")
    body.box((x0, 1.87, back), (x1, 1.9, face), "Appliance")
    body.box((x0, 0.04, back), (x1, 0.07, face), "Appliance")
    body.box((x0, 0.04, back), (x1, 1.9, back + 0.03), "Appliance")
    body.box((x0, 0.7, back), (x1, 0.73, face), "Appliance")  # divider: fridge above, freezer below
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
    y = 1.032  # shelf 1: eggs in their tray, tomatoes on the vine, a cheese wedge, butter
    food.box((2.62, y, -2.92), (2.92, y + 0.025, -2.76), "Cab_White", 0.004)
    for i in range(6):
        food.ball((2.67 + (i % 3) * 0.1, y + 0.05, -2.88 + (i // 3) * 0.08), 0.026, "Egg", seg=12, scale=(1, 1.3, 1))
    for x, z in ((2.98, -2.64), (3.07, -2.6), (3.03, -2.71)):
        food.ball((x, y + 0.035, z), 0.04, "Tomato", seg=14, scale=(1, 0.85, 1))
        food.cyl((x, y + 0.066, z), 0.008, 0.012, "Stem", seg=6)
    food.box((3.18, y, -2.8), (3.36, y + 0.06, -2.64), "Cheese", 0.006)
    food.box((2.66, y, -2.66), (2.86, y + 0.05, -2.58), "Note_Yellow", 0.004)
    y = 1.312  # shelf 2: milk and juice cartons, yoghurt pots, leftovers in a lidded box, jam and pickles
    carton(food, 2.65, y, -2.86, 0.075, 0.2, "Label_Blue")
    carton(food, 2.75, y, -2.86, 0.075, 0.18, "Fruit_Orange")
    for i in range(4):
        food.cyl((2.66 + i * 0.07, y, -2.62), 0.028, 0.07, "Ceramic", r_top=0.032, seg=16)
        food.cyl((2.66 + i * 0.07, y + 0.07, -2.62), 0.033, 0.004, ("Foil", "Label_Red")[i % 2], seg=16)
    food.box((2.95, y, -2.88), (3.22, y + 0.08, -2.66), "Shelf", 0.01)
    food.box((2.94, y + 0.08, -2.89), (3.23, y + 0.095, -2.65), "Fruit_Green", 0.005)
    glass_jar(food, 3.33, y, -2.7, 0.04, 0.1, "Fruit_Red", lid="Note_Yellow")
    glass_jar(food, 3.33, y, -2.86, 0.04, 0.12, "Fruit_Green", lid="Black")
    y = 1.592  # shelf 3: a lettuce, juice and water bottles, broccoli, a cake box
    food.ball((2.7, y + 0.06, -2.8), 0.07, "Leaf_B", seg=14, scale=(1, 0.8, 1))
    food.foliage((2.7, y + 0.05, -2.8), 0.1, 30, 70)
    bottle(food, 2.88, y, -2.72, 0.04, 0.24, "Fruit_Orange", cap="Fruit_Green")
    bottle(food, 2.98, y, -2.86, 0.035, 0.22, "Bottle_Green", cap="Steel", label="Label_Red")
    broccoli(food, 3.14, y, -2.74, 0.05)
    food.box((3.24, y, -2.9), (3.39, y + 0.12, -2.68), "Plate_Pink", 0.006)
    food.box((3.24, y + 0.03, -2.682), (3.39, y + 0.06, -2.678), "Paper")

    doors = []
    stock = ("Bottle_Green", "Ceramic", "Amber", "Fruit_Orange", "Plate_Mint", "Fruit_Red", "Fruit_Yellow")
    # French doors: each origin is its hinge, on the outer edge, so the web app can swing it around Y
    for n, (name, hinge, inner) in enumerate((("Fridge_Door_L", x0, x0 + 0.4475), ("Fridge_Door_R", x1, x1 - 0.4475))):
        d = Part(name, origin=(hinge, 0.73, face))
        d.box((hinge, 0.735, face), (inner, 1.9, face + 0.06), "Appliance", 0.008)
        toward = 1 if inner > hinge else -1
        d.box((hinge + toward * 0.04, 0.78, face - 0.02), (inner - toward * 0.02, 1.85, face), "Liner")
        hx = inner - toward * 0.04
        d.rod((hx, 0.95, face + 0.095), (hx, 1.68, face + 0.095), 0.012, "Steel")
        for y in (0.98, 1.65):
            d.box((hx - 0.01, y - 0.01, face + 0.06), (hx + 0.01, y + 0.01, face + 0.095), "Steel")
        b0, b1 = sorted((hinge + toward * 0.07, inner - toward * 0.04))
        for k, y in enumerate((0.82, 1.17, 1.5)):  # door bins: tray, clear front lip, bottles and jars
            d.box((b0, y, face - 0.1), (b1, y + 0.012, face - 0.02), "Liner")
            d.box((b0, y, face - 0.1), (b1, y + 0.07, face - 0.094), "Shelf")
            for bx in (b0, b1 - 0.008):
                d.box((bx, y, face - 0.1), (bx + 0.008, y + 0.07, face - 0.02), "Liner")
            for j in range(3):
                i = n * 3 + k * 2 + j
                cap, label = (("Black", "Paper"), ("Steel", "Label_Blue"), ("Fruit_Red", None))[i % 3]
                bottle(d, b0 + 0.06 + j * 0.105, y + 0.012, face - 0.058, 0.03, (0.2, 0.15, 0.24)[i % 3], stock[i % 7], cap, label)
        if toward == 1:  # water dispenser on the left door
            d.box((hinge + 0.12, 1.35, face + 0.06), (hinge + 0.3, 1.62, face + 0.064), "Black_Glass")
            d.box((hinge + 0.15, 1.38, face + 0.064), (hinge + 0.27, 1.5, face + 0.066), "Steel")
        doors.append(d)

    dr = Part("Fridge_Drawer", origin=(x0, 0.075, face))  # freezer: the web app slides it out along +z
    dr.box((x0, 0.075, face), (x1, 0.695, face + 0.06), "Appliance", 0.008)
    dr.rod((x0 + 0.14, 0.6, face + 0.095), (x1 - 0.14, 0.6, face + 0.095), 0.012, "Steel")
    for x in (x0 + 0.16, x1 - 0.16):
        dr.box((x - 0.01, 0.59, face + 0.06), (x + 0.01, 0.61, face + 0.095), "Steel")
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


def pantry_cabinet():
    """The pantry over the fridge (pin 03): two doors hinged on their outer edges (origins on the hinges, the web app
    swings them open around Y when the camera comes to the pantry) and the dry goods on its two shelves."""
    x0, x1, front, mid = 2.53, 3.47, -2.4, 3.0
    doors = []
    for name, hinge, inner in (("Pantry_Door_L", x0, mid - 0.002), ("Pantry_Door_R", x1, mid + 0.002)):
        d = Part(name, origin=(hinge, 1.95, front))
        lo, hi = sorted((hinge, inner))
        d.box((lo + 0.004, 1.95, front), (hi - 0.004, 2.74, front + 0.02), "Cab_White", 0.004)
        handle(d, inner - (0.04 if inner > hinge else -0.04), 1.99, 1.99, front + 0.02)
        doors.append(d)

    g = Part("Pantry_Goods")
    y = 1.97  # lower shelf: rice, pasta and beans in jars, cereal, oil and soy sauce
    for x, fill, r, h in ((2.63, "Rice", 0.055, 0.2), (2.76, "Pasta", 0.05, 0.24), (2.88, "Beans", 0.045, 0.16)):
        glass_jar(g, x, y, -2.75, r, h, fill)
    g.box((2.98, y, -2.9), (3.16, y + 0.28, -2.82), "Cereal", 0.004)
    g.box((3.0, y + 0.08, -2.82), (3.14, y + 0.22, -2.818), "Paper")
    bottle(g, 3.25, y, -2.75, 0.035, 0.3, "Bottle_Green", cap="Brass")
    bottle(g, 3.36, y, -2.68, 0.03, 0.24, "Amber")
    y = 2.35  # upper shelf: tins, spices, a bag of flour, honey
    for i, label in enumerate(("Label_Red", "Label_Blue", "Label_Red")):
        can(g, 2.64 + i * 0.09, y, -2.72, 0.038, 0.11, label)
    can(g, 2.64, y + 0.11, -2.72, 0.038, 0.11, "Label_Blue")
    for i in range(4):
        glass_jar(g, 2.96 + i * 0.06, y, -2.88, 0.022, 0.08, ("Lentil", "Fruit_Red", "Fruit_Green", "Rice")[i], lid="Black")
    g.box((2.94, y, -2.74), (3.12, y + 0.22, -2.6), "Paper", 0.01)
    g.rod((2.94, y + 0.22, -2.67), (3.12, y + 0.22, -2.67), 0.03, "Paper", seg=10)
    glass_jar(g, 3.3, y, -2.72, 0.05, 0.12, "Amber", lid="Brass")
    return [*doors, g]


# --- Island: oak top with a waterfall end, oak slats on the stool side, cooktop, pendants -------------------


def island():
    p = Part("Island")
    p.box((-0.65, 0.9, -1.1), (1.85, 0.95, -0.1), "Counter", 0.008)
    p.box((1.8, 0, -1.1), (1.85, 0.9, -0.1), "Counter", 0.008)  # waterfall end, the one the camera sees
    p.box((-0.55, 0.1, -1.0), (1.8, 0.9, -0.22), "Cab_White")
    p.box((-0.5, 0, -0.95), (1.8, 0.1, -0.27), "Plinth")
    for k in range(34):
        x = -0.54 + k * 0.069
        p.box((x, 0.1, -0.22), (x + 0.04, 0.88, -0.195), "Trim", 0.002)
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
    p.leafy((-0.45, 1.11, -0.9), 12, 0.13, 0.04, 60, stalk=0.12, droop=0.4)

    p.cyl((0.98, 0.956, -0.72), 0.1, 0.1, "Appliance")  # pot with a lid on the back-left burner (off)
    p.cyl((0.98, 1.056, -0.72), 0.104, 0.008, "Black", r_top=0.06)
    p.ball((0.98, 1.075, -0.72), 0.014, "Trim", seg=8)
    for dx in (-0.12, 0.12):
        p.box((0.98 + dx - 0.02, 1.02, -0.735), (0.98 + dx + 0.02, 1.035, -0.705), "Black")
    p.box((0.05, 0.95, -0.95), (0.4, 0.97, -0.75), "Oak", 0.005)  # chopping board with a knife
    p.box((0.12, 0.97, -0.86), (0.3, 0.973, -0.84), "Steel")
    p.box((0.3, 0.97, -0.865), (0.38, 0.985, -0.835), "Black", 0.003)

    for x in (0.05, 1.18):  # two copper dome pendants over the island; the cords run up out of the cut-away room
        # Bottom at 1.98: lower and the cooking close-up (VIEWS.cooking in KitchenScene.tsx) clips them at the top
        p.rod((x, 2.19, -0.6), (x, 3.4, -0.6), 0.004, "Black", seg=6)
        p.cyl((x, 2.16, -0.6), 0.03, 0.03, "Copper")
        p.cyl((x, 1.98, -0.6), 0.15, 0.18, "Copper", r_top=0.035)
        p.cyl((x, 1.977, -0.6), 0.14, 0.004, "Bulb")
    return p


def stools():
    p = Part("Stools")
    for x in (-0.3, 0.35, 1.0):
        z = 0.2
        p.cyl((x, 0.66, z), 0.19, 0.05, "Oak", seg=32)
        p.cyl((x, 0.71, z), 0.17, 0.03, "Gingham", r_top=0.15, seg=32)  # red gingham cushion, as in the reference
        for sx in (-1, 1):
            for sz in (-1, 1):  # splayed legs, thicker at the seat
                p.rod((x + sx * 0.17, 0, z + sz * 0.17), (x + sx * 0.09, 0.66, z + sz * 0.09), 0.013, "Trim", r_top=0.026, seg=10)
        r = 0.138  # where the legs are at footrest height
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            p.rod((x + a[0] * r, 0.26, z + a[1] * r), (x + b[0] * r, 0.26, z + b[1] * r), 0.01, "Trim", seg=8)
    return p


# --- Left wall: open oak shelves (decor since the pantry moved over the fridge) and the expiry pin board ---


def open_shelves():
    p = Part("Open_Shelves")
    x0, x1, z0, z1 = -5.0, -4.72, -0.6, 1.0
    x = -4.85
    p.box((x0, 0.75, z0), (x0 + 0.012, 1.9, z1), "Cab_White")
    for z in (z0, z1 - 0.03):
        p.box((x0, 0.75, z), (x1, 1.9, z + 0.03), "Trim", 0.003)
    for y in (0.75, 1.13, 1.51, 1.87):
        p.box((x0, y, z0), (x1, y + 0.03, z1), "Trim", 0.003)

    def jar(y, z, mat="Amber", r=0.06, h=0.16):
        glass_jar(p, x, y, z, r, h, {"Ceramic": "Rice", "Amber": "Lentil", "Bottle_Green": "Beans"}[mat])

    def plate(y, z, mat, r=0.12, out=0.0):  # stands on edge, leaning on the back panel
        p.rod((x0 + 0.03 + out, y + r, z), (x0 + 0.044 + out, y + r + 0.004, z), r, mat, seg=24)

    def plant(y, z, seed):  # trailing pothos
        top = pot(p, x, y, z, 0.06, 0.09, "Pot_Clay")
        p.leafy((x, top, z), 14, 0.09, 0.035, seed, stalk=0.06, droop=0.85)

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
    p.cyl((4.0, 0, -1.62), 0.14, 0.46, "Cab_White", seg=32)  # recycling bin
    p.cyl((4.0, 0.46, -1.62), 0.145, 0.025, "Black", seg=24)
    return p


def corner_plant():
    p = Part("Plant")
    x, z = -4.5, 3.4  # front end of the left wall, past the pin board
    top = pot(p, x, 0, z, 0.2, 0.36, "Pot_Clay")
    p.leafy((x, top, z), 16, 0.34, 0.13, 50, stalk=0.55, droop=0.9)  # broad leaves on long stalks
    p.leafy((x, top, z), 14, 0.22, 0.08, 51, stalk=0.3, droop=0.6)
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

    for part in (room(), window_glass(), floor(), cabinets(), *fridge(), *pantry_cabinet(), island(), stools(), open_shelves(), board(), bin_(), corner_plant()):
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
            export_image_quality=90,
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
    # The glass lets the sun in; the pantry doors cast no shadow so the bake lights the shelves behind them, which
    # the web app shows when it swings the doors open
    for name in ("Window_Glass", "Pantry_Door_L", "Pantry_Door_R"):
        scene.collection.objects[name].visible_shadow = False
    sun_data = bpy.data.lights.new(PREFIX + "Sun", "SUN")
    sun_data.energy = 2.4
    sun_data.color = linear("#ffd9ab")[:3]
    sun_data.angle = 0.05
    sun = bpy.data.objects.new(PREFIX + "Sun", sun_data)
    # Travels from behind the back wall towards the front left: it only gets in through the window grid
    sun.rotation_euler = b3((-0.3, -0.5, 0.81)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)

    flat = [n for mat, _ in bake_nodes for n in mat.node_tree.nodes if n.type == "NORMAL_MAP"]
    for n in flat:
        n.inputs["Strength"].default_value = 0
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
        for n in flat:
            n.inputs["Strength"].default_value = 1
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
    out.filepath_raw = str(LIGHTMAP_OUT)
    out.file_format = "JPEG"
    out.save(quality=92)
    bpy.data.images.remove(target)
    print(f"baked {out.filepath_raw}")


kitchen = build()
lightmap_uvs(kitchen)
if globals().get("EXPORT", True):  # a preview run through the MCP sets EXPORT = False
    export(kitchen)
    bake_lightmap(kitchen)
