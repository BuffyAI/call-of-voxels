# Call of Voxels

A blocky third-person shooter made by Buffy. You and 3 bot teammates (blue) fight 4 bots (red) in a warehouse where every wall, crate, pillar, floor tile and soldier is made of cubes.

**Play:** https://buffyai.github.io/voxel-warehouse/

Originally built as Voxel Warehouse 4v4. It now has a main menu and is called Call of Voxels.

## How to play

- Click the screen to lock the mouse and deploy. You see your own soldier from behind the right shoulder.
- `W A S D` (or arrow keys) to move, mouse to aim, left click (hold) to fire, `R` to reload, `1 2 3 4` or `Q` to switch weapon, `Esc` to release the mouse.
- 4 weapons:
  - VX-4 Rifle: 30 rounds, 34 body / 100 head, fast auto fire.
  - VX-9 SMG: 36 rounds, 20 body / 55 head, very fast fire, wide spread.
  - Breacher Shotgun: 7 shells, 8 pellets per shot, 14 per pellet, heavy recoil.
  - Longshot DMR: 10 rounds, 62 body / 180 head, slow but accurate and hard hitting.
- Each weapon keeps its own ammo. The HUD shows the weapon name and a weapon bar at the bottom.
- First team to 20 kills wins.

## What is in it

- Three maps, chosen in the main menu:
  - **Warehouse**: checker floor tiles, corrugated walls with blue and red team stripes, 9 pillars, 15 crate stacks, 3 concrete barriers, roof beams.
  - **Rooftop**: low parapet walls, a dusk skyline of 26 towers with lit windows, 10 pillars, 12 crate stacks, 4 barriers, no roof.
  - **Foundry**: dark steel floor with a glowing slag channel, 9 pillars with orange bands, 15 rust crate stacks, 3 barriers.
  One instanced mesh draws the map cubes.
- Fully blocky soldiers with helmet, visor, helmet lamp, headset, breathing mask, chest pouches, ammo belt, radio antenna, knee pads, boot soles, arms, legs that swing when they walk, and a gun.
- The first-person viewmodel was the high-detail Blender model `models/VoxelRifleHD.glb` (2837 faces). It is now hidden because the game is third person; the rifle on screen is the one in the soldier's hands.
- More high-detail models made in Blender with `blender/make_hd_models.py`: `VoxelSoldierHDBlue.glb`, `VoxelSoldierHDRed.glb` (4343 faces each), `VoxelCrateHD.glb` (3556 faces), `VoxelBarrierHD.glb` (2842 faces).
- Soldiers use a Roblox R15-style rig: 15 body parts in one joint chain (HumanoidRoot, LowerTorso, UpperTorso, Head, and UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot on both sides).
- Soldier animation: walk cycle with hip swing, knee fold on the forward step and level feet; hip bob and twist; forward torso lean; idle breathing sway; two-hand rifle carry with elbow bend; flinch when hit; recoil kick when firing. The motion follows the R15 walk keys (contact, low, passing, high) and a field-training rifle carry.
- Bot AI: each bot picks the nearest enemy, checks line of sight, pushes forward when it cannot see you, strafes and backs off up close, and turns away when stuck.
- Bullet impacts make sparks on walls and crates. Crates take a few hits and then break apart into wood chips, and they come back for the next match.
- Main menu with feature pills, PLAY, HOW TO PLAY and a map picker (Warehouse / Rooftop / Foundry), plus a victory / defeat screen with the final score.
- Third-person camera: behind the right shoulder, shoulder offset, wall clip guard, and it rises or drops with your aim. The player body is a blue R15 rig that walks, aims, fires and hides when down.
- Link to a map directly: `?map=rooftop` or `?map=foundry`.
- Bullet tracers, hit marker (white body, yellow headshot), kill feed, health bar, ammo counter, red damage flash, respawn after 3 seconds.
- Synthesised gun and hit sounds (no audio files).
- Graphics: ACES tone mapping, soft shadows refreshed every few frames, sky gradient and fog per map, four coloured lamps, a cool rim light, 180 drifting dust motes, a muzzle flash light when you fire, and a soft vignette. Pixel ratio up to 2 for sharp edges.
- One HTML file, Three.js from a CDN, no build step. Keyboard and mouse only.

## Not done yet

- No mobile touch controls.
- No teams voice, no crouch or jump.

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
