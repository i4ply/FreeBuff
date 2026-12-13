# Tilted bowl — editable model

The shape from the photo: a round bowl cut off near its widest point, with a
rim lip and a small foot, tipped over 42 degrees.

Units are millimetres.

## Files

| File | What it is |
| --- | --- |
| `bowl_tilted.step` | The model. Open this in Fusion 360 to edit it. |
| `bowl_tilted.stl` | Mesh copy, for a 3D printer or a quick look. |
| `build_bowl.py` | Builds the STEP and the STL from the numbers at the top. |
| `fusion360/TiltedBowl/TiltedBowl.py` | Optional: rebuilds the bowl inside Fusion 360 with a feature tree. |
| `preview.py` | Draws `preview_*.png` from the STL. Needs matplotlib. |
| `preview_0.png` | Picture of the model (the other two are other angles). |

## Open it in Fusion 360

1. Fusion 360 → **File → Open** → pick `bowl_tilted.step` from your computer.
   (Or upload it in the Data Panel, then open it.)
2. It arrives as one body in a new design.
3. Edit it with the normal tools: **Modify → Move/Copy**, **Scale**, **Shell**,
   **Thicken**, **Combine**, or draw on a face and cut. Use the model as a
   starting point and cut away what you do not want.

A STEP file is one solid body. It has no history tree, so you change its shape
by modelling on it. If you want a tree of features with sizes you can type in,
use the script below.

## Use the Fusion 360 script (feature tree)

1. Fusion 360 → **Utilities → Scripts and Add-Ins** (or press Shift+S).
2. On the **Scripts** tab press **Create** and pick
   `models/fusion360/TiltedBowl/TiltedBowl.py`.
3. Select `TiltedBowl` in the list and press **Run**.
4. Change the numbers at the top of the file and run it again for a new size, or
   edit the sketch and the features in the timeline.

This script was written but I could not run it here, because Fusion 360 is not
available in this machine. Use `bowl_tilted.step` if it gives you trouble.

## Change the size with the Python script

```bash
python -m venv .venv
.venv/bin/pip install build123d
.venv/bin/python models/build_bowl.py
```

The numbers at the top of `build_bowl.py`:

| Name | Value | Meaning |
| --- | --- | --- |
| `R_MAX` | 72 | widest outer radius |
| `H_BODY` | 78 | height from the bottom of the body to its widest point |
| `WALL` | 2.5 | wall thickness |
| `LIP_OUT` | 1.6 | how far the rim lip sticks out |
| `LIP_TOP` | 3.6 | height of the rim lip |
| `FOOT_D` | 34 | foot diameter |
| `FOOT_H` | 5 | foot height |
| `TILT` | 42 | tip over from upright, degrees |

## Size of the model as it stands

- Body: 144 mm across at its widest, 81.6 mm deep from the bottom to the rim
- Rim: 147 mm outside diameter, 2.5 mm wall
- Foot: 34 mm diameter, 5 mm high
- Tipped over 42 degrees it measures about 131 × 146 × 127 mm and sits on Z = 0
- Volume: 94 cm³, one solid body
