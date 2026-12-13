# FreeBuff

Things that are not the band song list. The band site stays in
[i4ply/Rowdy-Roadie-Band](https://github.com/i4ply/Rowdy-Roadie-Band).

## models/ — tilted bowl

A bowl that tips over 42 degrees, made for Fusion 360: round body (half an
ellipse), rim lip, hollow inside, small foot. Sizes are in millimetres.

- `models/build_bowl.py` builds the model from the sizes at the top of the file.
  It writes `models/bowl_tilted.step` (open it in Fusion 360) and
  `models/bowl_tilted.stl`.
- `models/preview.py` draws `models/preview_*.png` from the STL. It needs
  matplotlib.
- `models/fusion360/TiltedBowl/TiltedBowl.py` builds the same bowl inside
  Fusion 360 as a feature tree. Untested: Fusion 360 is not on my machine.
- `models/README.md` has the size table and the steps for Fusion 360.

To make the STEP and the STL:

```bash
python -m venv .venv
.venv/bin/pip install build123d
.venv/bin/python models/build_bowl.py
```
