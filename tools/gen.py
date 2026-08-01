#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blueprint generator for the concrete Gothic/Brutalist chess set seen in the video.
Produces classic "cyanotype" blueprint SVGs: 3 orthographic views + dimensions.
Units: millimetres (nominal 1:1 design intent, sheet scaled to fit).
"""
import os, math

OUT = "/home/user/pass/blueprints"
os.makedirs(OUT, exist_ok=True)

# ---------- Blueprint palette ----------
BG      = "#0e3a5f"   # blueprint blue
GRID    = "#1b5488"
LINE    = "#eaf3fb"   # main white line
FAINT   = "#9fc4e0"   # dimension / secondary
HATCH   = "#5f9dc9"   # concrete hatch
ACCENT  = "#ffd166"   # highlight (slots / key features)

SHEET_W, SHEET_H = 1600, 1120

# ============================================================= helpers
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

class SVG:
    def __init__(self): self.b=[]
    def add(self,s): self.b.append(s)
    def path(self,d,stroke=LINE,w=2.2,fill="none",dash=None,cap="round",opacity=1):
        da=f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" '
                 f'stroke-linejoin="round" stroke-linecap="{cap}"{da} opacity="{opacity}"/>')
    def line(self,x1,y1,x2,y2,stroke=LINE,w=2.2,dash=None,opacity=1):
        da=f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                 f'stroke="{stroke}" stroke-width="{w}"{da} stroke-linecap="round" opacity="{opacity}"/>')
    def poly(self,pts,stroke=LINE,w=2.2,fill="none",closed=True,opacity=1,dash=None):
        d="M "+" L ".join(f"{x:.2f},{y:.2f}" for x,y in pts)+(" Z" if closed else "")
        self.path(d,stroke=stroke,w=w,fill=fill,opacity=opacity,dash=dash)
    def circle(self,x,y,r,stroke=LINE,w=2,fill="none"):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
    def text(self,x,y,s,size=20,fill=LINE,anchor="start",weight="400",ff="'Courier New',monospace",ls="1"):
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{ff}" font-size="{size}" '
                 f'font-weight="{weight}" letter-spacing="{ls}" fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>')
    def out(self): return "\n".join(self.b)

def frame(s):
    # background + inner border + faint grid
    s.add(f'<rect x="0" y="0" width="{SHEET_W}" height="{SHEET_H}" fill="{BG}"/>')
    for gx in range(0, SHEET_W+1, 40):
        s.line(gx,0,gx,SHEET_H,stroke=GRID,w=0.6,opacity=0.5)
    for gy in range(0, SHEET_H+1, 40):
        s.line(0,gy,SHEET_W,gy,stroke=GRID,w=0.6,opacity=0.5)
    s.add(f'<rect x="24" y="24" width="{SHEET_W-48}" height="{SHEET_H-48}" fill="none" stroke="{LINE}" stroke-width="3"/>')
    s.add(f'<rect x="34" y="34" width="{SHEET_W-68}" height="{SHEET_H-68}" fill="none" stroke="{FAINT}" stroke-width="1"/>')

def titleblock(s, name, code, height_mm, base_mm, sheet_no):
    x,y,w,h = SHEET_W-560, SHEET_H-150, 526, 116
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0b2f4d" stroke="{LINE}" stroke-width="2"/>')
    s.line(x, y+40, x+w, y+40, stroke=LINE, w=1.4)
    s.line(x+300, y, x+300, y+40, stroke=FAINT, w=1)
    s.line(x+300, y+40, x+300, y+h, stroke=FAINT, w=1)
    s.line(x, y+78, x+300, y+78, stroke=FAINT, w=1)
    s.text(x+14, y+27, "COMCON  •  CONCRETE CHESS", size=19, weight="700")
    s.text(x+310, y+27, "GOTHIC / BRUTALIST", size=16, fill=FAINT)
    s.text(x+14, y+63, name.upper(), size=30, weight="700", fill=ACCENT)
    s.text(x+14, y+100, f"CODE {code}", size=15, fill=FAINT)
    s.text(x+310, y+63, f"H = {height_mm} mm", size=17)
    s.text(x+310, y+90, f"BASE ⌀ {base_mm} mm", size=17)
    s.text(x+310, y+112, f"MATL: CONCRETE   SCALE 1:1   SHEET {sheet_no}/6", size=13, fill=FAINT)

# ---- dimension line (vertical or horizontal) ----
def vdim(s, x, y1, y2, label, side=1, off=0):
    # y1 top, y2 bottom in screen coords; side>0 to right
    xx = x + off*side
    s.line(xx, y1, xx, y2, stroke=FAINT, w=1)
    for yy in (y1,y2):
        s.line(xx-5, yy, xx+5, yy, stroke=FAINT, w=1)
    # extension ticks
    s.line(x, y1, xx, y1, stroke=FAINT, w=0.7, dash="3,3")
    s.line(x, y2, xx, y2, stroke=FAINT, w=0.7, dash="3,3")
    my=(y1+y2)/2
    s.add(f'<g transform="translate({xx+ (14*side)},{my}) rotate(-90)">'
          f'<text font-family="\'Courier New\',monospace" font-size="17" fill="{FAINT}" '
          f'text-anchor="middle">{esc(label)}</text></g>')

def hdim(s, y, x1, x2, label, off=0):
    yy=y+off
    s.line(x1,yy,x2,yy,stroke=FAINT,w=1)
    for xx in (x1,x2):
        s.line(xx,yy-5,xx,yy+5,stroke=FAINT,w=1)
    s.line(x1,y,x1,yy,stroke=FAINT,w=0.7,dash="3,3")
    s.line(x2,y,x2,yy,stroke=FAINT,w=0.7,dash="3,3")
    s.text((x1+x2)/2, yy-8, label, size=17, fill=FAINT, anchor="middle")

def hatch_defs(s):
    s.add(f'''<defs>
      <pattern id="concrete" width="9" height="9" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="9" stroke="{HATCH}" stroke-width="0.8" opacity="0.55"/>
      </pattern>
      <pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse">
        <circle cx="1.5" cy="1.5" r="0.7" fill="{HATCH}" opacity="0.5"/>
      </pattern>
    </defs>''')

# view label
def vlabel(s,x,y,txt):
    s.text(x,y,txt,size=20,weight="700",fill=LINE)
    s.line(x, y+6, x+ (9*len(txt)) , y+6, stroke=ACCENT, w=2)

print("helpers ready")
