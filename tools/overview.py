#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import importlib.util, os
spec=importlib.util.spec_from_file_location("pieces", os.path.join(os.path.dirname(__file__),"pieces.py"))
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
g=p.g

W,H=1700,1000
s=g.SVG()
# reuse frame but custom size
s.add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{g.BG}"/>')
for gx in range(0,W+1,40): s.line(gx,0,gx,H,stroke=g.GRID,w=0.6,opacity=0.5)
for gy in range(0,H+1,40): s.line(0,gy,W,gy,stroke=g.GRID,w=0.6,opacity=0.5)
s.add(f'<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="{g.LINE}" stroke-width="3"/>')
s.add(f'<rect x="34" y="34" width="{W-68}" height="{H-68}" fill="none" stroke="{g.FAINT}" stroke-width="1"/>')
g.hatch_defs(s)
s.text(60,74,"CONCRETE CHESS — FULL SET / COMPARATIVE ELEVATION",size=28,weight="700")
s.text(60,102,"Все фигуры в едином масштабе 1:1  •  gothic / brutalist concrete series (COMCON)",size=15,fill=g.FAINT)

# common scale so tallest (king 120) fits
maxH=max(x.H for x in p.PIECES)
sc=560/maxH
baseY=820
xs=[230,470,720,970,1240,1520]
for P,cx in zip(p.PIECES, xs):
    X,Y=p.mapper(cx,baseY,sc)
    p.FRONT[P.key](s,X,Y,P)
    # ground line + label
    s.line(cx-P.bw*sc-14,baseY,cx+P.bw*sc+14,baseY,stroke=g.FAINT,w=1,opacity=0.6)
    name=P.name.split("/")[1].strip()
    s.text(cx,baseY+40,name,size=20,fill=g.ACCENT,anchor="middle",weight="700")
    s.text(cx,baseY+64,P.name.split("/")[0].strip().upper(),size=13,fill=g.FAINT,anchor="middle")
    s.text(cx,baseY+86,f"{P.H} mm",size=13,fill=g.FAINT,anchor="middle")

# height reference dim on left
s.line(120,baseY,120,baseY-maxH*sc,stroke=g.FAINT,w=1)
for yy,lab in [(0,"0"),(maxH,f"{maxH}")]:
    s.line(115,baseY-yy*sc,125,baseY-yy*sc,stroke=g.FAINT,w=1)
open(os.path.join(g.OUT,"00_overview.svg"),"w").write(
  f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n{s.out()}\n</svg>')
print("wrote 00_overview.svg")
