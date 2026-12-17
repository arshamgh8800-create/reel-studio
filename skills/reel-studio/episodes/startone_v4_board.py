"""Storyboard of IT STARTS WITH ONE v4 (rule 5.10): one still per shot.  python3 startone_v4_board.py OUTDIR"""
import os, sys, math
os.environ['STYLE_E_VERT']='1'
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
sys.path[:0]=[R+'/scripts', R+'/episodes']
import numpy as np, cv2
from style_e import *
import startone_e as S, rig, kit_v4 as K
T=10.0
def A(key,x,feet,sc,flip=False,pose='idle',mood='idle',name=None,**kw):
    a=rig.Actor(key,x=x,feet=feet,sc=sc,flip=flip,name=name); a.idle_on=False
    a.key(-1,pose,mood=mood,dur=0.01,**kw); return a
def reach(a,side,tgt): a.reach(-1,99,side,tgt,ramp=0.3)
def at(a,j): return a.joint(T,j)
def ghost(fr,hx,hy,Rr,look,mouth=0.2,alpha=1.0,eyes=0.9,t=T):
    H_=Rr/K.GHOST_R; lean=0.10*H_
    cx=hx-lean; base=hy+H_-Rr
    dx,dy=look[0]-hx,look[1]-hy; d=math.hypot(dx,dy) or 1
    K.smoke_ghost(fr,t,cx,base,H_,lean=lean,eyes=eyes,mouth=mouth,alpha=alpha,glow=1.0,tail=-1.0,gaze=(dx/d,dy/d))
def party(b=10):
    fr=S.bg_party(T,b); S.smoke(fr,T,0.25,(120,100,130),0.25); return fr
def done(fr,z=1.0): return finish(fr,T,z,beat=False,grain=False)
P_={}
def two(hand=True):
    d=A('dee',285,1940,1.75,mood='idle:r',name='d'); o=A('ob',850,1940,1.75,flip=True,mood='idle:l',name='o')
    o.hold(-1,'r','cig',lit=True); return d,o
def p1():
    d,o=two(); reach(o,'r',(575,1340)); d.face(1,'idle:r')
    fr=party(); d.draw(fr,T); o.draw(fr,T); return done(fr)
def p2():
    d,o=two(); reach(o,'r',(590,1360)); d.face(1,'scared:l')
    fr=party(14); h=at(d,'head'); ghost(fr,h[0]-90,h[1]-400,150,h,mouth=0.1)
    d.draw(fr,T); o.draw(fr,T); return done(fr)
def p3():
    d=A('dee',225,1940,1.75,mood='scared:d',name='d'); o=A('ob',925,1940,1.75,flip=True,mood='idle:l',name='o'); o.hold(-1,'r','cig',lit=True); reach(o,'r',(700,1350)); reach(d,'r',(495,1350))
    fr=party(16); h=at(d,'head'); ghost(fr,h[0]+90,h[1]-450,200,h,mouth=0.75)
    d.draw(fr,T); o.draw(fr,T); return done(fr)
def p4():
    d=A('dee',470,2150,2.3,mood='determined',name='d'); d.hold(-1,'r','cig',lit=True); reach(d,'r','mouth')
    d.drag(9,11)
    fr=party(20); h=at(d,'head'); ghost(fr,h[0]+170,h[1]-460,170,h,mouth=0.15,eyes=0.55)
    d.draw(fr,T); return done(fr)
def p5():
    d=A('dee',500,2000,2.0,mood='tired',name='d'); d.lean(-1,14,0.01); d.key(1,None,tilt=14,dur=0.01)
    d.hold(-1,'r','cig',lit=True); reach(d,'l','mouth'); 
    fr=party(16); d.draw(fr,T); mx,my=at(d,'mouth')
    m=np.zeros((H,W),np.float32)
    for dx,dy,rr in ((-190,40,45),(-280,0,65),(-390,45,90),(-300,120,55)):
        cv2.circle(m,(int(mx+dx),int(my+dy)),rr,0.85,-1,cv2.LINE_AA)
    m=cv2.GaussianBlur(m,(0,0),14)[...,None]; fr[:]=fr*(1-m)+np.array([205,203,212],np.float32)*m
    for a0 in (155,180,205):
        c,sn=math.cos(math.radians(a0)),math.sin(math.radians(a0))
        cv2.line(fr,(int(mx+90*c),int(my+90*sn)-10),(int(mx+160*c),int(my+160*sn)-10),(245,245,245),9,cv2.LINE_AA)
    return done(fr)
def p6():
    d=A('dee',560,1960,1.9,mood='sleep',name='d'); d.lean(-1,-13,0.01); d.key(1,None,tilt=-18,ll=(-20,-8),rl=(16,6),dur=0.01)
    reach(d,'l','head'); d.hold(-1,'r','cig',lit=True)
    fr=party(20); d.draw(fr,T)
    h=at(d,'head')
    for i in range(3):
        a=i*2.1+0.4; c=(int(h[0]+260*math.cos(a)),int(h[1]-150+70*math.sin(a)))
        cv2.drawMarker(fr,c,(90,220,255),cv2.MARKER_STAR,60,7,cv2.LINE_AA)
    S.tilt(fr,9); S.wobble(fr,T,0.25); return done(fr)
def p7():
    return done(S.card(np.zeros((H,W,3),np.float32),'A FEW DAYS\nLATER',1.0,120))
def street():
    d=A('dee',420,1800,1.6,mood='idle:r',name='d'); m=A('mo',860,1800,1.6,flip=True,mood='happy:l',name='m')
    o=A('ob',110,1680,1.25,mood='smirk:r',name='o')
    return d,m,o
def p8():
    d,m,o=street(); m.hold(-1,'r','cig',lit=True); reach(m,'r',(645,1270)); o.hold(-1,'r','cig',lit=True); reach(o,'r','mouth')
    d.face(1,'scared:d')
    fr=S.bg_street(T); h=at(d,'head'); ghost(fr,h[0]+30,h[1]-350,175,h,mouth=0.7)
    for a in (o,d,m): a.draw(fr,T)
    return done(fr)
def p9():
    d=A('dee',480,2150,2.3,mood='calm',name='d'); d.hold(-1,'r','cig',lit=True); reach(d,'r','mouth'); d.drag(9,11); d.lean(-1,-4,0.01)
    fr=cv2.GaussianBlur(S.bg_street(T),(0,0),12); h=at(d,'head'); ghost(fr,h[0]-40,h[1]-520,230,h,mouth=0.45)
    d.draw(fr,T); S.smoke(fr,T,0.35,(150,146,156),0.4); return done(fr)
def sofa(mood='zombie',rest=(395,1225),ghost_kw=None,smk=0.22):
    fr=S.bg_sofa(T); S.sofa_back(fr)
    if ghost_kw: ghost(fr,**ghost_kw)
    d=A('dee',690,1560,1.7,flip=True,pose='sit',mood='idle',name='d',chair=None) if False else None
    cast5.POSES['sb_sit']=dict(cast5.POSES['sit'],chair=False,tilt=5)
    d=A('dee',690,1530,1.7,flip=True,pose='sb_sit',mood='idle',name='d'); d.hold(-1,'r','cig',lit=True); reach(d,'r',rest)
    d.draw(fr,T); S.sofa_front(fr)
    bl=np.array([[335,1360],[500,1310],[640,1295],[930,1310],[1000,1420],[1010,1650],[345,1650]],np.int32)
    cv2.fillPoly(fr,[bl],(60,70,120),cv2.LINE_AA); cv2.polylines(fr,[bl],True,(26,20,34),7,cv2.LINE_AA)
    for x0 in (540,700,860): cv2.line(fr,(x0,1345),(x0-25,1635),(46,52,94),9,cv2.LINE_AA)
    h=at(d,'head'); r=int(112*1.7)
    hh=np.ascontiguousarray(S.head_img(mood,r,True)[:,::-1]); paste(fr,hh,h[0],h[1])
    d2=d
    S.coffee_table(fr,T); S.smoke(fr,T,smk,(120,118,126),0.5); S.tv_glow(fr,T)
    return fr,d2,h
def p10():
    fr,d,h=sofa('zombie:l'); tx,ty=d.tip(T,'r'); S.wisp(fr,T,tx,ty,8,520,0.6,1.0,1.1); return done(fr)
def p11():
    fr,d,h=sofa('sad:d',smk=0.15)
    cx,cy=int(h[0]),int(h[1]); z=fr[cy-620:cy+340, cx-270:cx+270]
    fr=cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)*0.75
    a,o=two(); reach(o,'r',(575,1340)); m=party(); a.draw(m,T); o.draw(m,T)
    g=m.mean(axis=2,keepdims=True); m=(m*0.45+g*0.55)*1.15+np.array([8,24,40],np.float32)
    small=cv2.resize(m[800:1720,40:1040],(620,570)); y0,x0=100,230
    mask=np.zeros((570,620),np.float32); cv2.ellipse(mask,(310,285),(302,277),0,0,360,1,-1,cv2.LINE_AA)
    fr[y0:y0+570,x0:x0+620]=fr[y0:y0+570,x0:x0+620]*(1-mask[...,None])+small*mask[...,None]
    cv2.ellipse(fr,(x0+310,y0+285),(302,277),0,0,360,(235,235,240),9,cv2.LINE_AA)
    for c,rr in (((470,730),34),((500,815),20)): cv2.circle(fr,c,rr,(235,235,240),-1,cv2.LINE_AA)
    return done(fr)
def p12():
    fr,d,h=sofa('sad',ghost_kw=dict(hx=560,hy=470,Rr=250,look=(690,900),mouth=1.0),smk=0.35); return done(fr)
OUT=sys.argv[1] if len(sys.argv)>1 else '.'
fns=[p1,p2,p3,p4,p5,p6,p7,p8,p9,p10,p11,p12]
tiles=[]
for i,f in enumerate(fns,1):
    im=np.clip(f(),0,255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/p{i:02d}.jpg',im)
    s=cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA)
    cv2.circle(s,(34,62),26,(0,215,255),-1,cv2.LINE_AA)
    cv2.putText(s,str(i),(34-(9 if i<10 else 18),73),cv2.FONT_HERSHEY_SIMPLEX,0.95,(0,0,0),2,cv2.LINE_AA)
    tiles.append(cv2.copyMakeBorder(s,4,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
rows=[np.hstack(tiles[i:i+3]) for i in range(0,12,3)]
cv2.imwrite(OUT+'/storyboard.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
