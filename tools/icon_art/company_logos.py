"""Company logos: one enamel badge per company type (256x256), drawn from company_logos.tsv.

  python3 company_logos.py --add              add a row for every company type that has none (then edit the row to taste)
  python3 company_logos.py <game-icons> [key ...]   draw all badges, or only the named ones, and point the icon lines at them

A row whose company is not in the mod yet is drawn all the same, for firms still on another branch.
The tsv columns are COLUMNS below: emblem, outline, engraving under the enamel, two colours, metal, lettering, what surrounds the badge,
the kind of nameplate and what sits on top. A generic company has an empty name.
The badges are the mod's own designs. A company may show a real logo instead: point its icon line at a file in company_icons, the game's or ours.
"""
import csv,glob,hashlib,os,re,subprocess,sys
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import glyph_icons as G
import sources
from to_dds import save

HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
TABLE=f'{HERE}/company_logos.tsv'; OUT='gfx/interface/icons/company_icons/cwp/'
COLUMNS='key name glyph shape pattern field second metal font ornament plate crest'.split()
N=1024                                                # drawn at 4x
METAL={'gold':((250,222,150),(150,106,44)),'silver':((236,238,240),(122,128,136)),'bronze':((230,172,120),(108,60,32))}
SHAPES=['round','shield','gear','hexagon','oval','diamond','square','banner','octagon']
ORNAMENTS=['wings','laurel','wheat','cog','rays','rope','bolts','pins','picks']; PLATES=['ribbon','arch','plaque','arrow']; CRESTS=['star','gem','pearls','']
PATTERNS=['plain','ring','stripe','split','rays']
FIELDS=[('#7c1f1f','#c9a35a'),('#1f3f6e','#c9d4de'),('#1f5a40','#d8c58a'),('#2b2b30','#b8803a'),('#8a4b16','#ecd9a8'),('#1c5a66','#dfe3d2'),('#4d2a5c','#d9b8d0'),('#5b6a24','#e6dba6'),('#3b4a57','#d98a3c'),('#8c2f4b','#ead0c0')]
FONTS={'sans':'Inter Display:bold','serif':'Caladea:bold','plain':'Carlito:bold'}
# default glyph for a company whose table row does not exist yet: by its first building type
GLYPHS=dict(l.split() for l in '''wheat_farm wheat
rye_farm wheat
maize_farm corn
rice_farm bowl-of-rice
millet_farm grain-bundle
livestock_ranch bull-horns
fishing_wharf fishing-boat
coffee_plantation coffee-beans
tea_plantation teapot-leaves
tobacco_plantation cigar
sugar_plantation sugar-cane
banana_plantation banana-bunch
cotton_plantation cotton-flower
vineyard grapes
logging_camp circular-sawblade
paper_manufactories papers
coal_mine coal-wagon
iron_mine war-pick
ferroalloy_mine war-pick
copper_mine mine-wagon
lead_mine mine-wagon
bauxite_mine mine-truck
sulfur_mine minerals
gold_mine gold-stack
uranium_mine nuclear
rare_earth_elements_mine crystal-cluster
lithium_mine battery-pack
oil_rig oil-rig
oil_platform oil-rig
natural_gas_well flame
oil_refineries oil-drum
plastic_refineries plastic-duck
biofuel_refineries fuel-tank
chemical_plants round-bottom-flask
explosives_industry dynamite
synthetics_plant molecule
pharmaceutical_industry medicine-pills
steelworks melting-metal
aluminum_refinery metal-bar
cement_plants brick-wall
glassworks wine-glass
tool_manufactories gears
consumer_electronics_manufactories tv
electronic_components_manufactories light-bulb
semiconductor_fabs processor
computer_manufactories server-rack
telecommunications rotary-phone
automobile_manufactories steering-wheel
motor_industry gears
aircraft_manufactories jet-fighter
shipyard ship-bow
small_arms_manufactories lee-enfield
munitions_plants artillery-shell
tank_factory tank
food_industry opened-food-can
beverage_industries beer-bottle
textile_manufactories sewing-machine
furniture_manufactories wooden-chair
banks bank
skyscraper modern-city
media_industry film-projector
hotels bed-lamp
railway steam-locomotive
airport commercial-airplane
combustion_plant electric
hydroelectric_power_plant dam
nuclear_power_plant nuclear-plant
construction_sector crane'''.split('\n'))

# what surrounds the badge of a new row, by its emblem
SURROUND={g:l.split()[0] for l in '''wings jet-fighter commercial-airplane plane-wing helicopter rocket own/armed_drone speedometer full-motorcycle-helmet scooter bus
wheat wheat bowl-of-rice bull-horns grain-bundle flour beer-stein beer-bottle opened-food-can milk-carton cheese-wedge butter steak rooster hamburger farm-tractor brandy-bottle banana-bunch cigarette cigar soda-bottle
laurel coffee-beans cotton-flower bank two-coins coins-pile cash abacus film-projector musical-notes old-microphone bed-lamp ample-dress shirt trousers t-shirt clothes rolled-cloth sewing-machine spinning-wheel wooden-chair wine-glass soap medicine-pills medicines pill syringe vial dna1 dna2 microscope soccer-ball running-shoe chelsea-boot shopping-cart shopping-bag circular-sawblade water-drop
cog gears melting-metal foundry-bucket metal-bar i-beam anvil-impact lorc/anvil 3d-hammer gear-hammer factory brick-wall brick-pile lead-pipe steam-locomotive truck spark-plug car-wheel car-door gear-stick tire-tracks tire-iron-cross tank field-gun artillery-shell ak47 lee-enfield uzi revolver pistol-gun washing-machine pocket-watch battery-pack battery-pack-alt car-battery block-house
rays oil-rig oil-pump oil-drum barrel jerrycan fuel-tank gas-pump flame light-bulb desk-lamp gas-stove nuclear nuclear-plant reactor wind-turbine snowflake-2 round-bottom-flask bubbling-flask erlenmeyer test-tubes chemical-tank molecule plastic-duck tv radio-tower radar-dish
rope ship-bow cargo-ship fishing-boat iceberg
bolts electric power-lightning power-generator dam turbine plug laser-precision satellite-communication
pins processor microchip cpu circuitry server-rack pc laptop keyboard smartphone vibrating-smartphone phone wifi-router gamepad magnifying-glass compact-disc
picks war-pick mine-truck mine-wagon coal-wagon coal-pile miner mining minerals gold-stack gold-bar gold-nuggets'''.split('\n') for g in l.split()[1:]}

def rgb(h): return np.float32([int(h[i:i+2],16) for i in (1,3,5)])
def picture(draw):
    im=Image.new('L',(N,N)); draw(ImageDraw.Draw(im)); return np.asarray(im).astype(np.float32)/255
def ngon(n,r,turn=0,cx=N/2,cy=N/2): return [(cx+r*np.sin(2*np.pi*(i/n)+turn),cy-r*np.cos(2*np.pi*(i/n)+turn)) for i in range(n)]
def shape_mask(shape):
    c=N/2; r=N*.455
    if shape=='round': return picture(lambda d:d.ellipse((c-r,c-r,c+r,c+r),fill=255))
    if shape=='oval': return picture(lambda d:d.ellipse((c-N*.48,c-N*.37,c+N*.48,c+N*.37),fill=255))
    if shape=='hexagon': return soften(picture(lambda d:d.polygon(ngon(6,N*.49),fill=255)),18)
    if shape=='octagon': return soften(picture(lambda d:d.polygon(ngon(8,N*.49,np.pi/8),fill=255)),14)
    if shape=='diamond': return soften(picture(lambda d:d.polygon(ngon(4,N*.485),fill=255)),16)
    if shape=='square': return picture(lambda d:d.rounded_rectangle((c-N*.42,c-N*.42,c+N*.42,c+N*.42),N*.11,fill=255))
    if shape=='gear':
        teeth=[(c+(r*(1.03 if (i//2)%2 else .93))*np.sin(2*np.pi*i/48),c-(r*(1.03 if (i//2)%2 else .93))*np.cos(2*np.pi*i/48)) for i in range(48)]
        return soften(picture(lambda d:d.polygon(teeth,fill=255)),6)
    if shape=='banner': return soften(picture(lambda d:d.polygon([(c-N*.40,N*.05),(c+N*.40,N*.05),(c+N*.40,N*.95),(c,N*.84),(c-N*.40,N*.95)],fill=255)),14)
    t=np.linspace(0,1,40); side=[(c+N*.41*(1-u**2.6),N*(.42+.53*u)) for u in t]          # shield
    pts=[(c-N*.41,N*.07),(c+N*.41,N*.07)]+side+[(2*c-x,y) for x,y in side[::-1]]
    return soften(picture(lambda d:d.polygon(pts,fill=255)),14)
def soften(m,k): return np.clip((cv2.GaussianBlur(m,(0,0),k)-.5)*k*1.2+.5,0,1)          # rounds the corners
def inset(m,px): return np.clip(cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)-px+.5,0,1)
def metal_fill(name):
    a,b=(np.float32(c) for c in METAL[name]); y,x=np.mgrid[0:N,0:N].astype(np.float32)/N
    t=np.clip(.75*y+.35*x-.05+.10*np.sin((x+y)*9),0,1)[...,None]; return a*(1-t)+b*t
def relief(m,width,strength):
    "light from the upper left on a raised shape"
    h=cv2.GaussianBlur(m,(0,0),width); return np.clip((cv2.Sobel(h,cv2.CV_32F,0,1)+.6*cv2.Sobel(h,cv2.CV_32F,1,0))*strength,-.5,.5)[...,None]
def over(base,colour,m): return base*(1-m[...,None])+colour*m[...,None]
def raise_metal(img,m,name,width=5,strength=3.2,shadow=.55):
    s=np.roll(cv2.GaussianBlur(m,(0,0),9),(10,6),(0,1)); img=img*(1-shadow*np.clip(s,0,1)*(1-m))[...,None]
    e=relief(m,width,strength); return over(img,np.clip(metal_fill(name)*(1+e)+np.maximum(e,0)*50,0,255),m)
GY,GX=(np.mgrid[0:N,0:N].astype(np.float32)-N/2)/N; GR,GA=np.hypot(GX,GY),np.arctan2(GX,-GY)          # position, distance and angle from the middle
def engraving(kind):
    "engine-turned lines under the enamel, -1 to 1"
    if kind=='ring': return np.sin(GR*150+1.6*np.sin(GA*18))
    if kind=='rays': return np.sign(np.sin(GA*14))*.75+.35*np.sin(GR*120)
    if kind=='stripe': return np.sin((GX+GY)*110)*.5+np.sign(np.sin((GX+GY)*13.5+.8))*.6
    if kind=='split': return np.sin(GA*72+GR*30)*.6
    return np.sin(GA*44+7*np.sin(GR*24))*.8                                                          # plain: woven rosette
def leaf(d,x,y,angle,long,wide):
    t=np.linspace(0,np.pi,9); side=np.sin(t)**.8*wide; along=np.linspace(0,long,9); pts=list(zip(along,side))+list(zip(along[::-1],-side[::-1])); c,s=np.cos(angle),np.sin(angle)
    d.polygon([(x+u*c-v*s,y+u*s+v*c) for u,v in pts],fill=255)
def both_sides(draw):
    m=picture(draw); return np.maximum(m,m[:,::-1])
def wreath(grain):
    "two branches from the bottom to the upper sides: laurel leaves, or ears of wheat"
    def draw(d):
        c=N/2; r=N*.425; n=11 if grain else 10; first,last=.10,(2.62 if grain else 2.45)
        d.arc((c-r,c-r,c+r,c+r),90,90+int(np.degrees(last)),fill=255,width=12)
        for i in range(n):
            a=np.pi+first+(last-first)*(i+.5)/n; x,y=c+r*np.sin(a),c-r*np.cos(a); forward=a                  # direction of travel, as an angle for cos/sin
            for side in (-1,1): leaf(d,x,y,forward+side*(.42 if grain else .62),N*(.088 if grain else .098),N*(.021 if grain else .024))
            if grain and i>n-5: d.line((x,y,x+N*.10*np.cos(forward-.75),y+N*.10*np.sin(forward-.75)),fill=255,width=5)
        a=np.pi+last; leaf(d,c+r*np.sin(a),c-r*np.cos(a),a,N*.09,N*.022)
    return both_sides(draw)
def wings():
    "straight feathers in steps, as on aviators' badges and radiator caps"
    def draw(d):
        for i in range(6):
            y=N*(.285+.062*i); x1=N*(.985-.040*i-.012*i*i); h=N*.050; xs=np.linspace(N*.5,x1,14); lift=lambda x:-N*.13*((x-N*.5)/(N*.5))**2
            top=[(x,y+lift(x)) for x in xs]; low=[(x,y+h+lift(x)) for x in xs[:-1]]; tip=[(x1+N*.012,y+h*.45+lift(x1)),(x1-N*.012,y+h*.95+lift(x1))]
            d.polygon(top+tip+low[::-1],fill=255)
    return both_sides(draw)
def star(n,outer,inner,cx,cy): return [(cx+(outer if i%2==0 else inner)*np.sin(np.pi*i/n),cy-(outer if i%2==0 else inner)*np.cos(np.pi*i/n)) for i in range(2*n)]
def ornament_mask(kind):
    c=N/2
    if kind=='wings': return wings()
    if kind in('laurel','wheat'): return wreath(kind=='wheat')
    if kind=='cog': return soften(((GR<.445)|((GR<.492)&(np.sin(GA*18)>-.1))).astype(np.float32),5)
    if kind=='rays': return picture(lambda d:[d.polygon(star(16,N*.495,N*.36,c,c),fill=255),d.polygon([(c+(x-c)*np.cos(np.pi/16)-(y-c)*np.sin(np.pi/16),c+(x-c)*np.sin(np.pi/16)+(y-c)*np.cos(np.pi/16)) for x,y in star(16,N*.44,N*.36,c,c)],fill=255)])
    if kind=='rope': return np.clip((.045-abs(GR-.445)+.007*np.sin(GA*44))*220,0,1)*np.clip((abs(np.sin(GA*22+(GR-.445)*36))-.16)*9,0,1)
    if kind=='bolts':
        zig=np.float32([(-.024,-.27),(.040,-.27),(.012,-.385),(.052,-.385),(-.022,-.515),(-.002,-.415),(-.040,-.415)])
        def draw(d):
            for a in np.radians((45,90,135,-45,-90,-135)): d.polygon([(c+N*(x*np.cos(a)-y*np.sin(a)),c+N*(x*np.sin(a)+y*np.cos(a))) for x,y in zig*(1,.97)],fill=255)
        return picture(draw)
    if kind=='pins':
        def draw(d):
            for i in range(6):
                u=N*(.215+.114*i); w=N*.022
                for box in ((u-w,N*.015,u+w,N*.985),(N*.015,u-w,N*.985,u+w)): d.rounded_rectangle(box,N*.014,fill=255)
        return picture(draw)
    if kind=='picks':
        def draw(d):
            for s in (-1,1):
                a=s*np.pi/4; turn=lambda x,y:(c+N*(x*np.cos(a)-y*np.sin(a)),c+N*(x*np.sin(a)+y*np.cos(a)))
                d.polygon([turn(*q) for q in ((-.026,-.44),(.026,-.44),(.032,.60),(-.032,.60))],fill=255)
                d.polygon([turn(*q) for q in ((-.135,-.545),(.10,-.545),(.17,-.485),(.10,-.425),(-.135,-.425))],fill=255)
        return picture(draw)
    return np.zeros((N,N),np.float32)
def shrink(m,k,dy=0):
    n=round(N*k); s=cv2.resize(m,(n,n),interpolation=cv2.INTER_AREA); o=np.zeros((N,N),np.float32); p=(N-n)//2; y=p+round(N*dy); a=max(0,-y); b=min(n,N-y); o[y+a:y+b,p:p+n]=s[a:b]; return o
def bend(m,rise):
    "arch a horizontal strip: the ends drop by `rise` pixels"
    y,x=np.mgrid[0:N,0:N].astype(np.float32); return cv2.remap(m,x,y-rise*((x-N/2)/(N/2))**2,cv2.INTER_LINEAR)
def script(text):
    "font for names outside the Latin and Cyrillic alphabets"
    if re.search('[\u0600-\u06ff]',text): return 'DejaVu Sans:bold'
    if re.search('[\u3000-\u9fff\uac00-\ud7af]',text): return 'WenQuanYi Zen Hei'
def font(kind,size,text=''):
    want=script(text) or ('Inter Display:bold' if re.search('[\u0400-\u04ff]',text) else FONTS[kind])
    f,family=subprocess.run(['fc-match','-f','%{file}|%{family}',want],capture_output=True,text=True).stdout.split('|')
    if want.split(':')[0] not in family: raise SystemExit(f'font {want} is not installed')
    return ImageFont.truetype(f,size)
def text_mask(text,kind,width,height,y):
    cap=text if script(text) else 'H'; f=font(kind,200,text); l,t,r,b=f.getbbox(text); k=min(width/(r-l),height*(1.25 if script(text) else 1)/(f.getbbox(cap)[3]-f.getbbox(cap)[1]),height*1.25/(b-t)); f=font(kind,int(200*k),text)
    return picture(lambda d:d.text((N/2,y),text,font=f,fill=255,anchor='mm',stroke_width=3 if script(text)=='WenQuanYi Zen Hei' else 0))
def glyph_mask(name,icons,box,cy):
    m=G.mask(G.find(icons,name),N); ys,xs=np.where(m>.3); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=min(box*1.18/m.shape[1],box/m.shape[0])
    m=cv2.resize(m,(round(m.shape[1]*k),round(m.shape[0]*k)),interpolation=cv2.INTER_AREA); o=np.zeros((N,N),np.float32)
    y=round(cy-m.shape[0]/2); x=(N-m.shape[1])//2; o[y:y+m.shape[0],x:x+m.shape[1]]=m; return o
def glossy(colour,mask,strength=1):
    "enamel: lighter above, a soft reflection, dark where it meets the metal"
    y,x=GY+.5,GX+.5; e=np.broadcast_to(colour,(N,N,3))*(1.25-.55*y)[...,None]+34*strength*np.exp(-(((x-.36)/.30)**2+((y-.27)/.15)**2))[...,None]
    edge=np.clip(cv2.GaussianBlur(1-mask,(0,0),12)*1.1,0,.7); return e*(1-edge)[...,None]
def beads(outline,count,size):
    "metal beads at even steps along a contour"
    line=max(cv2.findContours((outline>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float); step=np.r_[0,np.cumsum(np.hypot(*np.diff(line,axis=0).T))]
    at=[line[np.searchsorted(step,step[-1]*i/count)] for i in range(count)]; return picture(lambda d:[d.ellipse((x-size,y-size,x+size,y+size),fill=255) for x,y in at])
def nameplate(img,row,cy,h):
    "ribbon with folded tails, arched band, plaque with rivets, or arrow-ended band; returns picture and outline"
    kind,metal,field=row['plate'],row['metal'],rgb(row['field']); c=N/2; wide=.97 if kind!='ribbon' else .84; x0,x1=N*(1-wide)/2,N*(1+wide)/2; y0,y1=cy-h/2,cy+h/2
    rise={'arch':N*.055,'ribbon':N*.035}.get(kind,0); curved=(lambda m:bend(m,rise)) if rise else (lambda m:m)
    if kind=='arrow': body=picture(lambda d:d.polygon([(x0+N*.045,y0),(x1-N*.045,y0),(x1,cy),(x1-N*.045,y1),(x0+N*.045,y1),(x0,cy)],fill=255))
    else: body=curved(picture(lambda d:d.rounded_rectangle((x0,y0,x1,y1),N*(.012 if kind=='ribbon' else .025),fill=255)))
    outer=body.copy()
    if kind=='ribbon':
        drop=N*.075; tail=both_sides(lambda d:d.polygon([(x1-N*.11,y0+drop),(N*.995,y0+drop),(N*.955,cy+drop),(N*.995,y1+drop),(x1-N*.11,y1+drop)],fill=255)); tail=bend(tail,N*.02)
        img=raise_metal(img,tail,metal,6,3); img=over(img,np.broadcast_to(field*.62,(N,N,3)),inset(tail,11)); fold=both_sides(lambda d:d.polygon([(x1-N*.11,y1+N*.01),(x1,y1+N*.028),(x1-N*.11,y1+N*.075)],fill=255)); img=over(img,metal_fill(metal)*.32,fold); outer=np.maximum(outer,tail)
    img=raise_metal(img,body,metal,6,3); face=inset(body,12); engraved=row['font']=='plain' and kind!='ribbon'
    text=curved(text_mask(row['name'],row['font'],(x1-x0)*(.84 if kind in('plaque','arrow') else .90),h*.60,cy))
    if engraved: img=over(img,np.broadcast_to(field*.22,(N,N,3)),np.clip(inset(body,16)-inset(body,22),0,1)*.8); img=over(img,np.broadcast_to(field*.28+np.float32([8,7,6]),(N,N,3)),text)
    else: img=over(img,glossy(field*.40+np.float32([10,9,8]),face,.5),face); img=raise_metal(img,text,metal,2.5,2.2,.4)
    if kind=='plaque': img=raise_metal(img,picture(lambda d:[d.ellipse((x-11,cy-11,x+11,cy+11),fill=255) for x in (x0+N*.034,x1-N*.034)]),metal,4,3)
    return img,outer
def badge(row,icons):
    metal,field,second=row['metal'],rgb(row['field']),rgb(row['second']); ornament=row['ornament']; name=row['name']; shape=row['shape']; dy=-.015 if name else 0
    size={'wings':.70,'picks':.76,'pins':.86}.get(ornament,.79 if ornament else .97)
    if shape in('diamond','oval') and ornament!='wings': size=min(size+.06,.97)
    img=np.zeros((N,N,3),np.float32); outer=np.zeros((N,N),np.float32)
    if ornament:
        o=ornament_mask(ornament); other='bronze' if metal=='gold' and ornament in('cog','picks','rope') else metal
        img=raise_metal(img,o,other,7,3,0); outer=np.maximum(outer,o)
        if ornament=='wings': q=inset(o,12); img=over(img,glossy(field*.85+np.float32([14,14,16]),q,.3),q*(abs(GX)<.40))                  # enamel in the feathers and the leaves
        if ornament=='laurel': q=inset(o,10); img=over(img,glossy(np.float32([38,92,58]),q,.3)*1.15,q)
        if ornament=='cog': q=np.clip((.012-abs(GR-.425))*300,0,1); img=img*(1-.55*q)[...,None]
    body=shrink(shape_mask(shape),size,dy); img=raise_metal(img,body,metal,9,2.6,.6); outer=np.maximum(outer,body)
    band=inset(body,20); inner=inset(body,62); colour=second if second@np.float32([.3,.59,.11])<175 else field*.45                    # outer enamel band, then a metal line, then the field
    img=over(img,glossy(colour,band,.4),band); img=raise_metal(img,beads(inset(body,40),44,9),metal,4,3,.4); img=raise_metal(img,inset(body,56),metal,5,3,.4)
    enamel=field+(second-field)*(.30 if field.mean()<95 else .12)*(row['pattern']=='split')*(GX>0)[...,None] if row['pattern']=='split' else np.broadcast_to(field,(N,N,3))
    img=over(img,glossy(enamel*(1.08+.15*engraving(row['pattern']))[...,None],inner),inner)
    tight=shape in('diamond','hexagon'); box=N*size*(.47 if name else .60)*(.88 if shape in('oval','diamond') else 1); cy=N*(.5+dy)-(N*size*(.105 if not tight else .10) if name else N*size*(.04 if shape in('shield','banner') else 0))
    g=glyph_mask(row['glyph'],icons,box,cy); halo=np.clip(cv2.GaussianBlur(cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))),(0,0),3)*1.2,0,1); img=over(img,field*.20,halo*.85*(inner>.5))
    img=raise_metal(img,g,metal,5,3.4)
    if row['crest']:
        top=np.where(body[:,N//2]>.5)[0][0]; r=N*.062; y=max(top+N*.018,r*1.35)
        if row['crest']=='star': m=picture(lambda d:d.polygon(star(5,r*1.5,r*.62,N/2,y+N*.004),fill=255)); img=raise_metal(img,m,metal,5,3.4,.8); img=over(img,glossy(second if second.mean()<170 else np.float32([170,34,30]),inset(m,11),0)*1.25,inset(m,11)); outer=np.maximum(outer,m)
        elif row['crest']=='gem':
            m=picture(lambda d:d.ellipse((N/2-r,y-r,N/2+r,y+r),fill=255)); q=inset(m,13); shine=np.exp(-(((GX+.5)*N-N/2+r*.3)**2+((GY+.5)*N-y+r*.35)**2)/(2*(r*.25)**2))[...,None]
            img=raise_metal(img,m,metal,5,3.4,.8); img=over(img,np.clip(field*1.25+30+170*shine,0,255),q); outer=np.maximum(outer,m)
        else: m=picture(lambda d:[d.ellipse((N/2+x-s,y+u-s,N/2+x+s,y+u+s),fill=255) for x,u,s in ((-r*1.35,r*.25,r*.52),(0,-r*.2,r*.78),(r*1.35,r*.25,r*.52))]); img=raise_metal(img,m,metal,6,3.4,.8); outer=np.maximum(outer,m)
    if name:
        img,plate=nameplate(img,row,N*(.755 if not tight else .735)-(N*.02 if shape=='oval' else 0)+N*dy,N*.158); outer=np.maximum(outer,plate)
    shadow=np.roll(cv2.GaussianBlur(outer,(0,0),14),10,0)*.6; al=outer+shadow*(1-outer); img=img*outer[...,None]              # premultiplied
    out=cv2.resize(np.dstack([img,al*255]),(256,256),interpolation=cv2.INTER_AREA); out[...,:3]/=np.maximum(out[...,3:]/255,1e-3)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')

def company_types():
    "key -> (file, building types)"
    d={}
    for f in sorted(glob.glob(f'{ROOT}/common/company_types/*.txt')):
        for m in re.finditer(r'^(company_\w+)\s*=\s*\{(.*?)^\}',open(f,encoding='utf-8-sig',newline='').read(),re.M|re.S):
            b=re.search(r'building_types\s*=\s*\{(.*?)\}',m[2],re.S); d[m[1]]=(f,re.findall(r'building_(\w+)',re.sub('#.*','',b[1])) if b else [])
    return d
def table():
    if not os.path.exists(TABLE): return {}
    return {r['key']:r for r in csv.DictReader(open(TABLE,encoding='utf-8'),delimiter='\t')}
def write(rows):
    with open(TABLE,'w',encoding='utf-8',newline='') as o: w=csv.DictWriter(o,COLUMNS,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows.values())
def default_row(key,buildings):
    h=hashlib.md5(key.encode()).digest(); field,second=FIELDS[h[0]%len(FIELDS)]; generic=key.startswith('company_cwp_basic_'); names={}
    for f in glob.glob(f'{ROOT}/localization/english/**/*.yml',recursive=True): names.update(re.findall(r'^\s*('+key+r'):\d*\s+"(.*)"',open(f,encoding='utf-8-sig').read(),re.M))
    name='' if generic else re.sub(r'\b(company|corporation|co|inc|ltd|limited|works|group|the)\b\.?','',names.get(key,key[8:].replace('cwp_','').replace('_',' ')),flags=re.I); name=' '.join(name.split()).upper()
    glyph=next((GLYPHS[b] for b in buildings if b in GLYPHS),'factory'); plate='' if generic else ['arch','plaque','ribbon','arrow'][h[5]%(4 if len(name)<10 else 2)]
    return dict(key=key,name=name,glyph=glyph,ornament=SURROUND.get(glyph,''),plate=plate,crest='' if generic else CRESTS[h[6]%4],shape=SHAPES[h[1]%len(SHAPES)],pattern=PATTERNS[h[2]%len(PATTERNS)],field=field,second=second,metal=list(METAL)[h[3]%3],font=list(FONTS)[h[4]%3])
def point_icon(key,path,icon=None):
    "set the icon line of an object; keeps BOM and line endings"
    icon=icon or f'{OUT}{key}.dds'
    with open(path,encoding='utf-8',newline='') as f: t=f.read()
    new,n=re.subn(r'(^\ufeff?(?:\w+:)?'+key+r'\s*=\s*\{(?:(?!^\}|^\S).)*?^\s+icon\s*=\s*)"[^"]*"',lambda m:f'{m[1]}"{icon}"',t,count=1,flags=re.M|re.S)
    if not n: raise SystemExit(f'{key} has no icon line in {path}: add one with any path and run this again')
    if new!=t:
        with open(path,'w',encoding='utf-8',newline='') as f: f.write(new)
def job(a): row,icons=a; save(badge(row,icons),f'{ROOT}/{OUT}{row["key"]}.dds')
if __name__=='__main__':
    types,rows=company_types(),table()
    if sys.argv[1:]==['--add']:
        new=[k for k in types if k not in rows]; rows.update({k:default_row(k,types[k][1]) for k in new}); write(rows); print(len(new),'rows added:',*new)
    else:
        from concurrent.futures import ProcessPoolExecutor
        real={l.split('\t')[0] for l in open(f'{HERE}/real_logos.tsv',encoding='utf-8')}            # these firms show their real logo: real_logos.py
        icons,keys=sys.argv[1],sys.argv[2:] or [k for k in rows if k not in real]; os.makedirs(f'{ROOT}/{OUT}',exist_ok=True)
        if real&set(keys): sys.exit('these firms have a real logo; take their row out of real_logos.tsv first: '+' '.join(sorted(real&set(keys))))
        with ProcessPoolExecutor() as p: list(p.map(job,[(rows[k],icons) for k in keys]))
        sources.replace([r for k in keys for r in sources.glyph_rows(f'{OUT}{k}.dds',rows[k]['glyph'],icons)],[f'{OUT}{k}.dds' for k in keys])
        for k in keys:
            if k in types: point_icon(k,types[k][0])
        print(len(keys),'badges drawn; no row yet:',*[k for k in types if k not in rows])
