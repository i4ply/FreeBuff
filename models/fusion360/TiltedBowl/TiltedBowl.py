"""Tilted bowl for Fusion 360 - draws the model as a normal feature tree.

This is an optional extra. The file models/bowl_tilted.step is the easy way in:
insert it into Fusion and edit it there. Use this script when you want to build
the shape again from numbers.

How to run:
  1. Fusion 360 -> Utilities tab -> Scripts and Add-Ins (or press Shift+S).
  2. On the Scripts tab press "Create" (or the "+" button) and pick this .py file.
  3. Select "TiltedBowl" in the list and press Run.
  4. To change the shape: edit the numbers under PARAMETERS and run again, or
     edit the sketch and the features that the script leaves in the timeline.
"""

import math
import traceback

import adsk.core
import adsk.fusion

# --------------------------------------------------------------- parameters
R_MAX = 72.0        # widest outer radius of the body
H_BODY = 78.0       # height from the bottom of the body to its widest point
WALL = 2.5          # wall thickness
LIP_OUT = 1.6       # how far the rim lip sticks out past the widest point
LIP_TOP = 3.6       # height of the rim lip above the widest point
FOOT_D = 34.0       # diameter of the little foot at the bottom
FOOT_H = 5.0        # how far the foot stands out below the body
TILT = 42.0         # how far the bowl is tipped over from upright, degrees
RIM_FILLET = 0.7    # rounded edge size on the rim
SPLINE_STEPS = 12   # points used to draw each curved segment


def ellipse_points(x_radius, y_radius, start_deg, end_deg, z_center_y=0.0):
    """Points of an ellipse between two angles, in sketch coordinates."""
    pts = []
    for i in range(SPLINE_STEPS + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / SPLINE_STEPS)
        pts.append(
            adsk.core.Point3D.create(x_radius * math.cos(a), z_center_y + y_radius * math.sin(a), 0)
        )
    return pts


def run(context=None):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            raise RuntimeError("Open a Fusion design first.")
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        # --- profile in the XY plane: x = radius from the bowl axis, y = height
        # (the bowl axis is the sketch y axis, so the part spins round that axis)
        sk = root.sketches.add(root.xYConstructionPlane)
        sk.name = "Bowl profile"
        lines = sk.sketchCurves.sketchLines
        splines = sk.sketchCurves.sketchFittedSplines
        rim_z = H_BODY + LIP_TOP
        inner_r = R_MAX - WALL

        splines.add(ellipse_points(R_MAX, H_BODY, 270, 360, H_BODY))              # outside
        lines.addByTwoPoints(
            adsk.core.Point3D.create(R_MAX, H_BODY, 0),
            adsk.core.Point3D.create(R_MAX + LIP_OUT, rim_z, 0),
        )                                                                        # lip outside
        lines.addByTwoPoints(
            adsk.core.Point3D.create(R_MAX + LIP_OUT, rim_z, 0),
            adsk.core.Point3D.create(inner_r, rim_z, 0),
        )                                                                        # rim top
        lines.addByTwoPoints(
            adsk.core.Point3D.create(inner_r, rim_z, 0),
            adsk.core.Point3D.create(inner_r, H_BODY, 0),
        )                                                                        # lip inside
        splines.add(ellipse_points(inner_r, H_BODY - WALL, 360, 270, H_BODY))      # inside
        lines.addByTwoPoints(
            adsk.core.Point3D.create(0, WALL, 0), adsk.core.Point3D.create(0, 0, 0)
        )                                                                        # close on axis

        if sk.profiles.count < 1:
            raise RuntimeError("The profile did not close. Check the values at the top.")
        profile = sk.profiles.item(0)

        # --- spin it into a bowl (axis = sketch y axis)
        revolve_input = root.features.revolveFeatures.createInput(
            profile, sk.yAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        revolve_input.setAngleExtent(False, adsk.core.ValueInput.createByString("360 deg"))
        body = root.features.revolveFeatures.add(revolve_input).bodies.item(0)
        body.name = "Bowl body"

        # --- foot pad on the bottom of the body
        foot_sketch = root.sketches.add(root.xYConstructionPlane)
        foot_sketch.name = "Foot"
        foot_sketch.sketchCurves.sketchCircles.addByCenterRadius(
            adsk.core.Point3D.create(0, 0, 0), FOOT_D / 2
        )
        extrudes = root.features.extrudeFeatures
        ext_input = extrudes.createInput(
            foot_sketch.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation
        )
        ext_input.setTwoSidesExtent(
            adsk.fusion.DistanceExtentDefinition.create(
                adsk.core.ValueInput.createByReal(2.0)
            ),
            adsk.fusion.DistanceExtentDefinition.create(
                adsk.core.ValueInput.createByReal(FOOT_H)
            ),
        )
        extrudes.add(ext_input)

        # --- soften the rim edge
        try:
            rim_edges = [
                e for e in body.edges
                if e.geometryType == adsk.core.Curve3DTypes.Circle3DCurveType
                and abs(e.boundingBox.minPoint.y - rim_z) < 0.01
            ]
            if rim_edges:
                coll = adsk.core.ObjectCollection.create()
                for e in rim_edges:
                    coll.add(e)
                fillet_input = root.features.filletFeatures.createInput()
                fillet_input.addConstantRadiusEdgeSet(
                    coll, adsk.core.ValueInput.createByReal(RIM_FILLET), True
                )
                root.features.filletFeatures.add(fillet_input)
        except Exception:
            pass  # a sharp rim still works

        # --- tip the bowl over: the axis starts along +Y, lift it to TILT
        moves = root.features.moveFeatures
        rotate = adsk.core.Matrix3D.create()
        rotate.setToRotation(
            math.radians(90.0 - TILT),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Point3D.create(0, 0, 0),
        )
        coll = adsk.core.ObjectCollection.create()
        coll.add(body)
        moves.add(moves.createInput(coll, rotate))

        # --- set it down on the ground plane
        box = body.boundingBox
        if box.minPoint.z < -0.001:
            lower = adsk.core.Matrix3D.create()
            lower.translation = adsk.core.Vector3D.create(0, 0, -box.minPoint.z)
            coll = adsk.core.ObjectCollection.create()
            coll.add(body)
            moves.add(moves.createInput(coll, lower))

        app.activeViewport.refresh()
        app.activeViewport.fit()
        if ui:
            ui.messageBox(
                "Tilted bowl built.\n\n"
                "Change the size by editing the values at the top of the script and "
                "running it again, or edit the sketch and features in the timeline."
            )
    except Exception:
        if ui:
            ui.messageBox("Tilted bowl failed:\n" + traceback.format_exc())
