#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import importlib.util, os, math
spec = importlib.util.spec_from_file_location("gen", os.path.join(os.path.dirname(__file__),"gen.py"))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
from math import sin, cos, pi

OUT = g.OUT

# ---------------- shared geometry (design mm, y-up, origin base-center) ----------------
def plinth_pts(bw, bb):
    """Stepped hexagonal plinth, right-half profile bottom->top. Returns (points, top_y)."""
    p = [(bw,0),(bw,7),(bw-3.5,7),(bw-3.5,11),(bb+5,13.5),(bb+5,20),(bb,22)]
    return p, 22

class Piece:
    def __init__(self, key, name, code, H, bw, bb, tw):
        self.key=key; self.name=name; self.code=code
        self.H=H; self.bw=bw; self.bb=bb; self.tw=tw
        # to be filled: list of (label,value_mm)

def mapper(ox, oy, sc):
    return (lambda x: ox + x*sc), (lambda y: oy - y*sc)

# render one closed symmetric shape from right-half pts (bottom..top), mirrored
def sym_poly(s, right, X, Y, **kw):
    pts = [(X(x),Y(y)) for x,y in right]
    pts += [(X(-x),Y(y)) for x,y in reversed(right)]
    s.poly(pts, **kw)
    return pts

def sym_fill(s, right, X, Y, fill):
    pts = [(X(x),Y(y)) for x,y in right] + [(X(-x),Y(y)) for x,y in reversed(right)]
    d="M "+" L ".join(f"{a:.2f},{b:.2f}" for a,b in pts)+" Z"
    s.add(f'<path d="{d}" fill="{fill}" stroke="none"/>')

# vertical recessed slot (front face) as a rounded slit
def slot(s, X, Y, y0, y1, hw, top_round=True, stroke=g.ACCENT):
    x0,x1=X(-hw),X(hw); yy0,yy1=Y(y1),Y(y0)
    r = min((x1-x0)/2, 4)
    if top_round:
        d=f"M {x0:.2f},{yy1:.2f} L {x0:.2f},{yy0+r:.2f} Q {x0:.2f},{yy0:.2f} {(x0+x1)/2:.2f},{yy0:.2f} Q {x1:.2f},{yy0:.2f} {x1:.2f},{yy0+r:.2f} L {x1:.2f},{yy1:.2f}"
    else:
        d=f"M {x0:.2f},{yy1:.2f} L {x0:.2f},{yy0:.2f} L {x1:.2f},{yy0:.2f} L {x1:.2f},{yy1:.2f}"
    s.path(d, stroke=stroke, w=2, fill="none")

# =====================================================================
#  FRONT-ELEVATION builders per piece  (draw into s given X,Y, screen)
# =====================================================================
def draw_base_and_body(s, X, Y, P, body_top, taper_extra=0.0):
    """Draws plinth + tapered faceted body up to body_top(mm). Returns nothing."""
    pl, ptop = plinth_pts(P.bw, P.bb)
    # plinth fill (concrete) + outline
    sym_fill(s, pl, X, Y, "url(#dots)")
    sym_poly(s, pl, X, Y, stroke=g.LINE, w=2.4)
    # ledge shading lines
    for (xx,yy) in [(P.bw-3.5,7),(P.bb+5,13.5),(P.bb+5,20)]:
        s.line(X(-xx),Y(yy),X(xx),Y(yy),stroke=g.FAINT,w=1,opacity=0.7)
    # body trapezoid: from (bb,ptop) to (tw, body_top)
    tw=P.tw
    body=[(P.bb,ptop),(tw,body_top)]
    right=[(P.bb,ptop),(tw,body_top)]
    pts=[(X(P.bb),Y(ptop)),(X(tw),Y(body_top)),(X(-tw),Y(body_top)),(X(-P.bb),Y(ptop))]
    d="M "+" L ".join(f"{a:.2f},{b:.2f}" for a,b in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d, stroke=g.LINE, w=2.4, fill="none")
    # facet lines (hex corners) : two verticals each side
    for frac in (0.5,):
        s.line(X(P.bb*frac),Y(ptop),X(tw*frac),Y(body_top),stroke=g.FAINT,w=1.2,opacity=0.8)
        s.line(X(-P.bb*frac),Y(ptop),X(-tw*frac),Y(body_top),stroke=g.FAINT,w=1.2,opacity=0.8)
    return ptop

# ---- PAWN ----
def front_pawn(s,X,Y,P):
    ptop=draw_base_and_body(s,X,Y,P, P.H-14)
    tw=P.tw
    # small tower cap with central notch
    caph=14; y0=P.H-14; y1=P.H
    cw=tw*1.15
    # cap block
    pts=[(cw,y0),(cw,y1),(cw*0.34,y1),(cw*0.34,y1-6),(-cw*0.34,y1-6),(-cw*0.34,y1),(-cw,y1),(-cw,y0)]
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d,stroke=g.LINE,w=2.4)
    # front slit
    slot(s,X,Y, ptop+4, y0-2, tw*0.16)

# ---- ROOK ----
def front_rook(s,X,Y,P):
    ptop=draw_base_and_body(s,X,Y,P, P.H-20)
    tw=P.tw; y0=P.H-20; y1=P.H
    cw=tw*1.18
    # tower cap walls
    pts=[(cw,y0),(cw,y1)]
    # crenellations across top: 3 merlons, 2 gaps
    merl=[]
    n=3; gap=6
    xs=[-cw + (2*cw)*(i/(2*n-1+ (n-1)*0)) for i in range(0)]  # placeholder
    # build crenellated top manually
    top=[]
    step=(2*cw)/(2*n-1)
    x=-cw
    top.append((x,y1-8))
    for i in range(2*n-1):
        up = (i%2==0)
        nx=x+step
        if up:
            top.append((x,y1)); top.append((nx,y1)); top.append((nx,y1-8))
        else:
            top.append((x,y1-8)); top.append((nx,y1-8))
        x=nx
    # assemble full cap outline
    outline=[(cw,y0)]+[(p) for p in reversed(top)]+[(-cw,y0)]
    # NOTE reversed to keep winding; simpler: draw walls then top
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in [(-cw,y0),(-cw,y1-8)]+top+[(cw,y1-8),(cw,y0)])+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d,stroke=g.LINE,w=2.4)
    # arrow-slit windows on body (two thin)
    slot(s,X,Y, ptop+6, y0-6, tw*0.10)

# ---- BISHOP ----
def front_bishop(s,X,Y,P):
    # taller slender, top becomes pointed gothic spire
    spire_base=P.H-30
    ptop=draw_base_and_body(s,X,Y,P, spire_base)
    tw=P.tw
    # spire: pointed lancet
    pts=[(tw,spire_base),(tw*0.62,P.H-6),(0,P.H),(-tw*0.62,P.H-6),(-tw,spire_base)]
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d,stroke=g.LINE,w=2.4)
    # gothic ogive (pointed arch) recess inside spire/upper body
    ax=tw*0.44; ay0=spire_base-18; apex=P.H-12
    d2=(f"M {X(-ax):.2f},{Y(ay0):.2f} L {X(-ax):.2f},{Y(spire_base-2):.2f} "
        f"Q {X(-ax):.2f},{Y(apex-6):.2f} {X(0):.2f},{Y(apex):.2f} "
        f"Q {X(ax):.2f},{Y(apex-6):.2f} {X(ax):.2f},{Y(spire_base-2):.2f} "
        f"L {X(ax):.2f},{Y(ay0):.2f}")
    s.path(d2, stroke=g.ACCENT, w=2, fill="none")
    # vertical slot lower body
    slot(s,X,Y, ptop+6, ay0-2, tw*0.14)

# ---- KNIGHT ---- (curved segmented arch)
def front_knight(s,X,Y,P):
    # plinth
    pl, ptop = plinth_pts(P.bw, P.bb)
    g.SVG  # noop
    sym_fill(s, pl, X, Y, "url(#dots)")
    sym_poly(s, pl, X, Y, stroke=g.LINE, w=2.4)
    for (xx,yy) in [(P.bw-3.5,7),(P.bb+5,13.5),(P.bb+5,20)]:
        s.line(X(-xx),Y(yy),X(xx),Y(yy),stroke=g.FAINT,w=1,opacity=0.7)
    # a short trapezoid pedestal block above plinth
    ped_top=ptop+16; tw=P.tw
    pts=[(P.bb,ptop),(tw,ped_top),(-tw,ped_top),(-P.bb,ptop)]
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>'); s.path(d,stroke=g.LINE,w=2.4)
    # Thick arched neck (segmented viaduct / horse-neck) curving forward over an open arch.
    top=P.H
    cid=f"kclip_{int(X(0))}_{int(Y(0))}"
    # OUTER boundary: back column up the left, round over the top, down the muzzle at front.
    # INNER boundary (throat): concave underside leaving a gothic arch opening.
    outer=(
      f"M {X(-tw*0.62):.2f},{Y(ped_top):.2f} "
      f"L {X(-tw*0.66):.2f},{Y(top*0.60):.2f} "                                   # back of neck (up)
      f"Q {X(-tw*0.66):.2f},{Y(top-1):.2f} {X(-tw*0.15):.2f},{Y(top):.2f} "        # shoulder round-over
      f"Q {X(tw*0.45):.2f},{Y(top+0.5):.2f} {X(tw*0.9):.2f},{Y(top*0.80):.2f} "    # crown of the arch, forward
      f"Q {X(tw*1.18):.2f},{Y(top*0.66):.2f} {X(tw*1.02):.2f},{Y(top*0.50):.2f} "  # muzzle / nose
      f"L {X(tw*0.66):.2f},{Y(top*0.46):.2f} "                                     # underside of muzzle (chin)
      f"Q {X(tw*0.80):.2f},{Y(top*0.60):.2f} {X(tw*0.40):.2f},{Y(top*0.66):.2f} "  # throat (concave)
      f"Q {X(-tw*0.02):.2f},{Y(top*0.66):.2f} {X(tw*0.04):.2f},{Y(top*0.44):.2f} " # inner arch curve
      f"L {X(tw*0.04):.2f},{Y(ped_top):.2f} Z")                                    # front leg down to pedestal
    s.add(f'<defs><clipPath id="{cid}"><path d="{outer}"/></clipPath></defs>')
    s.add(f'<path d="{outer}" fill="url(#dots)" stroke="none"/>')
    s.path(outer, stroke=g.LINE, w=2.4, fill="none")
    # voussoir joint lines (clipped to the neck) — radial stone segments over the arch
    s.add(f'<g clip-path="url(#{cid})">')
    import math as _m
    ccx,ccy = tw*0.02, top*0.60
    for a in range(-10, 200, 26):
        ra=_m.radians(a)
        x1,y1 = ccx+_m.cos(ra)*tw*0.35, ccy+_m.sin(ra)*(top*0.30)
        x2,y2 = ccx+_m.cos(ra)*tw*1.35, ccy+_m.sin(ra)*(top*0.55)
        s.line(X(x1),Y(y1),X(x2),Y(y2),stroke=g.FAINT,w=1.3,opacity=0.85)
    s.add('</g>')
    # eye slot near the muzzle
    s.line(X(tw*0.62),Y(top*0.68),X(tw*0.82),Y(top*0.66),stroke=g.ACCENT,w=2.4)

# ---- QUEEN ---- (tall, blooming fluted crown of prongs)
def front_queen(s,X,Y,P):
    crown_base=P.H-34
    ptop=draw_base_and_body(s,X,Y,P, crown_base)
    tw=P.tw
    # crown: several pointed prongs splaying out
    prongs=5
    top=P.H
    xs=[(-1+2*i/(prongs-1)) for i in range(prongs)]  # -1..1
    # draw each prong as thin spike from crown_base rim
    rim=tw*1.05
    outline=[(-rim,crown_base)]
    for i,xf in enumerate(xs):
        base_x=xf*rim*0.9
        tip_h = top if i in (0,prongs-1,prongs//2) else top-8
        splay = xf* tw*0.25
        outline.append((base_x-tw*0.14, crown_base+6))
        outline.append((base_x+splay, tip_h))
        outline.append((base_x+tw*0.14, crown_base+6))
    outline.append((rim,crown_base))
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in outline)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d,stroke=g.LINE,w=2.4)
    # central vertical slot splitting the crown (Y groove)
    slot(s,X,Y, ptop+6, crown_base+4, tw*0.13)
    s.line(X(0),Y(crown_base+4),X(-tw*0.22),Y(crown_base+20),stroke=g.ACCENT,w=1.8)
    s.line(X(0),Y(crown_base+4),X(tw*0.22),Y(crown_base+20),stroke=g.ACCENT,w=1.8)

# ---- KING ---- (tall, cross/split crown, long front slot with Y top)
def front_king(s,X,Y,P):
    crown_base=P.H-26
    ptop=draw_base_and_body(s,X,Y,P, crown_base)
    tw=P.tw
    top=P.H
    cw=tw*1.12
    # crown cap: two side horns + central cross notch
    pts=[(cw,crown_base),(cw,top-6),(cw*0.5,top-6),(cw*0.5,top),(cw*0.16,top),
         (cw*0.16,top-10),(-cw*0.16,top-10),(-cw*0.16,top),(-cw*0.5,top),
         (-cw*0.5,top-6),(-cw,top-6),(-cw,crown_base)]
    d="M "+" L ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="none"/>')
    s.path(d,stroke=g.LINE,w=2.4)
    # long front slot with Y split at top
    slot(s,X,Y, ptop+6, crown_base-6, tw*0.12)
    yv=crown_base-6
    s.line(X(0),Y(yv),X(-tw*0.3),Y(crown_base+8),stroke=g.ACCENT,w=2)
    s.line(X(0),Y(yv),X(tw*0.3),Y(crown_base+8),stroke=g.ACCENT,w=2)

FRONT={"pawn":front_pawn,"rook":front_rook,"bishop":front_bishop,
       "knight":front_knight,"queen":front_queen,"king":front_king}

# =====================================================================
#  SIDE + TOP (plan) simplified views
# =====================================================================
def draw_side(s,X,Y,P,key):
    # side elevation: similar silhouette; knight differs (arch seen edge-on = slab)
    if key=="knight":
        front_knight(s,X,Y,P)   # arch profile is the characteristic side too (rotate)
        return
    FRONT[key](s,X,Y,P)

def draw_top(s,cx,cy,sc,P,key):
    # hexagonal plan of base with facet + top feature footprint
    r=P.bw*sc
    pts=[(cx+r*cos(pi/6+ i*pi/3), cy+r*sin(pi/6+ i*pi/3)) for i in range(6)]
    d="M "+" L ".join(f"{x:.2f},{y:.2f}" for x,y in pts)+" Z"
    s.add(f'<path d="{d}" fill="url(#dots)" stroke="{g.LINE}" stroke-width="2.2"/>')
    r2=P.tw*sc
    pts2=[(cx+r2*cos(pi/6+ i*pi/3), cy+r2*sin(pi/6+ i*pi/3)) for i in range(6)]
    s.poly(pts2,stroke=g.FAINT,w=1.4,dash="5,4")
    # centre marks
    s.line(cx-r-10,cy,cx+r+10,cy,stroke=g.FAINT,w=0.8,dash="8,4,2,4")
    s.line(cx,cy-r-10,cx,cy+r+10,stroke=g.FAINT,w=0.8,dash="8,4,2,4")
    # top feature footprint
    if key=="rook":
        s.add(f'<rect x="{cx-r2*0.7:.2f}" y="{cy-r2*0.7:.2f}" width="{r2*1.4:.2f}" height="{r2*1.4:.2f}" fill="none" stroke="{g.ACCENT}" stroke-width="1.6"/>')
    elif key in("king","queen","pawn","bishop"):
        s.line(cx,cy-r2*0.6,cx,cy+r2*0.6,stroke=g.ACCENT,w=1.8)
    elif key=="knight":
        s.line(cx-r2*0.2,cy-r2*0.7,cx-r2*0.2,cy+r2*0.7,stroke=g.ACCENT,w=1.8)

# =====================================================================
#  SHEET
# =====================================================================
PIECES=[
 Piece("pawn","Pawn / Пешка","PX01-P",   58, 17, 11.5, 8.5),
 Piece("rook","Rook / Ладья","PX01-R",   82, 20, 13.5, 11),
 Piece("knight","Knight / Конь","PX01-N",88, 20, 13.5, 11),
 Piece("bishop","Bishop / Слон","PX01-B",98, 19, 12.5, 8.5),
 Piece("queen","Queen / Ферзь","PX01-Q",112, 22, 14.5, 10.5),
 Piece("king","King / Король","PX01-K", 120, 23, 15,   10.5),
]

def render(P, idx):
    s=g.SVG()
    g.frame(s); g.hatch_defs(s)
    s.text(60,70,"CONCRETE CHESS — ENGINEERING BLUEPRINT",size=26,weight="700")
    s.text(60,98,"Gothic / Brutalist architectural series  •  orthographic projection (1st angle)",size=15,fill=g.FAINT)
    g.titleblock(s,P.name,P.code,P.H,P.bw*2,idx)

    # scale mm->px
    sc = 620/ max(P.H, 60) if P.H>0 else 6
    sc = min(sc, 6.4)
    # FRONT VIEW (left)
    fx, fy = 300, 830
    g.vlabel(s, fx-70, 150, "FRONT ELEVATION")
    FRONT[P.key](s, *mapper(fx,fy,sc), P)
    # base center + centreline
    s.line(fx,fy+18,fx,fy-P.H*sc-40,stroke=g.FAINT,w=0.8,dash="10,4,3,4",opacity=0.8)
    s.line(fx-P.bw*sc-30,fy,fx+P.bw*sc+30,fy,stroke=g.FAINT,w=0.8,opacity=0.6)
    # dims
    g.vdim(s, fx+P.bw*sc, fy-P.H*sc, fy, f"{P.H}", side=1, off=P.bw*sc+70)
    g.hdim(s, fy+8, fx-P.bw*sc, fx+P.bw*sc, f"{P.bw*2:.0f}", off=70)

    # SIDE VIEW (middle)
    sx, sy = 760, 830
    g.vlabel(s, sx-60, 150, "SIDE ELEVATION")
    draw_side(s, *mapper(sx,sy,sc), P, P.key)
    s.line(sx,sy+18,sx,sy-P.H*sc-40,stroke=g.FAINT,w=0.8,dash="10,4,3,4",opacity=0.8)

    # TOP VIEW (right upper)
    tx, ty = 1200, 360
    g.vlabel(s, tx-70, 150, "TOP / PLAN")
    draw_top(s, tx, ty, sc*0.9, P, P.key)
    g.hdim(s, ty+P.bw*sc*0.9+16, tx-P.bw*sc*0.9, tx+P.bw*sc*0.9, f"⌀{P.bw*2:.0f}", off=26)

    # notes block (right lower, above title)
    nx,ny=1050,560
    s.add(f'<rect x="{nx}" y="{ny}" width="500" height="230" fill="#0b2f4d" stroke="{g.FAINT}" stroke-width="1"/>')
    s.text(nx+16,ny+30,"DESIGN NOTES",size=17,weight="700",fill=g.ACCENT)
    for i,ln in enumerate(NOTES[P.key]):
        s.text(nx+16, ny+58+i*26, ln, size=14, fill=g.LINE)

    open(os.path.join(OUT,f"{idx:02d}_{P.key}.svg"),"w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{g.SHEET_W}" height="{g.SHEET_H}" '
        f'viewBox="0 0 {g.SHEET_W} {g.SHEET_H}">\n{s.out()}\n</svg>')
    print("wrote", f"{idx:02d}_{P.key}.svg")

NOTES={
 "pawn":["• Stepped hexagonal plinth (2 ledges).","• Tapered faceted shaft.","• Mini watch-tower cap with","  central arrow-slit + notch.","• Shortest piece of the set."],
 "rook":["• Square castle tower.","• Crenellated top: 3 merlons /","  2 embrasures (battlements).","• Vertical arrow-slit on face.","• Reads as a fortress bastion."],
 "knight":["• Segmented arch / viaduct form","  curving forward (horse neck).","• Voussoir block joint lines.","• 'Eye' slot near the muzzle.","• Rises from a bevelled pedestal."],
 "bishop":["• Slender obelisk.","• Gothic pointed-arch (ogive)","  window recessed near apex.","• Lancet spire = bishop's mitre.","• Long vertical slot on shaft."],
 "queen":["• Tallest-but-one; slender.","• Fluted CROWN: 5 splayed","  pointed prongs (coronet).","• Central Y-groove splits crown.","• Regal, feathered silhouette."],
 "king":["• Tallest piece.","• CROWN cap: two horns +","  central cross-notch (the cross).","• Long front slot, Y-split top.","• Dominant fortress-tower stance."],
}

if __name__=="__main__":
    for i,P in enumerate(PIECES,1):
        render(P,i)
    print("done")
