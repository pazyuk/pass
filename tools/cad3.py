#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""COMCON concrete chess — v3, frame-accurate rebuild. Bishop first.

Measured from video stills (b_alt / b_shaft / b_spire):
  proportions base:shaft:spire ≈ 0.19 : 0.50 : 0.31 of H
  section = chamfered square, broad flat front
  spire   = ogive (gothic) dome with nested archivolt portal on the front
  shaft   = pair of edge grooves flanking a wide raised centre panel
  plinth  = vertical slab -> steep frustum -> thin ledge
"""
import cadquery as cq
from functools import reduce
import math, os
OUT="/home/user/pass/cad"; os.makedirs(OUT, exist_ok=True)

CF=0.28   # corner chamfer fraction of half-width

def cham(a,cf=CF):
    c=a*cf
    return [(a-c,a),(-(a-c),a),(-a,a-c),(-a,-(a-c)),
            (-(a-c),-a),(a-c,-a),(a,-(a-c)),(a,a-c)]

def seg(z0,a0,z1,a1,cf=CF):
    return (cq.Workplane("XY").workplane(offset=z0).polyline(cham(a0,cf)).close()
            .workplane(offset=z1-z0).polyline(cham(a1,cf)).close().loft(ruled=True))

def stack(pairs,cf=CF):
    """pairs: [(z,a),...] consecutive sections lofted pairwise."""
    solids=[seg(pairs[i][0],pairs[i][1],pairs[i+1][0],pairs[i+1][1],cf)
            for i in range(len(pairs)-1)]
    return reduce(lambda x,y:x.union(y), solids)

# ---- pointed-arch (lancet) prism tool, tilted to lie parallel to a sloping face ----
def arch_tool(halfw, z_bot, z_spring, z_apex, y_face_mid, depth,
              tilt_deg, z_pivot, slab=4.0):
    """Lancet silhouette in XZ: jambs z_bot..z_spring at +-halfw, two arcs to apex.
    Extruded +-slab in Y, tilted about the X axis at z_pivot so its back plane
    parallels the piece's sloping front face, then pushed to cut `depth` in."""
    zm=(z_spring+z_apex)/2
    t=(cq.Workplane("XZ")
       .moveTo(-halfw,z_bot).lineTo(-halfw,z_spring)
       .threePointArc((-halfw*0.55, zm+ (z_apex-z_spring)*0.18),(0,z_apex))
       .threePointArc(( halfw*0.55, zm+ (z_apex-z_spring)*0.18),( halfw,z_spring))
       .lineTo(halfw,z_bot).close()
       .extrude(slab, both=True))
    t=t.rotate((0,0,z_pivot),(1,0,z_pivot), -tilt_deg)
    return t.translate((0, y_face_mid - depth + slab, 0))

# ---- plain rectangular groove on the front face (square ends) ----
def groove(xc, z0, z1, w, y_out, y_floor):
    return (cq.Workplane("XY")
            .box(w, y_out-y_floor, z1-z0)
            .translate((xc, (y_out+y_floor)/2, (z0+z1)/2)))

# ================================ BISHOP ================================
def bishop():
    H=98.0
    # ---- plinth ----
    body=stack([(0,17.0),(4,17.0),(6,16.0),(16,10.8),(17.2,10.8)])
    # ---- shaft ----
    body=body.union(stack([(17.2,10.2),(68,8.6)]))
    # ---- spire: ogive dome (slight inset shoulder at 68) ----
    # densify the profile with a smooth monotone interpolation so the printed
    # silhouette curves cleanly instead of showing loft facet steps
    knots=[(68,8.1),(74,7.85),(80,7.1),(85,6.0),(89,4.7),(92.5,3.3),
           (95.5,2.0),(98,0.75)]
    import numpy as _np
    zs=_np.array([k[0] for k in knots]); rs=_np.array([k[1] for k in knots])
    zf=_np.linspace(68,98,21)
    # piecewise cubic hermite (monotone) via numpy interp on a refined grid
    try:
        from scipy.interpolate import PchipInterpolator
        rf=PchipInterpolator(zs,rs)(zf)
    except Exception:
        rf=_np.interp(zf,zs,rs)
    ogive=list(zip(zf.tolist(), rf.tolist()))
    body=body.union(stack(ogive))

    # ---- shaft edge grooves: pair flanking a wide centre panel ----
    for xc in (-4.45, 4.45):
        body=body.cut(groove(xc, 28, 65, 1.9, y_out=12.0, y_floor=6.6))

    # ---- archivolt portal on the spire front ----
    tilt=11.0; zp=79.0; ym=7.05        # face slope & mid-height face offset
    body=body.cut(arch_tool(5.4, 68.0, 76, 90.0, ym, 1.2, tilt, zp))
    body=body.cut(arch_tool(3.7, 68.0, 76, 86.5, ym, 2.4, tilt, zp))
    body=body.cut(arch_tool(1.9, 68.0, 78, 82.5, ym, 3.8, tilt, zp))
    return body

def export(obj, idx, key):
    stp=f"{OUT}/{idx:02d}_{key}.step"; stl=f"{OUT}/{idx:02d}_{key}.stl"
    cq.exporters.export(obj, stp)
    cq.exporters.export(obj, stl, tolerance=0.02, angularTolerance=0.1)
    v=obj.val(); bb=v.BoundingBox()
    print(f"{key}: vol={v.Volume()/1000:.1f}cm3 "
          f"bbox=({bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}) valid={v.isValid()}")

if __name__=="__main__":
    export(bishop(), 4, "bishop")
