"""Builds the toy-box kitchen for Smart Food Guardian (v3, 2026-11-28), exports it and bakes its lighting.

v3 follows the user's second reference as a small diorama: a 4 x 4 m room in an L, a thick floor slab and two thick
walls whose cream cut faces show (the box), matt clay-like flat colours with rounded edges, a checker floor and striped
splashback. Left wall: the range under a copper hood. Back wall: the sink under the window, an open shelf, the pin
board and, at the right end, the black fridge with the pantry cabinet over it. In the middle a round table in a gingham
cloth with the scanner tablet. v2 (scripts/build_kitchen_scene_v2.py, the long room) and v1 are kept as backups.

Outputs, both read by src/components/canvas/KitchenScene.tsx:
  public/models/kitchen_scene_v3.glb      geometry, materials, textures, two UV sets
  public/models/kitchen_lightmap_v3.jpg   Cycles-baked sun + sky lighting for the second UV set

Run inside Blender 4.2+ (Scripting tab, the Blender MCP, or `blender -b --python scripts/build_kitchen_scene_v3.py`).
It creates or refills the scene "SFG_Kitchen" and leaves every other scene in the file alone.

All numbers are in the web app's coordinates: metres, Y up, +Z towards the open front of the room, room x -2..2,
z -2..2, walls WALL_H high. The fridge, its tower and the pantry keep v1's numbers and are moved by SHIFT.
KitchenScene.tsx (VIEWS, PINS, FRIDGE_MOTION, PANTRY_MOTION) relies on the same numbers and on the object names
Fridge_Door_L / Fridge_Door_R / Pantry_Door_L / Pantry_Door_R, whose origins are the door hinges, and Fridge_*,
Pantry_* and Board for what a click opens. The retro fridge (2026-11-28) opens as Fridge_Freezer (the small top door)
and Fridge_Door (the big one), both hinged on the right.
"""

from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SCENE = "SFG_Kitchen"
PREFIX = "SFG_"  # meshes, materials, images, lights and worlds owned by this script; rebuilt on every run
OUT = Path(__file__).resolve().parent.parent / "public" / "models" / "kitchen_scene_v3.glb"
LIGHTMAP_OUT = OUT.with_name("kitchen_lightmap_v3.jpg")
LIGHTMAP_PHONE = OUT.with_name("kitchen_lightmap_v3_2k.jpg")
LIGHTMAP_SIZE = 4096  # desktop; a 2048 copy (LIGHTMAP_PHONE) keeps a phone's GPU memory down
LIGHTMAP_RANGE = 3.0  # the JPEG stores lighting / LIGHTMAP_RANGE; KitchenScene.tsx multiplies it back
WALL_H = 3.0
T = 0.18  # wall and slab thickness: their cut faces are the box
SHIFT = (-1.55, 0.0, 1.0)  # moves the fridge, its tower and the pantry (v1 numbers) to the back-right corner

# name: (sRGB hex, roughness, metallic, emission strength). Matt and flat like modelling clay; only the floor, the
# splashback and the cloth have a pattern (TEXTURED), and white ("#ffffff") leaves their texture colour as it is.
MATERIALS = {
    "Wall": ("#f2ede4", 0.9, 0, 0),  # warm cream paint (sage palette, 2026-11-28: the coral clashed with the app)
    "Cut": ("#faf7f1", 0.9, 0, 0),  # the cut faces of the walls
    "Base": ("#b9c7a8", 0.85, 0, 0),  # the slab's edge
    "Stripes": ("#ffffff", 0.6, 0, 0),
    "Checker": ("#ffffff", 0.55, 0, 0),
    "Counter": ("#d9b88c", 0.75, 0, 0),  # light oak worktops and shelves
    "Trim": ("#c4a072", 0.75, 0, 0),  # darker oak: window frame, skirting, bowls
    "Range": ("#f1dda6", 0.6, 0, 0),  # the retro range, butter yellow
    "Copper": ("#c9a46a", 0.5, 0, 0),  # muted brass: hood, pot, clock, rail
    "Fridge_Green": ("#7ea35c", 0.45, 0, 0),  # the retro fridge, olive like the reference (2026-11-28)
    "Sink": ("#f6f2ec", 0.4, 0, 0),
    "Sink_In": ("#dfe3e4", 0.35, 0, 0),
    "Bread": ("#d99a55", 0.8, 0, 0),
    # Black base + emission below the web scene's Bloom threshold (1.1): the panes glow but do not haze
    "Window_Glow": ("#fff0cf", 0.9, 0, 0.95),
    "Cab_White": ("#f7f3ec", 0.8, 0, 0),
    "Plinth": ("#e6e1d6", 0.8, 0, 0),
    "Black": ("#2a2a2c", 0.6, 0, 0),
    "Steel": ("#a4a8ad", 0.35, 1.0, 0),
    "Brass": ("#d4a64c", 0.35, 1.0, 0),
    "Foil": ("#d9dadc", 0.35, 1.0, 0),
    "Liner": ("#f4f5f5", 0.6, 0, 0),
    "Shelf": ("#e3ecee", 0.4, 0, 0),
    "Black_Glass": ("#1a1b1d", 0.2, 0, 0),
    "Burner_Red": ("#ff4a2e", 0.5, 0, 3),
    "Burner_Off": ("#3a3d40", 0.6, 0, 0),
    "Wood": ("#a8744f", 0.75, 0, 0),
    "Oak": ("#d9aa78", 0.75, 0, 0),
    "Cork": ("#dcbf97", 0.95, 0, 0),
    "Paper": ("#faf7f2", 0.85, 0, 0),
    "Cell": ("#ebe4da", 0.85, 0, 0),
    "Note_Yellow": ("#ffdf9e", 0.85, 0, 0),
    "Note_Mint": ("#a9c9b4", 0.85, 0, 0),
    "Fresh": ("#3d8b5e", 0.8, 0, 0),
    "Semi": ("#d98a2b", 0.8, 0, 0),
    "Rotten": ("#c84b4b", 0.8, 0, 0),
    "Ceramic": ("#faf7f2", 0.5, 0, 0),
    "Amber": ("#cf8d4c", 0.5, 0, 0),
    "Plate_Sand": ("#edd9bf", 0.6, 0, 0),
    "Plate_Mint": ("#a9c9b4", 0.6, 0, 0),
    "Plate_Pink": ("#f0b3a6", 0.6, 0, 0),
    "Leaf_A": ("#4f9a48", 0.8, 0, 0),
    "Leaf_B": ("#86bb62", 0.8, 0, 0),
    "Leaf_C": ("#3a7a3c", 0.8, 0, 0),
    "Stem": ("#6e9443", 0.8, 0, 0),
    "Soil": ("#5a3e2c", 0.95, 0, 0),
    "Pot_Clay": ("#c8886c", 0.85, 0, 0),
    "Vase_Red": ("#c4283a", 0.5, 0, 0),
    "Flower_Red": ("#e0464c", 0.8, 0, 0),
    "Fruit_Red": ("#d2452f", 0.6, 0, 0),
    "Fruit_Orange": ("#f08d2a", 0.6, 0, 0),
    "Fruit_Yellow": ("#f0c03a", 0.6, 0, 0),
    "Fruit_Green": ("#88b04f", 0.6, 0, 0),
    "Tomato": ("#e03d2c", 0.5, 0, 0),
    "Carrot": ("#ef7a2c", 0.7, 0, 0),
    "Broccoli": ("#4f8a3a", 0.9, 0, 0),
    "Egg": ("#f4e6cf", 0.7, 0, 0),
    "Milk": ("#f9f9f7", 0.7, 0, 0),
    "Cheese": ("#f5cb4a", 0.7, 0, 0),
    "Label_Blue": ("#4a78c0", 0.7, 0, 0),
    "Label_Red": ("#d8473c", 0.7, 0, 0),
    "Rice": ("#f1ead9", 0.9, 0, 0),
    "Pasta": ("#ebc47a", 0.85, 0, 0),
    "Beans": ("#8f3d30", 0.7, 0, 0),
    "Lentil": ("#df8c3a", 0.85, 0, 0),
    "Cereal": ("#ecb53a", 0.8, 0, 0),
    "Bottle_Green": ("#3a6a46", 0.4, 0, 0),
    "Pancake": ("#e0ab68", 0.8, 0, 0),
    "Gingham": ("#ffffff", 0.9, 0, 0),
    "Under_Light": ("#ffe6bd", 0.5, 0, 3),
    "Screen": ("#bfe6d2", 0.3, 0, 1.0),
}

# material -> (texture, metres per repeat). The first UV set is a world-space box projection (Part.finish), so the
# floor tiles land on the room's 0.4 m grid and the stripes keep one width on both walls.
TEXTURED = {
    "Stripes": ("stripes", 0.32),  # 8 cm stripes
    "Checker": ("checker", 0.8),
    "Gingham": ("gingham", 0.12),
}

# Colour textures that also get a normal map from their height: the grout lines catch the env light
MAPS = {
    "checker": lambda: checker(15, "#c9d6bc", "#f7f3ea", 2),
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
    rgb[grout] = linear("#e9e6dc")[:3]
    return rgb, np.where(grout, 0.0, 1.0)


def stripes(a, b, n, size=512):
    """n stripes of each colour across U, running up the wall."""
    u = (np.arange(size) * 2 * n // size) % 2
    row = np.where(u[:, None] == 0, np.array(linear(a)[:3]), np.array(linear(b)[:3]))
    return np.broadcast_to(row[None], (size, size, 3)) * (0.97 + 0.03 * noise(size, 16, 1.0))[..., None]


def gingham(size=256, n=4):
    """Sage and white check: white, pale sage where one band crosses, sage where both do."""
    band = (np.arange(size) * 2 * n // size) % 2
    tones = np.array([linear(c)[:3] for c in ("#f8f6f0", "#cddbc1", "#8fae7f")])
    return tones[band[:, None] + band[None, :]]


def normal_from(height, strength=2.5):
    """Tangent-space normal map (OpenGL / glTF: +Y along V) as 0..1 values."""
    du = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    dv = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    n = np.stack([-du * strength, -dv * strength, np.ones_like(height)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


TEXTURES = {
    "stripes": lambda: stripes("#b5c9a6", "#f7f3ea", 2),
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
        self.shift = (0, 0, 0)  # added to the object's location at finish (SHIFT for the fridge corner)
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

    def box(self, a, b, mat, bevel=0.0, top=None, faces=None):
        """Box between corners a and b. bevel rounds every edge (more segments the rounder it is: the toy look).
        top = (x0, x1, z0, z1) moves the top face to that rectangle: a tapered box (the hood). faces = {app direction:
        material} paints the faces pointing that way (the inside of a wall)."""
        lo, hi = b3(a), b3(b)
        size = (abs(hi.x - lo.x), abs(hi.y - lo.y), abs(hi.z - lo.z), 1)
        centre = (lo + hi) / 2 - self.origin
        matrix = Matrix.Translation(centre) @ Matrix.Diagonal(size)
        verts = bmesh.ops.create_cube(self.bm, size=1, matrix=matrix)["verts"]
        if top:
            x0, x1, z0, z1 = top
            for v in verts:
                if v.co.z > centre.z:  # Blender y is -app z
                    v.co.x = (x0 if v.co.x < centre.x else x1) - self.origin.x
                    v.co.y = (-z1 if v.co.y < centre.y else -z0) - self.origin.y
        made = self._paint(verts, mat)
        for direction, other in (faces or {}).items():
            if other not in self.slots:
                self.slots.append(other)
            for f in made:
                if Vector((f.normal.x, f.normal.z, -f.normal.y)).dot(Vector(direction)) > 0.9:
                    f.material_index = self.slots.index(other)
        if bevel:
            edges = list({e for f in made for e in f.edges})
            segments = 1 if bevel < 0.01 else 3 if bevel < 0.03 else 5
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=segments, affect="EDGES", profile=0.5)

    def rod(self, p0, p1, r, mat, r_top=None, seg=16, round=0.0):
        """Cylinder (or cone frustum) from p0 to p1; r is the radius at p0. round bevels the rims of both caps."""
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
        if round:
            rims = list({e for v in verts for e in v.link_edges if any(len(f.verts) > 4 for f in e.link_faces)})
            bmesh.ops.bevel(self.bm, geom=rims, offset=round, segments=3, affect="EDGES", profile=0.5)
        return verts

    def cyl(self, base, r, h, mat, r_top=None, seg=32, round=0.0):
        """Upright cylinder standing on `base`."""
        return self.rod(base, (base[0], base[1] + h, base[2]), r, mat, r_top, seg, round)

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
        # Rounded, not faceted: everything smooth, edges over 50 degrees sharp, and normals weighted by face area so a
        # big flat face stays flat next to its bevel (the exporter applies the modifier)
        for poly in mesh.polygons:
            poly.use_smooth = True
        mesh.set_sharp_from_angle(angle=0.87)
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = self.origin + b3(self.shift)
        obj.modifiers.new("Weighted", "WEIGHTED_NORMAL").keep_sharp = True
        scene.collection.objects.link(obj)


def knob(part, at, facing=(0, 0, 1)):
    """Round brass knob standing out of a front; `facing` is the front's outward direction."""
    x, y, z = at
    fx, _, fz = facing
    part.rod(at, (x + fx * 0.024, y, z + fz * 0.024), 0.009, "Brass", seg=10)
    part.ball((x + fx * 0.04, y, z + fz * 0.04), 0.022, "Brass", seg=14)


def handle(part, x, y0, y1, z):
    """Knob on a front that faces +z: near the top of a base door, near the bottom of a wall door."""
    knob(part, (x, y1 if y1 < 1.2 else y0, z))


def pot(part, x, y, z, r, h, mat="Ceramic"):
    """Tapered pot with a rim, soil and a saucer. Returns the height of the soil."""
    part.cyl((x, y, z), r * 0.85, 0.014, mat, round=0.005)
    part.cyl((x, y + 0.012, z), r * 0.72, h, mat, r_top=r)
    part.cyl((x, y + h - 0.01, z), r * 1.08, 0.024, mat, round=0.009)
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


# --- The box: slab, two thick walls with the window, the floor ----------------------------------------------


def room():
    p = Part("Room")
    wx0, wx1, wy0, wy1 = -1.1, 0.3, 1.2, 2.15  # the window, over the sink
    # The slab stops 4 mm under the floor quad (no z-fighting); the walls start there too. One rounded box per wall,
    # its cut faces cream and its inside painted
    p.box((-2 - T, -T, -2 - T), (2, -0.004, 2), "Base", 0.03)
    p.box((-2 - T, -0.004, -2 - T), (-2, WALL_H, 2), "Cut", 0.03, faces={(1, 0, 0): "Wall"})
    p.box((-2 - T, -0.004, -2 - T), (2, WALL_H, -2), "Cut", 0.03, faces={(0, 0, 1): "Wall"})

    p.box((wx0 - 0.09, wy0 - 0.06, -2.0), (wx1 + 0.09, wy0 + 0.01, -1.84), "Trim", 0.025)  # sill
    bar = 0.07  # the frame stands out of the wall, with a cross of muntins
    for a, b in (((wx0, wy1 - bar), (wx1, wy1)), ((wx0 - 0.02, wy0), (wx0 + bar, wy1)), ((wx1 - bar, wy0), (wx1 + 0.02, wy1))):
        p.box((a[0], a[1], -2.0), (b[0], b[1], -1.93), "Trim", 0.02)
    xm, ym = (wx0 + wx1) / 2, (wy0 + wy1) / 2
    p.box((xm - 0.028, wy0, -1.995), (xm + 0.028, wy1, -1.95), "Trim", 0.014)
    p.box((wx0, ym - 0.028, -1.995), (wx1, ym + 0.028, -1.95), "Trim", 0.014)

    p.box((-2, 0, 0.6), (-1.97, 0.1, 2), "Trim", 0.012)  # skirting on the free part of the left wall
    p.rod((-2, 2.3, 1.0), (-1.96, 2.3, 1.0), 0.17, "Copper", seg=40, round=0.014)  # wall clock
    p.rod((-1.96, 2.3, 1.0), (-1.955, 2.3, 1.0), 0.14, "Paper", seg=40)
    p.box((-1.955, 2.3, 0.993), (-1.948, 2.41, 1.007), "Black", 0.003)
    p.box((-1.955, 2.293, 1.0), (-1.948, 2.307, 1.08), "Black", 0.003)
    p.ball((-1.95, 2.3, 1.0), 0.012, "Copper", seg=10)
    for z0, z1, y0, y1, mat in ((1.3, 1.72, 1.45, 1.95, "Plate_Mint"), (1.8, 2.0, 1.6, 1.85, "Plate_Pink")):  # prints
        p.box((-2, y0, z0), (-1.965, y1, z1), "Trim", 0.012)
        p.box((-1.965, y0 + 0.045, z0 + 0.045), (-1.96, y1 - 0.045, z1 - 0.045), mat, 0.003)
    return p


def window_glass():
    p = Part("Window_Glass")  # the glowing panes, on the wall inside the frame
    p.box((-1.1, 1.2, -1.996), (0.3, 2.15, -1.99), "Window_Glow")
    return p


def floor():
    p = Part("Floor")  # one quad; the tiles and their grout are in the "checker" texture
    p.quad([b3(c) for c in ((-2, 0, 2), (2, 0, 2), (2, 0, -2), (-2, 0, -2))], "Checker")
    return p


# --- The L of cabinets: left run with the range gap, back run with the sink; splashback, shelf, counter things


def cabinets():
    p = Part("Cabinets")
    lf, bf = -1.4, -1.4  # x of the left run's fronts, z of the back run's fronts
    r0, r1 = -0.7, 0.05  # the range stands in the left run between these z
    for a, b in ((-2.0, r0), (r1, 0.6)):  # left run carcasses and worktops
        p.box((-2, 0.08, a), (lf, 0.88, b), "Cab_White", 0.012)
        p.box((-2, 0, a), (lf - 0.05, 0.08, b), "Plinth", 0.01)
        p.box((-2, 0.87, max(a, bf + 0.05)), (lf + 0.05, 0.94, b), "Counter", 0.028)
    p.box((-1.4, 0.08, -2), (0.85, 0.88, bf), "Cab_White", 0.012)  # back run
    p.box((-1.4, 0, -2), (0.85, 0.08, bf - 0.05), "Plinth", 0.01)

    def front_x(z0, z1):  # left run unit: a drawer over a door, facing +x
        p.box((lf, 0.705, z0 + 0.012), (lf + 0.03, 0.86, z1 - 0.012), "Cab_White", 0.014)
        knob(p, (lf + 0.03, 0.78, (z0 + z1) / 2), (1, 0, 0))
        p.box((lf, 0.1, z0 + 0.012), (lf + 0.03, 0.685, z1 - 0.012), "Cab_White", 0.014)
        knob(p, (lf + 0.03, 0.6, z1 - 0.07), (1, 0, 0))

    def front_z(x0, x1, drawer=True):  # back run unit, facing +z
        if drawer:
            p.box((x0 + 0.012, 0.705, bf), (x1 - 0.012, 0.86, bf + 0.03), "Cab_White", 0.014)
            knob(p, ((x0 + x1) / 2, 0.78, bf + 0.03))
        p.box((x0 + 0.012, 0.1, bf), (x1 - 0.012, 0.685 if drawer else 0.86, bf + 0.03), "Cab_White", 0.014)
        knob(p, (x1 - 0.07, 0.6, bf + 0.03))

    front_x(-1.4, r0)
    front_x(r1, 0.6)
    front_z(-1.4, -0.75)
    for x0, x1 in ((-0.75, -0.45), (-0.45, -0.15)):  # two doors under the sink
        front_z(x0, x1, drawer=False)
    front_z(-0.15, 0.35)
    front_z(0.35, 0.85)

    p.box((-2, 0.87, -2), (0.85, 0.94, bf + 0.05), "Counter", 0.028)  # one worktop; the sink sits on it
    sx0, sx1, sz0, sz1 = -0.74, -0.16, -1.94, -1.5
    p.box((sx0, 0.94, sz0), (sx1, 0.95, sz1), "Sink_In", 0.004)  # the basin: a floor and four chubby walls
    for a, b in (((sx0, sz0), (sx0 + 0.045, sz1)), ((sx1 - 0.045, sz0), (sx1, sz1)), ((sx0, sz0), (sx1, sz0 + 0.045)), ((sx0, sz1 - 0.045), (sx1, sz1))):
        p.box((a[0], 0.94, a[1]), (b[0], 1.02, b[1]), "Sink", 0.02)
    p.cyl((-0.45, 0.95, -1.72), 0.028, 0.004, "Steel", round=0.001)
    p.cyl((-0.45, 0.94, -1.98), 0.035, 0.03, "Brass", round=0.01)  # gooseneck tap
    p.rod((-0.45, 0.96, -1.97), (-0.45, 1.27, -1.97), 0.022, "Brass", seg=16)
    p.ball((-0.45, 1.27, -1.97), 0.024, "Brass", seg=14)
    p.rod((-0.45, 1.27, -1.97), (-0.45, 1.31, -1.87), 0.02, "Brass", seg=16)
    p.ball((-0.45, 1.31, -1.87), 0.022, "Brass", seg=14)
    p.rod((-0.45, 1.31, -1.87), (-0.45, 1.22, -1.78), 0.019, "Brass", r_top=0.024, seg=16, round=0.006)
    for x in (-0.6, -0.3):
        p.cyl((x, 0.94, -1.97), 0.026, 0.045, "Brass", round=0.008)
        p.ball((x, 1.0, -1.97), 0.022, "Brass", seg=12)

    # Striped splashback on both walls, worktop up to 1.6 m, round the window
    for (x0, y0), (x1, y1) in (((-2, 0.94), (-1.1, 1.6)), ((-1.1, 0.94), (0.3, 1.15)), ((0.3, 0.94), (0.85, 1.6))):
        p.box((x0, y0, -1.994), (x1, y1, -1.988), "Stripes")
    p.box((-1.994, 0.94, -2), (-1.988, 1.6, 0.6), "Stripes")
    for x0, x1 in ((-2, -1.1), (0.3, 0.85)):  # a rail along the top of the stripes, either side of the window
        p.box((x0, 1.6, -1.994), (x1, 1.63, -1.97), "Trim", 0.006)
    p.box((-1.994, 1.6, -2), (-1.97, 1.63, 0.6), "Trim", 0.006)

    # Open shelf high on the back wall, left of the window: plates on edge, bowls, mugs
    x0, x1, y0, y1, d = -1.95, -1.2, 1.85, 2.45, -1.74
    for y in (y0, (y0 + y1) / 2, y1 - 0.035):
        p.box((x0, y, -2), (x1, y + 0.035, d), "Counter", 0.008)
    for x in (x0, x1 - 0.035):
        p.box((x, y0, -2), (x + 0.035, y1, d), "Counter", 0.008)
    for k, mat in enumerate(("Plate_Mint", "Plate_Sand", "Plate_Pink", "Ceramic")):
        x = x0 + 0.1 + k * 0.05
        p.rod((x, y0 + 0.035 + 0.11, -1.97), (x + 0.018, y0 + 0.035 + 0.11, -1.96), 0.11, mat, seg=28, round=0.004)
    for k in range(3):
        p.cyl((-1.48, y0 + 0.035 + k * 0.03, -1.86), 0.09 - k * 0.008, 0.03, ("Ceramic", "Plate_Mint", "Plate_Pink")[k], r_top=0.1 - k * 0.008, round=0.004)
    ym = (y0 + y1) / 2 + 0.035
    for k, mat in enumerate(("Plate_Pink", "Ceramic", "Plate_Mint")):
        x = x0 + 0.12 + k * 0.2
        p.cyl((x, ym, -1.86), 0.045, 0.1, mat, round=0.006)
        p.box((x + 0.04, ym + 0.025, -1.865), (x + 0.075, ym + 0.08, -1.855), mat, 0.006)
    herb(p, -1.35, ym, -1.88, 0.06, 34)

    # On the worktops: oranges in a wooden bowl, a cake stand, a dish rack, a red vase of flowers, herbs on the sill,
    # oil and soy sauce, spice jars and a utensil crock by the range
    p.cyl((-1.72, 0.94, -1.72), 0.08, 0.1, "Trim", r_top=0.17, round=0.01)
    for dx, dz, dy in ((-0.06, 0.0, 0.1), (0.05, 0.04, 0.1), (0.02, -0.06, 0.1), (0.0, 0.0, 0.16)):
        p.ball((-1.72 + dx, 0.94 + dy, -1.72 + dz), 0.06, "Fruit_Orange", seg=16)
    p.box((0.32, 0.94, -1.86), (0.72, 0.97, -1.6), "Trim", 0.012)  # bread board with a loaf
    p.ball((0.52, 1.03, -1.73), 0.08, "Bread", seg=24, scale=(1.7, 0.75, 1))
    for k in range(4):
        x = 0.42 + k * 0.065
        p.box((x - 0.006, 1.075, -1.77), (x + 0.006, 1.082, -1.69), "Pancake", 0.003)
    p.box((0.6, 0.97, -1.66), (0.7, 0.985, -1.62), "Trim", 0.004)  # bread knife
    p.box((0.42, 0.97, -1.645), (0.6, 0.976, -1.625), "Steel", 0.002)
    p.box((-0.12, 0.94, -1.9), (0.22, 0.965, -1.62), "Cab_White", 0.01)  # dish rack
    for k, mat in enumerate(("Ceramic", "Plate_Mint", "Plate_Sand")):
        x = -0.05 + k * 0.08
        p.rod((x, 1.08, -1.76), (x + 0.016, 1.08, -1.76), 0.12, mat, seg=28, round=0.004)
    for x, r in ((-0.88, 0.07), (0.12, 0.065)):
        herb(p, x, 1.2, -1.93, r, 30 + int(r * 100))
    for z, mat, h in ((-1.25, "Bottle_Green", 0.34), (-1.13, "Amber", 0.28)):
        bottle(p, -1.85, 0.94, z, 0.04, h, mat, cap="Brass")
    for k in range(4):
        glass_jar(p, -1.9, 0.94, -0.98 + k * 0.07, 0.028, 0.085, ("Lentil", "Fruit_Red", "Fruit_Green", "Rice")[k], lid="Black")
    p.cyl((-1.75, 0.94, 0.35), 0.07, 0.17, "Ceramic", round=0.01)  # utensil crock
    for dx, dz, mat in ((-0.025, 0.01, "Trim"), (0.025, -0.01, "Steel"), (0.0, 0.03, "Trim"), (0.03, 0.025, "Copper")):
        p.rod((-1.75 + dx, 1.05, 0.35 + dz), (-1.75 + dx * 2.5, 1.3, 0.35 + dz * 2.5), 0.01, mat, seg=8)
        p.ball((-1.75 + dx * 2.5, 1.31, 0.35 + dz * 2.5), 0.026, mat, seg=12)
    # A copper rail on the left wall by the range, a ladle, a spatula and a whisk hanging from it
    p.rod((-1.97, 1.42, 0.1), (-1.97, 1.42, 0.58), 0.012, "Copper", seg=12)
    for z in (0.1, 0.58):
        p.rod((-2, 1.42, z), (-1.96, 1.42, z), 0.016, "Copper", seg=12, round=0.004)
    for k, z in enumerate((0.2, 0.33, 0.46)):
        p.rod((-1.97, 1.42, z), (-1.95, 1.38, z), 0.005, "Steel", seg=6)  # hook
        p.rod((-1.95, 1.38, z), (-1.95, 1.16, z), 0.008, ("Trim", "Black", "Steel")[k], seg=8)
        if k == 0:  # ladle bowl
            p.ball((-1.94, 1.12, z), 0.045, "Steel", seg=16, scale=(1, 0.55, 1))
        elif k == 1:  # spatula
            p.box((-1.958, 1.04, z - 0.04), (-1.942, 1.16, z + 0.04), "Black", 0.008)
        else:  # whisk
            p.ball((-1.95, 1.1, z), 0.035, "Steel", seg=10, scale=(1, 1.8, 1))
    return p


def range_():
    """Retro apricot range in the left run (pin 02): oven door with a window, brass knobs and bar, four black burners,
    a copper pot and a kettle."""
    p = Part("Range")
    x0, x1, z0, z1 = -2.0, -1.36, -0.7, 0.05
    zc = (z0 + z1) / 2
    p.box((x0, 0.05, z0), (x1, 0.92, z1), "Range", 0.06)
    for fz in (z0 + 0.08, z1 - 0.08):  # round feet
        p.cyl((x1 - 0.08, 0, fz), 0.03, 0.06, "Black", round=0.01)
        p.cyl((x0 + 0.1, 0, fz), 0.03, 0.06, "Black", round=0.01)
    p.box((x0, 0.86, z0), (x0 + 0.09, 1.08, z1), "Range", 0.04)  # back guard
    p.box((x1 - 0.01, 0.14, z0 + 0.06), (x1 + 0.035, 0.66, z1 - 0.06), "Range", 0.035)  # oven door
    p.box((x1 + 0.025, 0.26, z0 + 0.15), (x1 + 0.04, 0.54, z1 - 0.15), "Black_Glass", 0.02)
    p.rod((x1 + 0.08, 0.61, z0 + 0.1), (x1 + 0.08, 0.61, z1 - 0.1), 0.016, "Brass", seg=14, round=0.006)
    for z in (z0 + 0.12, z1 - 0.12):
        p.rod((x1 + 0.03, 0.61, z), (x1 + 0.08, 0.61, z), 0.011, "Brass", seg=10)
    p.rod((x1 + 0.08, 0.61, -0.42), (x1 + 0.08, 0.61, -0.23), 0.028, "Gingham", seg=16, round=0.01)  # tea towel
    p.box((x1 + 0.07, 0.38, -0.42), (x1 + 0.095, 0.61, -0.23), "Gingham", 0.01)
    for k in range(4):
        knob(p, (x1 + 0.01, 0.78, z0 + 0.15 + k * 0.15), (1, 0, 0))
    for k, (dx, dz) in enumerate(((0.12, -0.18), (0.12, 0.18), (-0.12, -0.18), (-0.12, 0.18))):
        x, z = -1.68 + dx, zc + dz
        p.cyl((x, 0.92, z), 0.12, 0.016, "Black", seg=32, round=0.006)
        p.cyl((x, 0.936, z), 0.08, 0.006, "Burner_Red" if k == 1 else "Burner_Off", seg=32, round=0.002)
    x, z = -1.56, zc - 0.18  # copper pot with a lid on the front-left burner
    p.cyl((x, 0.94, z), 0.12, 0.13, "Copper", seg=40, round=0.02)
    p.cyl((x, 1.07, z), 0.125, 0.02, "Copper", r_top=0.08, seg=40, round=0.009)
    p.ball((x, 1.1, z), 0.024, "Black", seg=12)
    for dz in (-0.145, 0.145):
        p.box((x - 0.028, 1.02, z + dz - 0.025), (x + 0.028, 1.045, z + dz + 0.025), "Copper", 0.011)
    x, z = -1.8, zc + 0.18  # white kettle at the back
    p.cyl((x, 0.94, z), 0.1, 0.16, "Ceramic", r_top=0.07, seg=40, round=0.03)
    p.cyl((x, 1.08, z), 0.05, 0.015, "Black", round=0.004)
    p.ball((x, 1.1, z), 0.016, "Black", seg=10)
    p.rod((x + 0.08, 0.98, z), (x + 0.15, 1.06, z), 0.016, "Ceramic", r_top=0.008, seg=10)
    for a, b in (((x - 0.06, 1.06, z), (x - 0.03, 1.16, z)), ((x - 0.03, 1.16, z), (x + 0.03, 1.16, z)), ((x + 0.03, 1.16, z), (x + 0.05, 1.07, z))):
        p.rod(a, b, 0.01, "Black", seg=8)
    return p


def hood():
    """Copper hood over the range, tapering up into its chimney."""
    p = Part("Hood")
    z0, z1 = -0.78, 0.13
    p.box((-2, 1.6, z0), (-1.4, 1.74, z1), "Copper", 0.045)
    p.box((-2, 1.72, z0 + 0.04), (-1.47, 2.22, z1 - 0.04), "Copper", 0.035, top=(-2, -1.75, -0.48, -0.17))
    p.box((-2, 2.18, -0.48), (-1.75, WALL_H, -0.17), "Copper", 0.03)
    p.box((-2, 1.6, z0 + 0.06), (-1.46, 1.62, z1 - 0.06), "Under_Light")
    return p


def fridge_tower():
    """Panels either side of the fridge, the pantry box over it with one shelf, and the crown (v1 numbers + SHIFT)."""
    p = Part("Tower")
    back, front, top = -3.0, -2.4, 2.75
    p.box((2.4, 0, back), (2.53, top, -2.36), "Cab_White", 0.012)
    p.box((3.47, 0, back), (3.55, top, -2.36), "Cab_White", 0.012)
    p.box((2.53, 1.94, back), (3.47, 1.97, front), "Cab_White")
    p.box((2.53, top - 0.03, back), (3.47, top, front), "Cab_White")
    p.box((2.53, 1.97, back), (3.47, top - 0.03, back + 0.02), "Liner")
    p.box((2.55, 2.33, back + 0.02), (3.45, 2.35, front - 0.02), "Counter", 0.004)
    p.box((2.38, top, back), (3.55, top + 0.12, -2.33), "Cab_White", 0.03)
    return p


def fridge():
    """Retro fridge after the reference (v1 numbers + SHIFT): a chubby olive body on chrome feet, a small freezer door
    over the big fridge door, both hinged on the right (origins on the hinge, at the doors' front: the web app swings
    them open around Y), chrome handles on the left, a badge and magnets; glass shelves, crispers and food inside."""
    x0, x1, back, face = 2.55, 3.45, -3.0, -2.47  # `face`: the carcass front, the doors' back plane
    split, G = 1.32, "Fridge_Green"  # freezer above, fridge below
    body = Part("Fridge_Body")
    for fx in (x0 + 0.07, x1 - 0.07):  # chrome feet
        for fz in (back + 0.1, face - 0.06):
            body.cyl((fx, 0, fz), 0.032, 0.07, "Steel", r_top=0.026, round=0.01)
    body.box((x0, 0.06, back), (x0 + 0.05, 1.92, face), G, 0.025)  # the shell: sides, top, bottom, back, divider
    body.box((x1 - 0.05, 0.06, back), (x1, 1.92, face), G, 0.025)
    body.box((x0, 1.86, back), (x1, 1.92, face), G, 0.03)
    body.box((x0, 0.06, back), (x1, 0.12, face), G, 0.025)
    body.box((x0, 0.06, back), (x1, 1.92, back + 0.04), G, 0.02)
    body.box((x0 + 0.03, split - 0.02, back + 0.02), (x1 - 0.03, split + 0.02, face), G, 0.015)
    ix0, ix1, ib = x0 + 0.05, x1 - 0.05, back + 0.04
    for y0, y1 in ((0.12, split - 0.02), (split + 0.02, 1.86)):  # white liners
        body.box((ix0, y0, ib), (ix0 + 0.006, y1, face), "Liner")
        body.box((ix1 - 0.006, y0, ib), (ix1, y1, face), "Liner")
        body.box((ix0, y0, ib), (ix1, y1, ib + 0.006), "Liner")
        body.box((ix0, y0, ib), (ix1, y0 + 0.006, face), "Liner")
        body.box((ix0, y1 - 0.006, ib), (ix1, y1, face), "Liner")
    for y in (0.37, 0.66, 0.95):  # glass shelves with a white front trim, short of the door bins
        body.box((ix0 + 0.006, y, ib + 0.006), (ix1 - 0.006, y + 0.012, -2.62), "Shelf", 0.004)
        body.box((ix0 + 0.006, y - 0.004, -2.632), (ix1 - 0.006, y + 0.018, -2.62), "Liner", 0.006)
    w = (ix1 - ix0) / 2 - 0.015
    for cx in (ix0 + 0.01, (ix0 + ix1) / 2 + 0.005):  # two crisper drawers with a grip
        body.box((cx, 0.13, ib + 0.01), (cx + w, 0.36, -2.6), "Shelf", 0.015)
        body.box((cx + 0.08, 0.3, -2.6), (cx + w - 0.08, 0.325, -2.588), "Liner", 0.006)
    body.box((2.85, split - 0.03, -2.85), (3.15, split - 0.021, -2.68), "Under_Light", 0.003)  # lamp
    body.box((ix0 + 0.006, 1.6, ib + 0.006), (ix1 - 0.006, 1.61, -2.6), "Liner", 0.003)  # freezer shelf

    food = Part("Fridge_Food")
    dz = -0.025  # clear of the door bins
    y = 0.382  # over the crispers: eggs in their tray, tomatoes, a cheese wedge, butter
    food.box((2.62, y, -2.92 + dz), (2.92, y + 0.025, -2.76 + dz), "Cab_White", 0.006)
    for i in range(6):
        food.ball((2.67 + (i % 3) * 0.1, y + 0.05, -2.88 + dz + (i // 3) * 0.08), 0.026, "Egg", seg=14, scale=(1, 1.3, 1))
    for x, z in ((2.98, -2.64), (3.07, -2.6), (3.03, -2.71)):
        food.ball((x, y + 0.035, z + dz), 0.04, "Tomato", seg=16, scale=(1, 0.85, 1))
        food.cyl((x, y + 0.066, z + dz), 0.008, 0.012, "Stem", seg=6)
    food.box((3.18, y, -2.8 + dz), (3.36, y + 0.06, -2.64 + dz), "Cheese", 0.01)
    food.box((2.66, y, -2.66 + dz), (2.86, y + 0.05, -2.6 + dz), "Note_Yellow", 0.008)
    y = 0.672  # milk and juice cartons, yoghurt pots, leftovers in a lidded box, jam and pickles
    carton(food, 2.65, y, -2.86 + dz, 0.075, 0.2, "Label_Blue")
    carton(food, 2.75, y, -2.86 + dz, 0.075, 0.18, "Fruit_Orange")
    for i in range(4):
        food.cyl((2.66 + i * 0.07, y, -2.63 + dz), 0.028, 0.07, "Ceramic", r_top=0.032, seg=20, round=0.004)
        food.cyl((2.66 + i * 0.07, y + 0.07, -2.63 + dz), 0.033, 0.006, ("Foil", "Label_Red")[i % 2], seg=20, round=0.002)
    food.box((2.95, y, -2.88 + dz), (3.22, y + 0.08, -2.66 + dz), "Shelf", 0.014)
    food.box((2.94, y + 0.08, -2.89 + dz), (3.23, y + 0.1, -2.65 + dz), "Fruit_Green", 0.008)
    glass_jar(food, 3.33, y, -2.7 + dz, 0.04, 0.1, "Fruit_Red", lid="Note_Yellow")
    glass_jar(food, 3.33, y, -2.86 + dz, 0.04, 0.12, "Fruit_Green", lid="Black")
    y = 0.962  # a lettuce, juice and water bottles, broccoli, a cake box
    food.ball((2.7, y + 0.06, -2.8 + dz), 0.07, "Leaf_B", seg=16, scale=(1, 0.8, 1))
    food.leafy((2.7, y + 0.03, -2.8 + dz), 14, 0.1, 0.05, 70, droop=0.5, mats=("Leaf_B", "Leaf_A"))
    bottle(food, 2.88, y, -2.72 + dz, 0.04, 0.24, "Fruit_Orange", cap="Fruit_Green")
    bottle(food, 2.98, y, -2.86 + dz, 0.035, 0.22, "Bottle_Green", cap="Steel", label="Label_Red")
    broccoli(food, 3.14, y, -2.74 + dz, 0.05)
    food.box((3.24, y, -2.9 + dz), (3.39, y + 0.12, -2.68 + dz), "Plate_Pink", 0.01)
    food.box((3.24, y + 0.03, -2.682 + dz), (3.39, y + 0.06, -2.678 + dz), "Paper")
    for x in (2.65, 2.72, 2.79):  # carrots and a pepper in the crisper, under the glass
        food.rod((x, 0.2, -2.9), (x + 0.02, 0.2, -2.68), 0.022, "Carrot", r_top=0.005, seg=12)
    food.ball((3.15, 0.22, -2.78), 0.06, "Fruit_Red", seg=16, scale=(1, 1.1, 1))
    y = split + 0.026  # freezer: dumplings, peas, an ice-cream tub; ice trays and fish on the shelf
    food.box((2.62, y, -2.92), (2.92, y + 0.08, -2.68), "Plate_Pink", 0.014)
    food.box((2.95, y, -2.9), (3.18, y + 0.12, -2.7), "Fruit_Green", 0.03)
    food.cyl((3.29, y, -2.8), 0.08, 0.12, "Ceramic", seg=32, round=0.012)
    food.cyl((3.29, y + 0.12, -2.8), 0.083, 0.02, "Plate_Pink", seg=32, round=0.008)
    for k in range(2):
        food.box((2.65, 1.61 + k * 0.032, -2.9), (2.95, 1.64 + k * 0.032, -2.72), "Plate_Mint", 0.01)
    food.box((3.0, 1.61, -2.9), (3.36, 1.71, -2.7), "Label_Blue", 0.02)

    doors = []
    stock = ("Bottle_Green", "Ceramic", "Amber", "Fruit_Orange", "Plate_Mint", "Fruit_Red", "Fruit_Yellow")
    for name, y0, y1 in (("Fridge_Door", 0.12, split - 0.008), ("Fridge_Freezer", split + 0.008, 1.92)):
        d = Part(name, origin=(x1, y0, face + 0.08))
        d.box((x0, y0, face), (x1, y1, face + 0.08), G, 0.045)
        d.box((x0 + 0.05, y0 + 0.05, face - 0.02), (x1 - 0.05, y1 - 0.05, face), "Liner", 0.014)  # inner liner
        hx, hz = x0 + 0.075, face + 0.08
        hy0, hy1 = (y1 - 0.42, y1 - 0.1) if name == "Fridge_Door" else (y0 + 0.08, y0 + 0.32)
        d.rod((hx, hy0, hz + 0.05), (hx, hy1, hz + 0.05), 0.018, "Steel", seg=16, round=0.01)  # chrome handle
        for y in (hy0 + 0.025, hy1 - 0.025):
            d.rod((hx, y, hz - 0.01), (hx, y, hz + 0.05), 0.013, "Steel", seg=12)
        b0, b1 = x0 + 0.08, x1 - 0.08
        for k, y in enumerate((0.28, 0.6, 0.92) if name == "Fridge_Door" else (1.48,)):  # bins on the inside
            d.box((b0, y, face - 0.1), (b1, y + 0.012, face - 0.02), "Liner", 0.005)
            d.box((b0, y, face - 0.1), (b1, y + 0.07, face - 0.092), "Shelf", 0.005)
            for j in range(4):
                i = k * 3 + j
                bx = b0 + 0.07 + j * 0.18
                if name == "Fridge_Door":
                    cap, label = (("Black", "Paper"), ("Steel", "Label_Blue"), ("Fruit_Red", None))[i % 3]
                    bottle(d, bx, y + 0.012, face - 0.058, 0.03, (0.2, 0.15, 0.24)[i % 3], stock[i % 7], cap, label)
                else:
                    d.box((bx - 0.05, y + 0.012, face - 0.09), (bx + 0.05, y + 0.1, face - 0.03), ("Plate_Mint", "Note_Yellow", "Plate_Pink", "Label_Blue")[j], 0.012)
        if name == "Fridge_Door":  # chrome badge, three magnets and a shopping list
            d.box((2.86, y1 - 0.085, hz), (3.14, y1 - 0.055, hz + 0.014), "Steel", 0.007)
            for mx, my, mat in ((3.05, 1.02, "Fruit_Red"), (3.24, 0.95, "Label_Blue"), (3.16, 0.82, "Fruit_Yellow")):
                d.rod((mx, my, hz), (mx, my, hz + 0.018), 0.032, mat, seg=24, round=0.007)
            d.box((2.86, 0.52, hz), (3.1, 0.8, hz + 0.004), "Paper", 0.002)
            for k in range(4):
                d.box((2.89, 0.58 + k * 0.045, hz + 0.004), (3.04 - (k % 2) * 0.04, 0.59 + k * 0.045, hz + 0.006), "Label_Blue")
            d.rod((2.98, 0.78, hz + 0.004), (2.98, 0.78, hz + 0.02), 0.024, "Fruit_Green", seg=20, round=0.006)
        doors.append(d)
    return [body, food, *doors]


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


# --- The middle: a round table in a gingham cloth with the scanner tablet; stools; the pin board; a big plant ---


def table():
    p = Part("Table")
    x, z = 0.35, 0.55
    # The cloth hangs to the floor in soft folds: the bottom ring of the skirt waves in and out
    centre = b3((x, 0, z)) - p.origin
    for v in p.cyl((x, 0.005, z), 0.66, 0.715, "Gingham", r_top=0.585, seg=96):
        if v.co.z < 0.3:
            d = v.co.xy - centre.xy
            d *= 1 + 0.05 * np.sin(11 * np.arctan2(d.y, d.x))
            v.co.x, v.co.y = centre.x + d.x, centre.y + d.y
    p.cyl((x, 0.71, z), 0.6, 0.04, "Gingham", seg=96, round=0.018)
    y = 0.75
    p.cyl((x - 0.18, y, z - 0.1), 0.07, 0.09, "Ceramic", r_top=0.18, seg=32, round=0.008)  # fruit bowl
    for dx, dz, dy, mat in ((-0.06, -0.02, 0.1, "Fruit_Orange"), (0.06, 0.03, 0.1, "Fruit_Red"), (0.02, -0.08, 0.105, "Fruit_Green"), (-0.01, 0.0, 0.16, "Fruit_Yellow")):
        p.ball((x - 0.18 + dx, y + dy, z - 0.1 + dz), 0.062, mat, seg=16)
    p.cyl((x + 0.2, y, z - 0.18), 0.13, 0.014, "Ceramic", seg=32, round=0.005)  # pancakes
    for k in range(3):
        p.cyl((x + 0.2, y + 0.014 + k * 0.02, z - 0.18), 0.08, 0.02, "Pancake", seg=24, round=0.006)
    p.ball((x + 0.2, y + 0.085, z - 0.18), 0.02, "Fruit_Red", seg=10)
    tx, tz = x + 0.15, z + 0.2  # the scanner: a tablet on a stand, turned to the camera
    p.box((tx - 0.1, y, tz - 0.05), (tx + 0.1, y + 0.015, tz + 0.05), "Black", 0.006)
    p.box((tx - 0.13, y + 0.015, tz - 0.012), (tx + 0.13, y + 0.21, tz), "Black", 0.008)
    p.box((tx - 0.115, y + 0.03, tz), (tx + 0.115, y + 0.195, tz + 0.003), "Screen")
    p.cyl((x - 0.2, y, z + 0.25), 0.045, 0.09, "Plate_Mint", round=0.006)  # mug
    p.box((x - 0.16, y + 0.025, z + 0.245), (x - 0.125, y + 0.07, z + 0.255), "Plate_Mint", 0.006)
    return p


def stools():
    p = Part("Stools")
    for x, z in ((-0.55, 0.95), (1.2, 0.15)):
        p.cyl((x, 0.5, z), 0.19, 0.055, "Oak", seg=40, round=0.022)
        p.cyl((x, 0.55, z), 0.172, 0.05, "Gingham", r_top=0.15, seg=40, round=0.022)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p.rod((x + sx * 0.15, 0, z + sz * 0.15), (x + sx * 0.09, 0.5, z + sz * 0.09), 0.018, "Trim", r_top=0.026, seg=10)
    return p


def board():
    """Expiry pin board on the back wall, right of the window (pin 05): a calendar sheet with the three freshness
    states as marked days, two notes, three pins."""
    p = Part("Board")
    x0, x1, y0, y1, z = 0.38, 0.82, 1.3, 1.86, -1.988
    p.box((x0, y0, z), (x1, y1, z + 0.03), "Oak", 0.01)
    p.box((x0 + 0.03, y0 + 0.03, z + 0.03), (x1 - 0.03, y1 - 0.03, z + 0.036), "Cork")
    sx0, sx1, sy0, sy1 = x0 + 0.05, x0 + 0.29, y0 + 0.06, y1 - 0.06
    p.box((sx0, sy0, z + 0.036), (sx1, sy1, z + 0.04), "Paper")
    p.box((sx0, sy1 - 0.06, z + 0.04), (sx1, sy1, z + 0.042), "Rotten")
    marks = {(0, 4): "Fresh", (1, 1): "Semi", (2, 3): "Rotten"}
    w, h = (sx1 - sx0 - 0.02) / 5, (sy1 - 0.07 - sy0 - 0.01) / 4
    for row in range(4):
        for col in range(5):
            cx, cy = sx0 + 0.01 + col * w, sy1 - 0.07 - (row + 1) * h
            p.box((cx + 0.004, cy + 0.004, z + 0.04), (cx + w - 0.004, cy + h - 0.004, z + 0.042), marks.get((row, col), "Cell"))
    p.box((x0 + 0.31, y1 - 0.2, z + 0.036), (x1 - 0.04, y1 - 0.06, z + 0.04), "Note_Yellow")
    p.box((x0 + 0.31, y0 + 0.08, z + 0.036), (x1 - 0.05, y0 + 0.24, z + 0.04), "Note_Mint")
    for x, y in ((x0 + 0.37, y1 - 0.08), (x0 + 0.35, y0 + 0.22), (sx0 + 0.12, sy1 + 0.015)):
        p.ball((x, y, z + 0.045), 0.016, "Rotten", seg=10)
    return p


def corner_plant():
    p = Part("Plant")
    x, z = -1.55, 1.55  # front end of the left wall
    top = pot(p, x, 0, z, 0.24, 0.42, "Pot_Clay")
    p.leafy((x, top, z), 16, 0.4, 0.16, 50, stalk=0.6, droop=0.9)
    p.leafy((x, top, z), 14, 0.27, 0.1, 51, stalk=0.35, droop=0.6)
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

    corner = [*fridge(), *pantry_cabinet(), fridge_tower()]
    for part in corner:
        part.shift = SHIFT
    for part in (room(), window_glass(), floor(), cabinets(), range_(), hood(), *corner, table(), stools(), board(), corner_plant()):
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


def bake_lightmap(scene, samples=256):  # 160 left the cabinet fronts mottled (2026-11-28)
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
    sky.inputs["Strength"].default_value = 0.8
    # The glass lets the sun in; the pantry doors cast no shadow so the bake lights the shelves behind them, which
    # the web app shows when it swings the doors open
    for name in ("Window_Glass", "Pantry_Door_L", "Pantry_Door_R"):
        scene.collection.objects[name].visible_shadow = False
    sun_data = bpy.data.lights.new(PREFIX + "Sun", "SUN")
    # Softer than v2's 2.4 (2026-11-28): the sun now falls straight on the cream walls, which burnt out on the web and
    # crossed the Bloom threshold (1.1) into a haze
    sun_data.energy = 1.5
    sun_data.color = linear("#ffd9ab")[:3]
    sun_data.angle = 0.2  # soft shadow edges, like the reference
    sun = bpy.data.objects.new(PREFIX + "Sun", sun_data)
    # From the open front right, over the camera's shoulder, onto the two walls (the window is mounted on the wall now)
    sun.rotation_euler = b3((-0.45, -0.8, -0.55)).to_track_quat("-Z", "Y").to_euler()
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
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, uv_layer="Lightmap", margin=16, use_clear=True)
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
    out.scale(LIGHTMAP_SIZE // 2, LIGHTMAP_SIZE // 2)
    out.filepath_raw = str(LIGHTMAP_PHONE)
    out.save(quality=92)
    bpy.data.images.remove(target)
    print(f"baked {LIGHTMAP_OUT} and {LIGHTMAP_PHONE}")


kitchen = build()
lightmap_uvs(kitchen)
if globals().get("EXPORT", True):  # a preview run through the MCP sets EXPORT = False
    export(kitchen)
    bake_lightmap(kitchen)
