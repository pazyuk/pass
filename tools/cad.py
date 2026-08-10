#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parametric CAD (BREP) models of the COMCON concrete chess set.
Exports STEP (editable CAD) + STL (print) per piece."""
import cadquery as cq
from functools import reduce
import math, os

OUT="/home/user/pass/cad"
os.makedirs(OUT, exist_ok=True)
APO=math.cos(math.pi/6)

# ---- hexagonal frustum/prism between two coaxial hex sections (circumradius) ----
def hexseg(z0,r0,z1,r1):
    return (cq.Workplane("XY")
            .transformed(offset=cq.Vector(0,0,z0)).polygon(6,2*r0)
            .transformed(offset=cq.Vector(0,0,z1-z0)).polygon(6,2*r1)
            .loft(ruled=True))

def stack(segs):
    solids=[hexseg(*s) for s in segs]
    return reduce(lambda a,b:a.union(b), solids)

# clean, strictly-inward 2-step plinth + tapered body
def base_segs(bw,bb,tw,bt):
    return [(0,bw,6,bw),
            (6,bw-3,12,bw-3),
            (12,bb,bt,tw)]

# recessed vertical slot on the +Y (front) flat face: a rounded slit cut a few mm deep
def cut_front_slot(part, z0,z1, halfw, r_face, depth=3.0):
    yface=r_face*APO
    slot=(cq.Workplane("XZ", origin=(0, yface+depth/2, (z0+z1)/2))
          .slot2D((z1-z0), 2*halfw, 90)   # length along local X-> we rotate; angle 90 makes it vertical
          .extrude(-(depth*2), both=False))
    # slot2D orientation: build directly as a box+cyl for reliability instead
    return part

# --- reliable rounded slot via box + two cylinders on the front face ---
def front_slot(part, z0,z1, halfw, r_face, depth=3.0):
    yc=r_face*APO
    body=(cq.Workplane("XY").box(2*halfw, depth*2, (z1-z0))
          .translate((0, yc, (z0+z1)/2)))
    capT=(cq.Workplane("XY").cylinder(depth*2, halfw)
          .rotate((0,0,0),(1,0,0),90).translate((0,yc,z1)))
    capB=(cq.Workplane("XY").cylinder(depth*2, halfw)
          .rotate((0,0,0),(1,0,0),90).translate((0,yc,z0)))
    tool=body.union(capT).union(capB)
    return part.cut(tool)

# ================================ PAWN ================================
def pawn():
    H,bw,bb,tw=58,17,11.5,8.5
    bt=H-14
    segs=base_segs(bw,bb,tw,bt)
    segs+=[(bt, tw*1.12, H-2, tw*1.12)]      # mini watch-tower cap
    p=stack(segs)
    # top central notch (crenel)
    notch=cq.Workplane("XY").box(tw*0.55, tw*4, 8).translate((0,0,H-2))
    p=p.cut(notch)
    p=front_slot(p, 24, bt-2, tw*0.16, tw, depth=2.4)
    p=p.edges("|Z").fillet(0.6)               # soften vertical arrises
    return p

# =============================== BISHOP ==============================
def bishop():
    H,bw,bb,tw=98,19,13.0,10.5
    bt=H-24                                    # keep body full up to the shoulder
    segs=base_segs(bw,bb,tw,bt)
    segs+=[(bt, tw, H-9, tw*0.62),             # lancet spire (blunter, distinct cap)
           (H-9, tw*0.62, H, 1.4)]
    p=stack(segs)
    p=front_slot(p, 26, bt-8, tw*0.16, tw, depth=2.6)
    # gothic pointed-arch (ogive) window recessed on the front, just below the shoulder
    yc=tw*APO
    aw=tw*0.42                                  # arch half-width
    ah=16                                       # arch height
    az=bt-4
    # pointed arch profile in the X-Z plane: two straight jambs + two arcs meeting at an apex
    win=(cq.Workplane("XZ", origin=(0, yc+1.5, 0))
         .moveTo(-aw, az-ah).lineTo(-aw, az-4)
         .threePointArc((-aw*0.35, az+3),(0, az+ah*0.5))
         .threePointArc((aw*0.35, az+3),(aw, az-4))
         .lineTo(aw, az-ah).close()
         .extrude(-4.0))
    p=p.cut(win)
    p=p.edges("|Z").fillet(0.5)
    return p

BUILD={"pawn":(1,pawn),"bishop":(4,bishop)}

if __name__=="__main__":
    import sys
    keys=sys.argv[1:] or ["pawn","bishop"]
    for k in keys:
        idx,fn=BUILD[k]
        obj=fn()
        solid=obj.val()
        vol=solid.Volume()
        stp=os.path.join(OUT,f"{idx:02d}_{k}.step")
        stl=os.path.join(OUT,f"{idx:02d}_{k}.stl")
        cq.exporters.export(obj, stp)
        cq.exporters.export(obj, stl, tolerance=0.02, angularTolerance=0.1)
        bb=solid.BoundingBox()
        print(f"{k:7s} vol={vol/1000:6.1f}cm3  bbox=({bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}) mm "
              f"-> {os.path.basename(stp)}, {os.path.basename(stl)}")
    print("done")
