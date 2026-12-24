#!/usr/bin/env python3
"""Draw the pictures of the Currency tab (gui/cwp_fx_currency_tab.gui).

    python3 tools/currency_desk/draw.py [--look vanilla|war_room] [--out DIR] [--png DIR]

Every picture is a layer of one desk of 530 x 318 points, drawn as SVG and rendered at two pixels a point by
Chromium (Node with Playwright), cropped to what is drawn and saved as DXT5 .dds. layers.json beside this script
records where each layer sits; make_tab.py reads it. All art is drawn here: nothing is taken from the game.
--look war_room draws the same layers in gunmetal instead of brass, under the same file names, for the skin.
Needs Pillow and Playwright; the finished .dds files are committed, so nobody else has to run it.
"""
import argparse
import json
import math
import os

import re
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "gfx", "interface", "cwp_currency_desk")


def pol(cx,cy,r,a): a=math.radians(a); return cx+r*math.cos(a), cy+r*math.sin(a)
def wedge(cx,cy,r0,r1,a0,a1,**k):
    x0,y0=pol(cx,cy,r1,a0);x1,y1=pol(cx,cy,r1,a1);x2,y2=pol(cx,cy,r0,a1);x3,y3=pol(cx,cy,r0,a0)
    l=1 if abs(a1-a0)>180 else 0; s=1 if a1>a0 else 0
    at=' '.join(f'{a.replace("_","-")}="{v}"' for a,v in k.items())
    return f'<path d="M{x0:.1f} {y0:.1f}A{r1} {r1} 0 {l} {s} {x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}A{r0} {r0} 0 {l} {1-s} {x3:.1f} {y3:.1f}Z" {at}/>'
DK='#1d130c'
BR='url(#brass)'
def coin(cx,cy,w=15,h=5.5,d=5,f=BR):
    return f'<path d="M{cx-w} {cy}v{d}a{w} {h} 0 0 0 {2*w} 0v-{d}z" fill="{f}" stroke="{DK}" stroke-width="1.4"/><ellipse cx="{cx}" cy="{cy}" rx="{w}" ry="{h}" fill="#e2c896" stroke="{DK}" stroke-width="1.4"/>'
def stack(cx,base,n,w=13): return ''.join(coin(cx,base-i*5.6,w,4.6,4.6) for i in range(n))
def note(x,y,w,h,f=BR): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="{f}" stroke="{DK}" stroke-width="1.3"/><circle cx="{x+w/2}" cy="{y+h/2}" r="{h*.27}" fill="none" stroke="{DK}" stroke-width="1.3"/>'
def person(x,y,s=1,f=BR): return f'<g transform="translate({x} {y}) scale({s})"><circle cx="0" cy="-9" r="4" fill="{f}" stroke="{DK}" stroke-width="1"/><path d="M-6 9V1q0-5 6-5t6 5v8z" fill="{f}" stroke="{DK}" stroke-width="1"/></g>'
def ingot(x,y,w=18,h=9,f='url(#gold)',op=1): return f'<path d="M{x} {y+h}L{x+3} {y}H{x+w-3}L{x+w} {y+h}Z" fill="{f}" stroke="#2a1b0c" stroke-width="1.1" opacity="{op}"/>'
I={}
I['tight']=coin(24,23,18,7,6)
I['neutral']=stack(24,34,3,15)
I['easy']=stack(14,36,4,11)+stack(35,36,3,11)+stack(25,40,2,11)
I['print']=''.join(f'<g transform="rotate({a} 24 46)">{note(11,12,26,14,f)}</g>' for a,f in ((-26,'#a98f5c'),(0,'#cdb67f'),(26,'#ecdcb2')))
I['tag']=f'<g transform="rotate(-38 24 24)"><path d="M6 24L15 13H41V35H15Z" fill="{BR}" stroke="{DK}" stroke-width="1.5"/><circle cx="16" cy="24" r="2.8" fill="{DK}"/></g>'
I['snow']=I['tag'].replace(BR,'#5f7f92').replace('rotate(-38 24 24)','translate(-5 -5) scale(1.200) rotate(-38 24 24)')+''.join(f'<g fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round">'+''.join(f'<path transform="rotate({a} 27 23)" d="M27 23V11M27 15l-3-3M27 15l3-3"/>' for a in range(0,360,60))+'</g>' for c,w in ((DK,4.6),('#f2f8fb',2.2)))
I['newcur']=note(4,6,26,13,'#7d6540')+'<path d="M8 4L27 21" stroke="#d0533a" stroke-width="3.500"/>'+note(10,24,34,18,'#ecdcb2')+'<path d="M36 6v12m-5-5l5 6 5-6" fill="none" stroke="#9fc06a" stroke-width="3.500"/>'
I['bread']=f'<path d="M7 22q0-10 17-10t17 10q0 4-4 5v9H11v-9q-4-1-4-5z" fill="{BR}" stroke="{DK}" stroke-width="1.5"/><path d="M17 15l-3 8M25 14l-3 9M33 15l-3 8" stroke="{DK}" stroke-width="1.6"/>'
I['helmet']=f'<path d="M7 30Q7 11 24 11T41 30l3 4H4z" fill="{BR}" stroke="{DK}" stroke-width="1.5"/><path d="M24 17l2 4.3 4.700.6-3.400 3.200.9 4.600-4.200-2.300-4.200 2.300.9-4.600-3.400-3.200 4.700-.6z" fill="{DK}"/>'
I['oldnote']=note(4,9,34,18,'#a8915f')+f'<circle cx="32" cy="31" r="11" fill="#e6d6ad" stroke="{DK}" stroke-width="2.200"/><path d="M32 24v7.500l5 3" fill="none" stroke="{DK}" stroke-width="2.400"/>'
I['dev']=stack(20,33,3,14)+'<path d="M36 8v20m-7-7l7 8 7-8" fill="none" stroke="#1d130c" stroke-width="8"/><path d="M36 8v20m-7-7l7 8 7-8" fill="none" stroke="#e06a4c" stroke-width="4.5"/>'
I['shield']=f'<path d="M24 5L41 11V23Q41 37 24 44Q7 37 7 23V11Z" fill="{BR}" stroke="{DK}" stroke-width="1.6"/><path d="M24 10L36.500 14.500V23Q36.500 33.500 24 39Q11.500 33.500 11.500 23V14.500Z" fill="none" stroke="{DK}" stroke-width="1.2" opacity=".6"/><circle cx="24" cy="23.500" r="7.500" fill="#e2c896" stroke="{DK}" stroke-width="1.5"/>'
I['float']=f'<circle cx="24" cy="19" r="12" fill="{BR}" stroke="{DK}" stroke-width="1.500"/><circle cx="24" cy="19" r="8" fill="none" stroke="{DK}" stroke-width="1" opacity=".6"/><path d="M2 28q5.500-6 11 0t11 0 11 0 11 0V42H2z" fill="#4f7383" stroke="{DK}" stroke-width="1.400"/><path d="M3 35q5-5 10.500 0t10.500 0 10.500 0 10.500 0" fill="none" stroke="#a9c8d2" stroke-width="1.800"/>'
I['buoy']=f'<circle cx="24" cy="24" r="14" fill="none" stroke="{DK}" stroke-width="12"/><circle cx="24" cy="24" r="14" fill="none" stroke="#d9c79f" stroke-width="9"/><circle cx="24" cy="24" r="14" fill="none" stroke="#b5452f" stroke-width="9" stroke-dasharray="11 11" stroke-dashoffset="5.500"/>'
I['close']=f'<rect x="6" y="6" width="36" height="37" rx="2" fill="{BR}" stroke="{DK}" stroke-width="1.500"/><rect x="11" y="11" width="26" height="27" fill="#21160e"/>'+ingot(14,29,10,7)+ingot(24,29,10,7)+f'<g fill="#8d7a58" stroke="{DK}" stroke-width=".8"><rect x="11" y="11" width="26" height="4.500"/><rect x="11" y="15.500" width="26" height="4.500"/><rect x="11" y="20" width="26" height="4.500"/></g>'
I['lock']=f'<path d="M15 22V15a9 9 0 0 1 18 0V22" fill="none" stroke="{DK}" stroke-width="7"/><path d="M15 22V15a9 9 0 0 1 18 0V22" fill="none" stroke="#c4aa7a" stroke-width="4"/><rect x="10" y="21" width="28" height="21" rx="2.500" fill="{BR}" stroke="{DK}" stroke-width="1.500"/><circle cx="24" cy="30" r="3" fill="{DK}"/><path d="M24 30v6" stroke="{DK}" stroke-width="2.400"/>'
I['ball']=f'<circle cx="17" cy="31" r="12.500" fill="#6b5a45" stroke="{DK}" stroke-width="1.500"/><ellipse cx="13" cy="26" rx="4" ry="2.600" fill="#a8936f" transform="rotate(-35 13 26)"/><g fill="none" stroke="#c4aa7a" stroke-width="2.800"><ellipse cx="28.500" cy="19.500" rx="4.500" ry="2.800" transform="rotate(-45 28.500 19.500)"/><ellipse cx="34" cy="14" rx="4.500" ry="2.800" transform="rotate(-45 34 14)"/><circle cx="40" cy="7.500" r="4.500"/></g>'
I['hand']=f'<path d="M14 24V12q0-3 2.500-3t2.500 3V7q0-3 2.500-3t2.500 3v5-3q0-3 2.500-3t2.500 3v6q0-2.500 2.500-2.500t2.500 2.500v14q0 12-11 12-8 0-11-7l-6-11q-1-3 1.500-4t4.500 3z" fill="#d0533a" stroke="{DK}" stroke-width="1.600"/>'
def ship(out,col):
    ar='M35 14h9m-4-4l4.500 4-4.500 4' if out else 'M44 14h-9m4-4l-4.500 4 4.500 4'
    return f'<path d="M4 29H40L35 39H9Z" fill="{BR}" stroke="{DK}" stroke-width="1.300"/><rect x="9" y="19" width="8" height="10" fill="{BR}" stroke="{DK}"/><rect x="18" y="23" width="7" height="6" fill="{BR}" stroke="{DK}"/><rect x="26" y="23" width="7" height="6" fill="{BR}" stroke="{DK}"/><path d="{ar}" fill="none" stroke="{col}" stroke-width="3"/>'
def ic(n,x,y,s,op=1,extra=''): 
    b=I[n] if n in I else n
    return f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="0 0 48 48" opacity="{op}" {extra}><g filter="url(#sh)">{b}</g></svg>'
def btn(cx,cy,r,n,state='on',tint=None):
    # vanilla round wood button: round_button_big_bg + frame
    o={'on':1,'off':.38,'held':1}[state]
    s=''
    if state=='held': s+=f'<circle cx="{cx}" cy="{cy}" r="{r+9}" fill="url(#halo)"/>'
    s+=f'<circle cx="{cx}" cy="{cy+2}" r="{r+1}" fill="#000" opacity=".45"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{"wood" if state!="held" else "woodlit"})" stroke="url(#rim)" stroke-width="3.500"/><circle cx="{cx}" cy="{cy}" r="{r-3}" fill="none" stroke="#120b07" stroke-width="1" opacity=".7"/>'
    if tint: s+=f'<circle cx="{cx}" cy="{cy}" r="{r-3}" fill="{tint}" opacity=".28"/>'
    k=r*1.34
    return s+ic(n,cx-k/2,cy-k/2,k,o)
def ring(cx,cy,r,v,c,w=5):
    C=2*math.pi*r
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#120b07" stroke-width="{w+2}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{C*v:.1f} {C}" transform="rotate(-90 {cx} {cy})"/>'
def num(x,y,t,s=16,c='#eadfc6',a='middle',w=600): return f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" text-anchor="{a}" font-weight="{w}" class="n">{t}</text>'
defs='''<svg width="0" height="0" style="position:absolute"><defs>
<linearGradient id="brass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9c090"/><stop offset=".55" stop-color="#b39058"/><stop offset="1" stop-color="#8a6334"/></linearGradient>
<linearGradient id="copper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c99a63"/><stop offset="1" stop-color="#8d5c33"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe28a"/><stop offset=".5" stop-color="#e0ae3c"/><stop offset="1" stop-color="#a97420"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3cb98"/><stop offset=".35" stop-color="#8b6b3d"/><stop offset=".6" stop-color="#5a4125"/><stop offset="1" stop-color="#b8965c"/></linearGradient>
<linearGradient id="goldrim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0b0"/><stop offset=".45" stop-color="#d49f33"/><stop offset=".7" stop-color="#99691d"/><stop offset="1" stop-color="#f0c65c"/></linearGradient>
<radialGradient id="face"><stop offset="0" stop-color="#4a3626"/><stop offset=".8" stop-color="#33241a"/><stop offset="1" stop-color="#1f150e"/></radialGradient>
<radialGradient id="hub" cx=".4" cy=".3"><stop offset="0" stop-color="#573e2a"/><stop offset="1" stop-color="#271a11"/></radialGradient>
<radialGradient id="hubr" cx=".4" cy=".3"><stop offset="0" stop-color="#7a3323"/><stop offset="1" stop-color="#2d110b"/></radialGradient>
<radialGradient id="wood" cx=".4" cy=".3"><stop offset="0" stop-color="#6a4a30"/><stop offset="1" stop-color="#33211a"/></radialGradient>
<radialGradient id="woodlit" cx=".4" cy=".3"><stop offset="0" stop-color="#8f6c3f"/><stop offset="1" stop-color="#4a3018"/></radialGradient>
<radialGradient id="halo"><stop offset=".6" stop-color="#ffd98a" stop-opacity=".75"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
<radialGradient id="alarm"><stop offset=".7" stop-color="#e2381f" stop-opacity=".75"/><stop offset="1" stop-color="#e2381f" stop-opacity="0"/></radialGradient>
<radialGradient id="redwash" cx=".5" cy=".5" r=".62"><stop offset="0" stop-color="#b02412" stop-opacity=".6"/><stop offset="1" stop-color="#8d1c10" stop-opacity="0"/></radialGradient><radialGradient id="ember"><stop offset="0" stop-color="#e2381f" stop-opacity=".75"/><stop offset="1" stop-color="#e2381f" stop-opacity="0"/></radialGradient>
<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#463326"/><stop offset="1" stop-color="#2d2018"/></linearGradient>
<linearGradient id="redplate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5c2118"/><stop offset="1" stop-color="#33120d"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>
<linearGradient id="cloth" x1="0" y1="0" x2="1" y2=".3"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset=".5" stop-color="#000" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity=".05"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="1.500" stdDeviation="1" flood-color="#000" flood-opacity=".6"/></filter>
<filter id="blur"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs></svg>'''

# The war room look: brass becomes gunmetal, wood becomes black glass. Signal colours stay.
WAR = {
    "#d9c090": "#aeb8bb", "#b39058": "#6f797d", "#8a6334": "#3f474a", "#e3cb98": "#c4ced1", "#8b6b3d": "#59636a",
    "#5a4125": "#23292b", "#b8965c": "#7d888c", "#4a3626": "#1c2326", "#33241a": "#0f1416", "#1f150e": "#080b0c",
    "#573e2a": "#262f33", "#271a11": "#0b0f10", "#6a4a30": "#2a3235", "#33211a": "#101517", "#e2c896": "#dfe6e4",
    "#1a110b": "#050708", "#8f7a55": "#8a969a", "#c99a63": "#a9b4b8", "#8d5c33": "#4c565a", "#2a1c13": "#0d1113",
    "#1c120b": "#080b0c", "#7d6540": "#59636a", "#b79a66": "#8f9a9e", "#c4aa7a": "#a9b4b8", "#8d7a58": "#59636a",
    "#6b5a45": "#39424a", "#a8936f": "#7d888c", "#4a3f34": "#2a3235", "#9a8a70": "#7d888c", "#cdb67f": "#b9c4bd",
    "#8a7146": "#59636a", "#a98f5c": "#87938d", "#ecdcb2": "#dfe6d8", "#a8915f": "#87938d", "#e6d6ad": "#dfe6d8",
}

W, H = 530, 318
Z = ["#8a9f5e", "#d0a748", "#cf6f2e", "#b3261c"]
CX, CY = 265, 163
LAYERS = {}


def ua(p):
    """Angle of the boundary before point p on the price arc (eight points, left to right over the top)."""
    return 186 + p * 21


def la(v, lo, hi):
    """Angle of a value on the lower arc, lo at the left end, hi at the right end."""
    return 174 - (v - lo) / (hi - lo) * 168


def tick(a, r0, r1, colour, width):
    x0, y0 = pol(CX, CY, r0, a)
    x1, y1 = pol(CX, CY, r1, a)
    return f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{colour}" stroke-width="{width}"/>'


def needle(a, c):
    return (f'<g transform="rotate({a} {CX} {CY})" filter="url(#sh)"><path d="M{CX+61} {CY-6.5}L{CX+103} {CY-1.2}'
            f'V{CY+1.2}L{CX+61} {CY+6.5}Z" fill="{c}" stroke="{DK}" stroke-width="1.2"/></g>')


def lit(a0, a1, c):
    return (wedge(CX, CY, 102, 124, a0, a1, fill=c) + wedge(CX, CY, 102, 124, a0, a1, fill="url(#sheen)", opacity=.5)
            + wedge(CX, CY, 102, 124, a0, a1, fill="none", stroke="#ffe9b8", stroke_width=2, filter="url(#glow)"))


def dial():
    LAYERS["alarm"] = (f'<circle cx="{CX}" cy="{CY}" r="157" fill="url(#alarm)"/>')
    s = f'<circle cx="{CX}" cy="{CY+5}" r="137" fill="#000" opacity=".5" filter="url(#blur)"/>'
    s += (f'<circle cx="{CX}" cy="{CY}" r="133" fill="url(#rim)" stroke="#120b07"/><circle cx="{CX}" cy="{CY}" '
          f'r="127" fill="#1a110b"/><circle cx="{CX}" cy="{CY}" r="99" fill="url(#face)" stroke="#0d0805" '
          f'stroke-width="2"/>')
    for z in range(4):
        a0, a1 = ua(z * 2) + 1, ua(z * 2 + 2) - 1
        s += wedge(CX, CY, 102, 124, a0, a1, fill=Z[z], opacity=.2)
        s += wedge(CX, CY, 102, 124, a0, a1, fill="url(#sheen)", opacity=.5)
        LAYERS[f"zone_{z}"] = lit(a0, a1, Z[z])
        LAYERS[f"next_{z}"] = wedge(CX, CY, 104, 122, a0 + .8, a1 - .8, fill=Z[z], fill_opacity=.45, stroke=Z[z],
                                    stroke_width=2.6, stroke_dasharray="6 4")
    for p in range(9):
        s += tick(ua(p), 92 if p % 2 else 88, 98, "#8f7a55", 1 if p % 2 else 1.8)
    for a in (180, 0):
        x, y = pol(CX, CY, 113, a)
        s += (f'<circle cx="{x}" cy="{y}" r="6.5" fill="{BR}" stroke="{DK}" stroke-width="1.5"/>'
              f'<path d="M{x-3.5} {y}h7" stroke="{DK}" stroke-width="1.5"/>')
    s += hub("url(#rim)", "url(#hub)")
    LAYERS["dial"] = s
    LAYERS["hub_key"] = hub("url(#goldrim)", "url(#hub)") + "".join(
        '<circle cx="%.1f" cy="%.1f" r="1.7" fill="#e7c566"/>' % pol(CX, CY, 45, k * 18) for k in range(20))
    cr = (f"M{CX+50} {CY-14}L{CX+37} {CY-9}L{CX+33} {CY+3}L{CX+20} {CY+8}L{CX+17} {CY+22}M{CX+37} {CY-9}L{CX+28} "
          f"{CY-16}M{CX+20} {CY+8}L{CX+30} {CY+18}M{CX-49} {CY+12}L{CX-37} {CY+15}L{CX-31} {CY+27}")
    LAYERS["cracks"] = (f'<circle cx="{CX}" cy="{CY}" r="49" fill="#d0331c" opacity=".25"/><path d="{cr}" fill="none" '
                        f'stroke="#0b0503" stroke-width="2.8" stroke-linejoin="bevel"/><path d="{cr}" fill="none" '
                        f'stroke="#e8a06f" stroke-width=".8" opacity=".7" transform="translate(1.3 1.3)"/>')
    LAYERS["sign_none"] = (f'<path transform="translate({CX} {CY})" d="M0 -30L8.500 -10.500 29.500 -9 13.500 4.500 18.500 '
                           f'25.500 0 14 -18.500 25.500 -13.500 4.500 -29.500 -9 -8.500 -10.500Z" fill="{BR}" stroke="{DK}" '
                           f'stroke-width="1.5" filter="url(#sh)"/>')
    for p in range(8):
        LAYERS[f"needle_{p}"] = needle(ua(p) + 10.5, "#f0dfb4")
    LAYERS["glass"] = (f'<circle cx="{CX}" cy="{CY}" r="126" fill="#5f6a70" opacity=".34"/><path d="M{CX-105} {CY-40}'
                       f'A112 112 0 0 1 {CX-10} {CY-111}L{CX+22} {CY-109}A150 150 0 0 0 {CX-98} {CY+30}Z" '
                       f'fill="#dfeaf0" opacity=".13"/><circle cx="{CX}" cy="{CY+131}" r="21" fill="url(#wood)" '
                       f'stroke="url(#rim)" stroke-width="3"/>' + ic("lock", CX - 14, CY + 116, 28))


def hub(rim, face):
    return (f'<circle cx="{CX}" cy="{CY+3}" r="59" fill="#000" opacity=".5"/><circle cx="{CX}" cy="{CY}" r="58" '
            f'fill="{rim}" stroke="{DK}" stroke-width="1.5"/><circle cx="{CX}" cy="{CY}" r="54.5" fill="none" '
            f'stroke="{DK}" stroke-width="5" stroke-dasharray="1.3 2.1" opacity=".65"/><circle cx="{CX}" cy="{CY}" '
            f'r="50" fill="{face}" stroke="{DK}"/>')


def plaque():
    y, w = CY - 129, 64
    plate = (f'<path d="M{CX-w/2} {y-13}h{w}l7 13-7 13h-{w}l-7-13z" fill="#2a1c13" stroke="url(#rim)" '
             f'stroke-width="2.4"/>')
    for st in range(4):
        s = plate + ic("tag", CX - (13 if st == 0 else 28), y - 13, 26)
        for i in range(st):
            x = CX + (4 if st < 3 else 1) + i * (12 if st < 3 else 10)
            s += (f'<path d="M{x-4} {y+4}L{x} {y-4}L{x+4} {y+4}" fill="none" stroke="{Z[st]}" stroke-width="3"/>')
        LAYERS[f"prices_{st}"] = s
        n = (1, 3, 4, 6)[st]
        LAYERS[f"queue_{st}"] = plate + "".join(
            person(CX - (n - 1) * 5.25 + i * 10.5, y + 2, .88, Z[st] if st else BR) for i in range(n))


def lower():
    LAYERS["low_plain"] = wedge(CX, CY, 102, 124, 174, 6, fill="#4a3f34", opacity=.6)
    s = wedge(CX, CY, 102, 124, 174, 6, fill="#35566a", opacity=.75)
    for r, o in ((107, .5), (113, .8), (119, .5)):
        pts = [pol(CX, CY, r + 2.4 * math.sin(k * math.pi / 7 + r), 174 - k) for k in range(0, 169, 2)]
        s += ('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
              + f'" fill="none" stroke="#a9c8d2" stroke-width="1.6" opacity="{o}"/>')
    LAYERS["low_water"] = s
    s = wedge(CX, CY, 102, 124, 174, 6, fill="#4a3f34")
    for k in range(0, 169, 7):
        s += tick(174 - k, 102, 124, "#15100b", 3) + tick(174 - k - .6, 102, 124, "#9a8a70", 1)
    LAYERS["low_shutter"] = s
    # the exchange rate against par: -40 to +60
    zones = [(-40, -10, "#6f8f86", .4), (-10, 10, Z[0], .4), (10, 25, "#8d7c5c", .4), (25, 40, Z[1], .45),
             (40, 60, Z[3], .55)]
    s = ""
    for i, (lo, hi, c, o) in enumerate(zones):
        a0, a1 = la(lo, -40, 60) - .7, la(hi, -40, 60) + .7
        s += wedge(CX, CY, 102, 124, a0, a1, fill=c, opacity=o)
        LAYERS[f"rate_{i}"] = lit(a0, a1, c)
    for v in range(-40, 61, 10):
        s += tick(la(v, -40, 60), 92, 98, "#8f7a55", 1)
    LAYERS["low_rate"] = s
    x, y = pol(CX, CY, 113, la(0, -40, 60))
    LAYERS["par_mark"] = (f'<g transform="translate({x:.1f} {y:.1f}) rotate({la(0, -40, 60)-90:.1f})" '
                          f'filter="url(#sh)"><rect x="-2.5" y="-13" width="5" height="26" fill="#e9d6a6" '
                          f'stroke="{DK}"/></g>' + ic(ship(1, "#9fc06a"), CX - 142, CY + 92, 38)
                          + ic(ship(0, "#d86a4c"), CX + 100, CY + 96, 36))
    for i in range(21):
        LAYERS[f"hand_{i}"] = needle(la(i * 5 - 40, -40, 60), "#d9b45c")
    # gold: ten cells, emptying toward the right
    s = ""
    for i in range(10):
        a0, a1 = la(i * 10, 100, 0) + 1, la(i * 10 + 10, 100, 0) - 1
        s += wedge(CX, CY, 103, 123, a0, a1, fill="#0f0906", stroke="#5b4a30", stroke_width=1)
        LAYERS[f"cell_{i}"] = wedge(CX, CY, 103, 123, a0, a1, fill="url(#gold)", stroke="#fff0b8", stroke_width=1)
        if i < 5:
            LAYERS[f"cell_thin_{i}"] = wedge(CX, CY, 103, 123, a0, a1, fill="#e07f2f", stroke="#fff0b8",
                                             stroke_width=1)
        if i < 3:
            LAYERS[f"cell_run_{i}"] = wedge(CX, CY, 103, 123, a0, a1, fill="#d23a26", stroke="#ffc9a8",
                                            stroke_width=1)
    s += tick(la(50, 100, 0), 88, 99, Z[1], 4) + tick(la(25, 100, 0), 88, 99, Z[3], 4)
    LAYERS["low_gold"] = s


def link(x, y, a=0, c="#b79a66"):
    return (f'<g transform="translate({x} {y}) rotate({a})"><rect x="-9" y="-4.5" width="18" height="9" rx="4.5" '
            f'fill="none" stroke="{DK}" stroke-width="5.5"/><rect x="-9" y="-4.5" width="18" height="9" rx="4.5" '
            f'fill="none" stroke="{c}" stroke-width="3"/></g>')


def mooring():
    chain = link(393, 229, 14) + link(410, 233, 14)
    red = "#c4553a"
    vault = '<rect x="424" y="196" width="80" height="66" rx="3" fill="#1c120b" stroke="url(#rim)" stroke-width="2.5"/>'
    three = ((431, 238), (465, 238), (448, 221))
    LAYERS["moor_vault"] = chain + vault + "".join(ingot(x, y, 32, 15) for x, y in three)
    LAYERS["moor_vault_run"] = (link(393, 229, 14, red) + link(410, 233, 14, red) + vault
                                + ingot(431, 238, 32, 15, "#e07f2f") + ingot(465, 238, 32, 15, "#160d07")
                                + ingot(448, 221, 32, 15, "#160d07"))
    LAYERS["moor_chain"] = chain
    LAYERS["moor_broken"] = (link(391, 229, -14, red) + link(413, 238, 48, red) + '<path d="M399 214l3 7M407 215l-1 '
                             '7M412 222l-5 3" stroke="#ffb27a" stroke-width="2.2"/>')
    LAYERS["moor_rod"] = (f'<path d="M384 221L424 233" stroke="{DK}" stroke-width="11"/><path d="M384 221L424 233" '
                          f'stroke="#b79a66" stroke-width="7"/><path d="M384 219.500L424 231.500" stroke="#e6cf9c" '
                          f'stroke-width="1.5"/>')
    s = '<rect x="424" y="196" width="80" height="60" rx="3" fill="#1c120b" stroke="url(#rim)" stroke-width="2.5"/>'
    for i in range(6):
        s += (f'<rect x="427" y="{199+i*9}" width="74" height="8" fill="#6b5a45" stroke="#15100b"/><path '
              f'd="M427 {200+i*9}h74" stroke="#a8936f" stroke-width="1"/>')
    LAYERS["moor_closed"] = s + ic("lock", 448, 210, 34)
    pos = [(9.5, 20), (-9.5, 20), (-28.5, 20), (0, 10), (-19, 10)]
    for n in range(6):
        LAYERS[f"ingots_{n}"] = "".join(ingot(466 + dx, 250 + dy, 18, 9, "url(#gold)" if n >= 3 else "#e07f2f") if i < n
                                        else ingot(466 + dx, 250 + dy, 18, 9, "#1c120b")
                                        for i, (dx, dy) in enumerate(pos))


def bank():
    x, y, c = 14, 182, "url(#copper)"
    for n in range(7):
        crisis = n == 6
        s = ""
        if crisis:
            s += f'<ellipse cx="{x+52}" cy="{y+48}" rx="66" ry="54" fill="url(#ember)"/>'
        tilt = 'transform="rotate(7 66 215)"' if crisis else ""
        s += (f'<g filter="url(#sh)" stroke="{DK}" stroke-width="1.4"><g {tilt}><path d="M{x} {y+28}L{x+52} {y}L{x+104} '
              f'{y+28}Z" fill="{c}"/><circle cx="{x+52}" cy="{y+17}" r="6" fill="{DK}"/><rect x="{x+3}" y="{y+28}" '
              f'width="98" height="8" fill="{c}"/></g>')
        for i in range(5):
            cx = x + 9 + i * 19.5
            if crisis:
                s += f'<path d="M{cx} {y+74}v-{8+(i*7)%11}l5 4 5-6v{10+(i*7)%9}z" fill="#a4472f"/>'
                if i % 2:
                    s += (f'<path d="M{cx+1} {y+42}h9v{6+i}l-5 4-4-5z" fill="#a4472f" transform="rotate({8+i*3} {cx} '
                          f'{y+45})"/>')
            elif i >= 5 - n:
                s += (f'<rect x="{cx}" y="{y+36}" width="10" height="38" fill="#a4472f"/><path d="M{cx+9} {y+42}l-6 7 5 '
                      f'5-7 9" fill="none" stroke="#120805" stroke-width="2"/>')
            else:
                s += f'<rect x="{cx}" y="{y+36}" width="10" height="38" fill="{c}"/>'
        LAYERS[f"bank_{n}"] = s + f'<rect x="{x}" y="{y+74}" width="104" height="8" fill="{c}"/></g>'


def small_parts():
    x, y = 65, 60
    LAYERS["rate_plate"] = (f'<circle cx="{x}" cy="{y+3}" r="43" fill="#000" opacity=".4"/><circle cx="{x}" cy="{y}" '
                            f'r="42" fill="url(#rim)" stroke="#120b07"/><circle cx="{x}" cy="{y}" r="37" '
                            f'fill="url(#face)" stroke="#0d0805" stroke-width="1.5"/>')
    I["ship"] = ship(0, "#d86a4c")
    for k in ("print", "oldnote", "helmet", "bread", "easy", "tight", "ship"):
        LAYERS[f"cause_{k}"] = (f'<circle cx="24" cy="24" r="21" fill="#1c120b" stroke="#7d6540" stroke-width="1.5"/>'
                                + ic(k, 9, 9, 30))
    for k, c in (("up", "#cf4a30"), ("down", "#8fae62")):
        LAYERS[f"bead_{k}"] = (f'<circle cx="8" cy="8" r="4.6" fill="{c}" stroke="#120b07" stroke-width="1.3"/><circle '
                               f'cx="6.7" cy="6.6" r="1.3" fill="#fff" opacity=".45"/>')
    for k in ("tight", "neutral", "easy", "print", "snow", "newcur", "dev", "shield", "float", "close", "buoy",
              "lock"):
        LAYERS[f"icon_{k}"] = ic(k, 0, 0, 48)
    LAYERS["rail"] = ('<path d="M20 20H52" stroke="#0d0805" stroke-width="9"/><path d="M20 20H52" stroke="#8a7146" '
                      'stroke-width="3"/>')




SHOT = """
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:530,height:318},deviceScaleFactor:2});
await p.goto('file://'+process.argv[2]);const n=JSON.parse(require('fs').readFileSync(process.argv[3]));
for(const k of n){await p.evaluate(k=>{document.querySelectorAll('.l').forEach(e=>e.style.display=e.id===k?'':'none')},k);
await p.screenshot({path:process.argv[4]+'/'+k+'.png',omitBackground:true})}await b.close()})()
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--look", choices=("vanilla", "war_room"), default="vanilla")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--png", help="also keep the cropped layers as PNG in this folder")
    a = ap.parse_args()
    from PIL import Image
    dial(); plaque(); lower(); mooring(); bank(); small_parts()
    svgs = "".join(f'<svg class="l" id="{k}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                   f'style="position:absolute;left:0;top:0;display:none">{v}</svg>' for k, v in LAYERS.items())
    html = f"<!doctype html><body style='margin:0;background:transparent'>{defs}{svgs}"
    if a.look == "war_room":
        html = re.sub("|".join(WAR), lambda m: WAR[m.group(0)], html)
    os.makedirs(a.out, exist_ok=True)
    if a.png:
        os.makedirs(a.png, exist_ok=True)
    placed = {}
    with tempfile.TemporaryDirectory() as t:
        with open(f"{t}/p.html", "w") as f:
            f.write(html)
        with open(f"{t}/n.json", "w") as f:
            json.dump(list(LAYERS), f)
        with open(f"{t}/s.js", "w") as f:
            f.write(SHOT)
        subprocess.run(["node", f"{t}/s.js", f"{t}/p.html", f"{t}/n.json", t], check=True)
        for k in LAYERS:
            im = Image.open(f"{t}/{k}.png").convert("RGBA")
            if k.startswith("icon_"):
                box = (0, 0, 96, 96)
            else:
                x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
                # even edges, and sides in multiples of 4 as DXT5 wants
                x0, y0 = x0 // 4 * 4, y0 // 4 * 4
                box = (x0, y0, x0 + -(-(x1 - x0) // 4) * 4, y0 + -(-(y1 - y0) // 4) * 4)
            im = im.crop(box)
            placed[k] = [box[0] // 2, box[1] // 2, im.width // 2, im.height // 2]
            if k == "alarm":		# a soft glow needs no detail
                im = im.resize((im.width // 4 * 2 // 4 * 4, im.height // 4 * 2 // 4 * 4))
            im.save(os.path.join(a.out, k + ".dds"), pixel_format="DXT5")
            if a.png:
                im.save(os.path.join(a.png, k + ".png"))
    if a.look == "vanilla":
        with open(os.path.join(HERE, "layers.json"), "w") as f:
            json.dump(placed, f, indent=0, sort_keys=True)
            f.write("\n")
    print(f"{len(LAYERS)} layers, {sum(os.path.getsize(os.path.join(a.out, k + '.dds')) for k in LAYERS) // 1024} KB")


if __name__ == "__main__":
    main()
