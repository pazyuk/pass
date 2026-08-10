#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""High-fidelity CAD of the COMCON concrete chess set — v2.
Cross-section = CHAMFERED SQUARE (flat front panel + cut corners), matching the
video. Deep central groove on the front; chunky stepped plinth; sculpted tops."""
import cadquery as cq
from functools import reduce
import math, os
OUT="/home/user/pass/cad"; os.makedirs(OUT, exist_ok=True)

# chamfered-square section: half-size a, corner chamfer c. Flat face centred on +Y.
def cham(a,c):
    return [(a-c,a),(-(a-c),a),(-a,a-c),(-a,-(a-c)),
            (-(a-c),-a),(a-c,-a),(a,-(a-c)),(a,a-c)]

def seg(z0,a0,z1,a1,cf=0.30):
    p0=cham(a0,a0*cf); p1=cham(a1,a1*cf)
    return (cq.Workplane("XY").workplane(offset=z0).polyline(p0).close()
            .workplane(offset=z1-z0).polyline(p1).close().loft(ruled=True))

def stack(segs): return reduce(lambda a,b:a.union(b),[seg(*s) for s in segs])

# The groove tools occupy world-Y exactly in [floor, yfront] via a symmetric
# extrude about the mid-plane, so the recess is cut into the front (+Y) face
# down to a flat floor at y=floor (sign-independent of the plane normal).
def _mid(yfront,floor): return (yfront+floor)/2, (yfront-floor)/2

# --- groove with a ROUNDED (keyhole) top ---
def slot_round(halfw, z0, z1, yfront, floor):
    cy,ext=_mid(yfront,floor)
    return (cq.Workplane("XZ", origin=(0,cy,0))
            .moveTo(-halfw,z0).lineTo(-halfw,z1)
            .threePointArc((0,z1+halfw),(halfw,z1)).lineTo(halfw,z0).close()
            .extrude(ext, both=True))

# --- groove with a POINTED-ARCH (ogive) top ---
def slot_ogive(halfw, z0, z_sh, z_apex, yfront, floor):
    cy,ext=_mid(yfront,floor)
    return (cq.Workplane("XZ", origin=(0,cy,0))
            .moveTo(-halfw,z0).lineTo(-halfw,z_sh)
            .threePointArc((-halfw*0.5, (z_sh+z_apex)/2+halfw),(0,z_apex))
            .threePointArc((halfw*0.5, (z_sh+z_apex)/2+halfw),(halfw,z_sh))
            .lineTo(halfw,z0).close()
            .extrude(ext, both=True))

def export(obj,idx,key):
    stp=f"{OUT}/{idx:02d}_{key}.step"; stl=f"{OUT}/{idx:02d}_{key}.stl"
    cq.exporters.export(obj,stp)
    cq.exporters.export(obj,stl,tolerance=0.02,angularTolerance=0.1)
    v=obj.val()
    bb=v.BoundingBox()
    print(f"{key:7s} vol={v.Volume()/1000:6.1f}cm3 bbox=({bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f}) valid={v.isValid()}")

# ================================ PAWN ================================
# chunky stepped base + steep truncated pyramid + notched finial nub
def pawn():
    # chunky stepped plinth | steep pyramid body | proud slit finial
    segs=[
      (0,19.5, 4,19.5),      # bottom slab
      (4,19.5, 7,17.0),      # slab bevel
      (7,16.5, 12,15.0),     # 2nd tier
      (12,15.0, 42,7.6),     # steep pyramid body (taller)
    ]
    p=stack(segs)
    # finial: a small proud tower on top
    p=p.union(seg(41,6.8, 54,6.0, cf=0.22))
    # deep keyhole slot up the body
    p=p.cut(slot_round(3.0, 15, 40, 16, 4.0))
    # slit dividing the finial into two prongs (continues the line)
    p=p.cut(slot_round(1.7, 42, 53, 7.5, 2.5))
    # notch across the very top -> two little peaks
    p=p.cut(cq.Workplane("XY").box(2.0, 20, 6).translate((0,0,54)))
    return p

# =============================== BISHOP ==============================
# tapered chamfered shaft + pyramidal pointed spire; ogive-topped groove on front
def bishop():
    # stepped plinth | tapered chamfered shaft | collar | faceted pointed spire
    segs=[
      (0,17, 4,17),
      (4,17, 7,15),
      (7,15, 12,13.5, 0.24),
      (12,13.5, 66,10.6, 0.24),   # tall tapered shaft (broad flat front)
      (66,10.6, 69,11.6, 0.24),   # collar overhang (shoulder)
    ]
    p=stack(segs)
    # faceted spire: small chamfer so it reads as a sharp gothic cap, not a bullet
    p=p.union(seg(69,11.0, 90,4.4, cf=0.13))
    p=p.union(seg(90,4.4, 98,1.0, cf=0.13))
    # bold vertical slot on the shaft
    p=p.cut(slot_round(2.7, 20, 62, 13.6, 5.5))
    # pointed-arch WINDOW on the lower spire, wedge-recessed where the face is full
    p=p.cut(slot_ogive(4.8, 69, 79, 83, 11.6, 6.2))   # window field
    p=p.cut(slot_round(1.6, 70, 79, 10.4, 6.6))       # central mullion light
    return p

if __name__=="__main__":
    import sys
    keys=sys.argv[1:] or ["pawn","bishop"]
    fns={"pawn":(1,pawn),"bishop":(4,bishop)}
    for k in keys:
        idx,fn=fns[k]; export(fn(),idx,k)
    print("done")
