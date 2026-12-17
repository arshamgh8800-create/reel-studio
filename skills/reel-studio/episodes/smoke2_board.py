"""Storyboard of SMOKING PART 2 (rule 5.10): one still per shot.  python3 smoke2_board.py OUTDIR"""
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
INKC=(36,30,30)
def blob(fr,pts,col,lw=8):
    p=np.array(pts,np.int32); cv2.fillPoly(fr,[p],col,cv2.LINE_AA); cv2.polylines(fr,[p],True,INKC,lw,cv2.LINE_AA)
def oval(fr,c,ax,col,ang=0,lw=7):
    cv2.ellipse(fr,c,ax,ang,0,360,col,-1,cv2.LINE_AA); cv2.ellipse(fr,c,ax,ang,0,360,INKC,lw,cv2.LINE_AA)
def bar(fr,a,b,w,col):
    cv2.line(fr,a,b,INKC,w+14,cv2.LINE_AA); cv2.line(fr,a,b,col,w,cv2.LINE_AA)
def butt(fr,x,y,ang,ln=110):
    c,s=math.cos(ang),math.sin(ang); m=(int(x+c*ln*.6),int(y+s*ln*.6))
    bar(fr,(x,y),m,30,(225,230,235)); bar(fr,m,(int(x+c*ln),int(y+s*ln)),30,(70,140,215))
def text(fr,s,y,size=2.6,col=(255,255,255),th=7):
    (w,_),_=cv2.getTextSize(s,cv2.FONT_HERSHEY_DUPLEX,size,th); x=(W-w)//2
    for c,k,thk in (((0,0,0),1.0,th+12),(col,1.0,th)):
        m=np.zeros(fr.shape[:2],np.uint8); cv2.putText(m,s,(x,y),cv2.FONT_HERSHEY_DUPLEX,size,255,thk,cv2.LINE_AA)
        a=m.astype(np.float32)[...,None]/255; fr[:]=fr*(1-a)+np.array(c,np.float32)*a
def night():
    fr=S.bg_sofa(T).copy(); return fr
def q1():                                   # hook: shaking hand digs in the full ashtray
    fr=cv2.GaussianBlur(night(),(0,0),16)*0.6
    blob(fr,[(0,1250),(W,1250),(W,H),(0,H)],(40,60,95))
    oval(fr,(540,1330),(430,200),(120,118,125)); oval(fr,(540,1310),(360,150),(70,68,74))
    rng=np.random.default_rng(3)
    for i in range(26):
        butt(fr,int(rng.uniform(260,740)),int(rng.uniform(1230,1390)),rng.uniform(0,6.28),int(rng.uniform(80,140)))
    skin=(190,222,255)
    bar(fr,(1120,560),(800,900),190,(230,120,70))            # sleeve
    oval(fr,(730,980),(150,120),skin,40)
    for a,b in (((680,960),(520,1220)),((740,1030),(640,1270)),((810,1050),(750,1270))):
        bar(fr,a,b,58,skin); cv2.circle(fr,b,27,(60,170,215),-1,cv2.LINE_AA)   # yellow tips
    for d in (0,45): 
        cv2.ellipse(fr,(720,980),(230+d,200+d),0,150,200,(235,235,235),8,cv2.LINE_AA)
        cv2.ellipse(fr,(720,980),(230+d,200+d),0,300,345,(235,235,235),8,cv2.LINE_AA)
    text(fr,'3:00 AM',260)
    return done(fr)
def old(mood='tired',rest=(395,1225),ghost_kw=None,smk=0.15,cig=False,tilt=5,sl=0):
    fr=night(); S.sofa_back(fr)
    if ghost_kw: ghost(fr,**ghost_kw)
    cast5.POSES['sb_sit']=dict(cast5.POSES['sit'],chair=False,tilt=tilt)
    d=A('dee',690,1530+sl,1.7,flip=True,pose='sb_sit',mood='idle',name='d')
    if cig: d.hold(-1,'r','cig',lit=False)
    reach(d,'r',rest); d.draw(fr,T); S.sofa_front(fr)
    blob(fr,[(335,1360),(500,1310),(640,1295),(930,1310),(1000,1420),(1010,1650),(345,1650)],(60,70,120),7)
    for x0 in (540,700,860): cv2.line(fr,(x0,1345),(x0-25,1635),(46,52,94),9,cv2.LINE_AA)
    h=at(d,'head'); r=int(112*1.7)
    paste(fr,np.ascontiguousarray(S.head_img(mood,r,True)[:,::-1]),h[0],h[1])
    S.coffee_table(fr,T); S.smoke(fr,T,smk,(120,118,126),0.4); S.tv_glow(fr,T)
    return fr,d,h
def q2():                                   # hard cough, bent over
    fr,d,h=old('scared:d',rest=(560,1200),tilt=24,sl=40)
    mx,my=h[0]-60,h[1]+95
    for ang in (150,168,186,204):
        c,sn=math.cos(math.radians(ang)),math.sin(math.radians(ang))
        cv2.line(fr,(int(mx+80*c),int(my+80*sn)),(int(mx+240*c),int(my+240*sn)),(245,245,245),12,cv2.LINE_AA)
    text(fr,'KHH! KHH!',520,2.8,(120,200,255))
    return done(fr)
def q3():                                   # coins in the palm, empty fridge
    fr=np.zeros((H,W,3),np.float32)+np.array((45,38,40),np.float32)
    blob(fr,[(470,260),(930,260),(930,1500),(470,1500)],(215,200,190))
    blob(fr,[(520,310),(880,310),(880,1440),(520,1440)],(255,244,225))
    for y in (620,930,1210): bar(fr,(530,y),(870,y),14,(190,180,170))
    blob(fr,[(930,260),(1080,200),(1080,1580),(930,1500)],(200,186,176))
    oval(fr,(700,1180),(60,26),(120,130,140))
    skin=(190,222,255)
    bar(fr,(-60,1900),(300,1600),210,(230,120,70)); oval(fr,(430,1520),(270,150),skin,-18)
    for c in ((360,1490),(470,1530),(520,1450)): oval(fr,c,(52,40),(60,190,235))
    text(fr,'NOT ENOUGH',1760,2.8)
    return done(fr)
def q4():                                   # empty packs all over, coins thrown
    fr,d,h=old('angry:l',rest=(250,780))
    rng=np.random.default_rng(8)
    for i in range(16):
        x,y=int(rng.uniform(40,1000)),int(rng.uniform(1680,1860)); a=rng.uniform(-40,40)
        b=cv2.boxPoints(((x,y),(130,85),a)).astype(np.int32); blob(fr,b,(60,60,200),6); cv2.line(fr,tuple(b[0]),tuple(b[2]),(230,230,230),6,cv2.LINE_AA)
    for c in ((170,640),(110,760),(300,560),(90,930)): oval(fr,c,(36,30),(60,190,235))
    return done(fr)
def q5():                                   # self blame, the shadow answers
    fr,d,h=old('sad:d',rest=(600,1150),ghost_kw=dict(hx=330,hy=700,Rr=190,look=(690,900),mouth=0.5))
    text(fr,'"Can\'t you even quit?"',300,2.1); text(fr,'"No. But I\'m still here."',420,2.0,(90,90,255))
    return done(fr)
def q6():                                   # silence: the young Dee looks at him from the black TV
    fr=np.zeros((H,W,3),np.float32)+np.array((22,16,16),np.float32)
    blob(fr,[(60,330),(1020,330),(1020,1330),(60,1330)],(48,36,30),16)
    d=A('dee',540,1900,2.3,mood='sad',name='y'); m=fr.copy(); d.draw(m,T)
    fr[346:1314,76:1004]=m[346:1314,76:1004]*0.8+np.array((30,18,6),np.float32)
    hh=np.ascontiguousarray(S.head_img('sad:d',210,True)); paste(fr,hh,330,1570)
    return done(fr)
def wall(n,gs,dee_mood,gmouth,day):
    fr=np.zeros((H,W,3),np.float32)+np.array((150,190,215),np.float32)
    blob(fr,[(0,1600),(W,1600),(W,H),(0,H)],(70,100,140))
    for i in range(n):
        x=180+i*80
        if i<6: bar(fr,(x,520),(x-20,760),16,(40,40,50))
        else: bar(fr,(150,740),(640,560),16,(40,40,50))
    ghost(fr,860,1100-gs,gs,(400,1000),mouth=gmouth)
    d=A('dee',380,1800,1.6,mood=dee_mood,name='d'); reach(d,'r',(180+(n-1)*80,790) if n<7 else (560,800)); d.draw(fr,T)
    text(fr,day,330,3.0)
    return done(fr)
def q7(): return wall(1,210,'determined',0.6,'THAT ONE WEEK')
def q8(): return wall(6,75,'happy',0.1,'DAY 6')
def q9():                                   # "just one" -> the shadow is huge
    d,o=two(); reach(o,'r',(560,1340)); d.face(1,'tired')
    fr=party(12); h=at(d,'head'); ghost(fr,560,700,420,h,mouth=1.0)
    d.draw(fr,T); o.draw(fr,T); text(fr,'"Just one."',270,2.8,(90,90,255)); return done(fr)
def q10():                                  # close-up: one long butt at his lips, the shadow grins
    fr=cv2.GaussianBlur(night(),(0,0),16)*0.7
    ghost(fr,290,520,330,(640,1000),mouth=1.0)
    cx,cy,r=640,930,310
    S.bust(fr,cx,cy,r,True); S.head(fr,'zombie:d',cx,cy,r,True)
    mx,my=S.mouth_xy(cx,cy,r); mx,my=int(mx),int(my)
    butt(fr,mx,my,2.8,250)
    hx,hy=mx-250,my+100
    bar(fr,(260,1980),(hx-20,hy+60),170,(230,120,70))
    oval(fr,(hx,hy+20),(85,70),(190,222,255),-25)
    for d in (0,48): bar(fr,(hx+d-20,hy-10+d//3),(hx+d+10,hy-75+d//3),34,(190,222,255))
    return done(fr)
def q11():                                  # pause
    fr,d,h=old('think',rest=(520,1150),cig=True,ghost_kw=dict(hx=330,hy=690,Rr=180,look=(690,900),mouth=0.1))
    text(fr,'"I did seven days once."',330,2.0); return done(fr)
def q12():                                  # butt down, first line on the wall, shadow small
    fr,d,h=old('determined',rest=(230,730),ghost_kw=dict(hx=930,hy=560,Rr=80,look=(690,900),mouth=0.0))
    bar(fr,(215,560),(195,760),18,(235,235,240))
    butt(fr,520,1575,0.15,120); text(fr,'DAY 1',350,3.2)
    return done(fr)
OUT=sys.argv[1]
tiles=[]
for i,f in enumerate([q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12],1):
    im=np.clip(f(),0,255).astype(np.uint8)
    s=cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA)
    cv2.circle(s,(34,34),26,(0,215,255),-1,cv2.LINE_AA)
    cv2.putText(s,str(i),(34-(9 if i<10 else 18),45),cv2.FONT_HERSHEY_SIMPLEX,0.95,(0,0,0),2,cv2.LINE_AA)
    tiles.append(cv2.copyMakeBorder(s,4,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
rows=[np.hstack(tiles[i:i+3]) for i in range(0,12,3)]
cv2.imwrite(OUT+'/storyboard_smoke2.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
