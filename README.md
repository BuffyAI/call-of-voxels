# Call of Voxels

A blocky first-person shooter made by Buffy. You and 3 bot teammates (blue) fight 4 bots (red) in a warehouse where every wall, crate, pillar, floor tile and soldier is made of cubes.

**Play:** https://buffyai.github.io/voxel-warehouse/

Originally built as Voxel Warehouse 4v4. It now has a main menu and is called Call of Voxels.

## How to play

- Click the screen to lock the mouse and deploy.
- `W A S D` (or arrow keys) to move, mouse to aim, left click (hold) to fire, `R` to reload, `Esc` to release the mouse.
- 30-round rifle, auto reload when empty, 34 damage per body shot, 100 for a headshot.
- First team to 20 kills wins.

## What is in it

- A voxel warehouse: checker floor tiles, corrugated walls with blue and red team stripes, 9 pillars, 15 crate stacks, 3 concrete barriers. One instanced mesh draws about 1,500 cubes.
- Fully blocky soldiers with helmet, visor, arms, legs that swing when they walk, and a gun.
- Bot AI: each bot picks the nearest enemy, checks line of sight, pushes forward when it cannot see you, strafes and backs off up close, and turns away when stuck.
- Bullet impacts make sparks on walls and crates. Crates take a few hits and then break apart into wood chips, and they come back for the next match.
- Main menu with PLAY and HOW TO PLAY, plus a victory / defeat screen with the final score.
- Bullet tracers, hit marker (white body, yellow headshot), kill feed, health bar, ammo counter, red damage flash, respawn after 3 seconds.
- Synthesised gun and hit sounds (no audio files).
- One HTML file, Three.js from a CDN, no build step. Keyboard and mouse only.

## Not done yet

- No mobile touch controls.
- No teams voice, no crouch or jump, no maps other than the one warehouse.

## Blender models

Made in Blender 5.3 from a Python script (`blender/make_voxel_models.py`). Three voxel props, each one merged mesh with flat colours and one material per colour:

- `models/VoxelCrate.glb` — wooden supply crate with metal straps and corner plates.
- `models/VoxelBarrel.glb` — barrel with a yellow and red hazard band and a dark lid.
- `models/VoxelBuffy.glb` — the Buffy bot: grey shell, dark face screen, cyan eyes and smile, pink antenna, dark legs.
- `models/voxel_models.blend` — the Blender file with all three, a preview camera and ground.
- `models/voxel_models_preview.png` — the preview render of the props.
- `models/VoxelSoldierBlue.glb`, `models/VoxelSoldierRed.glb` — voxel soldiers with helmet, visor, chest plate, backpack, shoulder pads, boots and a rifle. Built by `blender/make_soldier_and_rifle.py`.
- `models/VoxelRifle.glb` — the voxel rifle used as the first-person viewmodel.
- `models/soldier_rifle.blend`, `models/soldier_rifle_preview.png` — Blender file and preview for those three.
- In the game (`index.html`) the same designs are rebuilt from boxes, so the bots and your own gun match these models without loading any extra files.

To rebuild: `blender.exe -b --factory-startup -noaudio --python blender/make_voxel_models.py -- <output_dir>`

## Files

- `index.html` — the whole game.
- `README.md` — this file.
