#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np, trimesh, sys, os

def render(stl, out, elev=12, azim=-70, title=""):
    m=trimesh.load(stl)
    tris=m.triangles
    n=m.face_normals
    ea,aa=np.radians(elev),np.radians(azim)
    cam=np.array([np.cos(ea)*np.cos(aa),np.cos(ea)*np.sin(aa),np.sin(ea)])
    # raking key light: camera azimuth swung ~45deg + elevated, so recesses read
    ka=aa+np.radians(45); ke=np.radians(35)
    key=np.array([np.cos(ke)*np.cos(ka),np.cos(ke)*np.sin(ka),np.sin(ke)])
    kd=np.clip(n@key,0,1)
    fill=np.clip(n@cam,0,1)*0.25
    sh=kd*0.62+fill+0.18
    base=np.array([0.62,0.64,0.66])
    colors=np.clip(sh[:,None]*base,0,1)
    fig=plt.figure(figsize=(4,6.8),dpi=150)
    ax=fig.add_subplot(111,projection="3d")
    pc=Poly3DCollection(tris,facecolors=colors,edgecolors="none")
    ax.add_collection3d(pc)
    # overlay sharp feature edges so steps/reliefs read clearly
    try:
        import numpy as _np
        ang=m.face_adjacency_angles; edges=m.face_adjacency_edges[ang>_np.radians(28)]
        seg=m.vertices[edges]
        from mpl_toolkits.mplot3d.art3d import Line3DCollection
        ax.add_collection3d(Line3DCollection(seg,colors=(0.12,0.13,0.15,0.85),linewidths=0.9))
    except Exception: pass
    lo,hi=m.bounds; c=(lo+hi)/2; e=hi-lo
    rxy=max(e[0],e[1])/2*1.08
    ax.set_xlim(c[0]-rxy,c[0]+rxy); ax.set_ylim(c[1]-rxy,c[1]+rxy); ax.set_zlim(lo[2],hi[2])
    ax.set_box_aspect((2*rxy,2*rxy,e[2]))
    ax.view_init(elev=elev,azim=azim); ax.set_axis_off()
    if title: ax.set_title(title,fontsize=12,y=0.97)
    fig.subplots_adjust(-0.08,-0.06,1.08,0.99); fig.savefig(out,facecolor="white"); plt.close(fig)
    print("rendered",out)

if __name__=="__main__":
    for stl in sys.argv[1:]:
        base=os.path.basename(stl).replace(".stl","")
        render(stl, f"/tmp/claude-0/-home-user-pass/aec31700-d09e-5e59-94c6-ef9d0e1ea8c5/scratchpad/render/{base}_3d.png", title=base)
