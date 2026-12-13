# frontend/scripts

## Overview
Offline asset scripts that nobody runs during a build. `make_icons.py` draws the PWA icons. The three `build_kitchen_scene*.py` files are the first three versions of the 3D kitchen, kept as history: the app now loads `public/models/kitchen_walkthrough.glb`, which is built by scripts outside this repository. Their docstrings still say that `KitchenScene.tsx` reads their files and object names; that is no longer true. [../src/components/canvas/KitchenScene.tsx:MODEL_URL]

## Interface
- `uv run --directory ../backend python ../frontend/scripts/make_icons.py`, run from `frontend/`, writes `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` and `badge-96.png` to `public/icons`, and `src/app/apple-icon.png` (180 px). It takes no arguments. [make_icons.py:main]
- `leaf()` draws the leaf and `tile()` puts it on the ink square. [make_icons.py:leaf] [make_icons.py:tile]
- `blender -b --python scripts/build_kitchen_scene.py` (v1), `..._v2.py` or `..._v3.py` needs Blender 4.2+, takes no arguments, and can also be run from Blender's Scripting tab. [build_kitchen_scene.py:OUT] [build_kitchen_scene_v2.py:OUT] [build_kitchen_scene_v3.py:OUT]
- A global `EXPORT = False` set beforehand gives a preview: scene and UVs only, no file written. [build_kitchen_scene_v3.py:EXPORT]
- Outputs in `public/models`: v1 `kitchen_scene.glb` and `kitchen_lightmap.jpg`; v2 and v3 the same names with `_v2` / `_v3`, and v3 also a half-size `kitchen_lightmap_v3_2k.jpg`. [build_kitchen_scene_v2.py:LIGHTMAP_OUT] [build_kitchen_scene_v3.py:LIGHTMAP_PHONE]
- Each scene script has the same four steps: `build()`, `lightmap_uvs(scene)`, `export(scene)`, `bake_lightmap(scene)`. The class `Part` collects the shapes of one exported object. [build_kitchen_scene_v3.py:build] [build_kitchen_scene_v3.py:Part]
- The three versions import nothing from each other. [build_kitchen_scene_v3.py:SHIFT]

## Invariants
- Geometry is written in app coordinates (metres, Y up, +Z to the open front); only `b3()` converts a point to Blender, as (x, -z, y). [build_kitchen_scene.py:b3] [build_kitchen_scene_v2.py:b3] [build_kitchen_scene_v3.py:b3]
- Keep the step order build, UVs, export, bake: the GLB and the light map must share one unwrap, and the bake's temporary nodes must not reach the GLB. [build_kitchen_scene_v3.py:bake_lightmap]
- The light maps store light divided by 3.0, so a scene that shows them must multiply by the same value. [build_kitchen_scene.py:LIGHTMAP_RANGE] [build_kitchen_scene_v2.py:LIGHTMAP_RANGE] [build_kitchen_scene_v3.py:LIGHTMAP_RANGE]
- `Window_Glass` (and, in v2 and v3, `Pantry_Door_L` and `Pantry_Door_R`) must keep their names: the bake looks them up to switch off their shadows. [build_kitchen_scene_v3.py:visible_shadow]
- Shader nodes are found by type, not by name, because Blender translates node names. [build_kitchen_scene_v3.py:material]
- Icon shapes are fixed: the maskable icon is full bleed with the leaf inside the 80 % safe zone, the badge is white on transparent, and the Apple icon is a square RGB file because iOS rounds it. [make_icons.py:main]

## Side Effects
- `make_icons.py` overwrites the four icon files and `src/app/apple-icon.png`. [make_icons.py:main]
- Loading a scene script runs it at once (there is no main guard). [build_kitchen_scene.py:kitchen] [build_kitchen_scene_v2.py:kitchen] [build_kitchen_scene_v3.py:kitchen]
- It deletes every object in the scene `SFG_Kitchen`, hand-made ones included, and every mesh, material, image, light and world in the whole .blend whose name starts with `SFG_`. [build_kitchen_scene_v3.py:build] [build_kitchen_scene_v3.py:PREFIX]
- It overwrites its GLB and light maps without a backup. [build_kitchen_scene_v3.py:export] [build_kitchen_scene_v3.py:bake_lightmap]
- The bake switches the Cycles compute device to CUDA for its run and restores it, but leaves the scene's Cycles samples, bounces and device changed. [build_kitchen_scene_v3.py:compute_device_type]
- No network and no external asset files: textures and icons are drawn in code. [build_kitchen_scene_v3.py:texture] [make_icons.py:leaf]

## Verification
- There is no automated test for these scripts. Check an icon run by looking at the files in `public/icons`.
- For the frontend as a whole: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
