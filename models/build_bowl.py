"""Tilted bowl (the shape in your photo), built from parameters.

Run:  .venv/bin/python models/build_bowl.py
Out:  models/bowl_tilted.step  (open and edit in Fusion 360)
      models/bowl_tilted.stl   (3D print / preview)

All sizes are millimetres. Change a number below, run again, get a new shape.
"""

import math

from build123d import (
    Align, Axis, BuildLine, BuildPart, BuildSketch, Cylinder, EllipticalCenterArc,
    GeomType, Line, Locations, Plane, export_step, export_stl, fillet, make_face, revolve,
)

# ---------------------------------------------------------------- parameters
R_MAX = 72.0      # widest outer radius of the body
H_BODY = 78.0     # height from the bottom of the body to its widest point
WALL = 2.5        # wall thickness
LIP_OUT = 1.6     # how far the rim lip sticks out past the widest point
LIP_TOP = 3.6     # height of the rim lip above the widest point
FOOT_D = 34.0     # diameter of the little foot at the bottom
FOOT_H = 5.0      # how far the foot stands out below the body
TILT = 42.0       # how far the bowl is tipped over from upright (degrees)
RIM_FILLET = 0.7  # rounded edge size on the rim
FOOT_FILLET = 1.0 # blend where the foot meets the body

# ------------------------------------------------------------------- build
with BuildPart() as bowl:
    # Outer wall (half an ellipse), rim lip, inner wall (a smaller ellipse) and
    # the closed loop back along the axis.  Sketch x = radius, y = height, so the
    # part spins round the sketch's Z axis.
    with BuildSketch(Plane.XZ) as profile:
        with BuildLine():
            EllipticalCenterArc(
                (0, H_BODY), R_MAX, H_BODY, start_angle=270, arc_size=90
            )                                                                  # outside
            Line((R_MAX, H_BODY), (R_MAX + LIP_OUT, H_BODY + LIP_TOP))         # lip, outside
            Line((R_MAX + LIP_OUT, H_BODY + LIP_TOP),
                 (R_MAX - WALL, H_BODY + LIP_TOP))                             # rim, flat top
            Line((R_MAX - WALL, H_BODY + LIP_TOP), (R_MAX - WALL, H_BODY))     # lip, inside
            EllipticalCenterArc(
                (0, H_BODY), R_MAX - WALL, H_BODY - WALL, start_angle=360, arc_size=-90
            )                                                                  # inside
            Line((0, WALL), (0, 0))                                            # close on axis
        make_face()
    revolve(axis=Axis.Z)

    # Foot: a straight pad on the bottom of the body, on the same axis.
    with Locations((0, 0, -FOOT_H)):
        Cylinder(FOOT_D / 2, FOOT_H + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

    rim_edges = bowl.edges().filter_by(GeomType.CIRCLE).filter_by_position(
        Axis.Z, H_BODY + LIP_TOP - 0.01, H_BODY + LIP_TOP + 0.01
    )
    if rim_edges:
        fillet(rim_edges, RIM_FILLET)

    foot_edges = [
        e for e in bowl.edges().filter_by(GeomType.CIRCLE).filter_by_position(Axis.Z, 0.1, 4.0)
        if abs(e.radius - FOOT_D / 2) < 0.3 and e.length > math.pi * FOOT_D * 0.8
    ]
    for radius in (FOOT_FILLET, FOOT_FILLET * 0.7, FOOT_FILLET * 0.45, FOOT_FILLET * 0.25):
        try:
            if foot_edges:
                fillet(foot_edges, radius)
            break
        except Exception:                                     # a blend is nice, not vital
            continue

part = bowl.part

# ------------------------------------------------------------------ pose it
# Tip the bowl over and sit it on the ground plane (lowest point at Z = 0).
part = part.rotate(Axis.Y, TILT)
part = part.translate((0, 0, -part.bounding_box().min.Z))

bb = part.bounding_box()
print(f"size  X {bb.size.X:.1f}  Y {bb.size.Y:.1f}  Z {bb.size.Z:.1f} mm")
print(f"volume {part.volume / 1000:.1f} cm3   solids {len(part.solids())}   faces {len(part.faces())}")

export_step(part, "models/bowl_tilted.step")
export_stl(part, "models/bowl_tilted.stl", tolerance=0.15, angular_tolerance=0.2)
print("wrote models/bowl_tilted.step and models/bowl_tilted.stl")
