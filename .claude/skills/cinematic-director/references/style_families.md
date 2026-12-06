# Style families (shorts/cinematic3d/styles.py)

| Family | Look | Typical camera | Lighting | Transitions |
|---|---|---|---|---|
| space | volumetric-feeling space: star layers with parallax, glowing planets, orbit rings, cinematic travel | orbit_dolly, crane_down | sun key + coloured rim | fadeblack, circleopen, zoomin |
| science | animated 3D models (atoms, cells, demonstrations) on a dark studio set | push_in_rack, orbit_dolly | studio three point | dissolve, wipeleft, slideup |
| history | atmospheric ruins, columns, golden light, drifting dust and embers | crane_down, parallax_slide | golden hour | fadeblack, dissolve |
| technology | neon grid floor, metallic cubes, edge light | push_in_rack, parallax_slide | neon edge | wipeleft, pixelize |
| myth | two pedestals: the myth transforms into the truth, split stage lights | push_in_rack, orbit_dolly | split stage | wipe, slide |
| nature | landscape, trees, soft daylight | crane_down, orbit_dolly | soft daylight | dissolve, fadewhite |

The family comes from the niche first, then keywords. Add a family by adding an entry in `styles.FAMILIES` and a set builder in `blender/scenes.py`.
