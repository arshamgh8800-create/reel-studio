"""SMOKING PART 2 v2 (user 17 Dec, seconds-notes): acting faces, lip-sync from the voice audio, packs on the floor from frame 1,
old-film look for every memory, faster cut (43.5 s), no subtitles.  python3 smoke2_v2.py sheet OUT.jpg | part A B out.mp4"""
import sys, os, math, subprocess
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'smoke2_e.py')).read().split("if __name__=='__main__':")[0])
TOT=43.5; VDIR=os.path.join(HERE,'../../../media/shorts/smoke2/')
# (speaker, src_from, src_to, video_at)
VO=[('dee',0.0,3.3,0.4),('shadow',0.2,2.3,10.9),('shadow',2.85,4.8,23.0),('dee',3.5,7.75,30.3),('dee',8.0,10.0,36.6)]
def _load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
_snd={k:_load(VDIR+'voice_%s.mp3'%k) for k in ('dee','shadow')}
LV={k:np.zeros(int(TOT*FPS)+2) for k in _snd}
for k,a,b,at_ in VO:
    x=_snd[k][int(a*24000):int(b*24000)]
    r=np.array([np.sqrt(np.mean(x[i:i+1000]**2)) for i in range(0,len(x)-999,1000)]); r/=np.percentile(r,92)
    i0=int(round(at_*FPS)); LV[k][i0:i0+len(r)]=r
def lv(who,t): return float(LV[who][min(int(t*FPS),len(LV[who])-1)])
def vis(t):
    v=lv('dee',t); i=int(t*FPS)
    if v<0.12: return ''
    if v<0.35: return '@s'
    if v<0.7: return '@e' if (i//3)%2 else '@s'
    return '@a' if (i//4)%3 else '@o'
def mood(t,keys,blink=True):
    m=keys[0][1]
    for a,v in keys:
        if t>=a: m=v
    base='~' if blink and (t%2.3)<0.1 else ''
    return base+m+vis(t)
def packs(fr,seed=8,n=22,y0=1630,y1=1880):
    rng=np.random.default_rng(seed)
    for i in range(n):
        x,y=int(rng.uniform(20,1060)),int(rng.uniform(y0,y1)); a=rng.uniform(-55,55); w,h=rng.uniform(105,140),rng.uniform(68,92)
        b=cv2.boxPoints(((x,y),(w,h),a)).astype(np.int32)
        if i%3==2:                                        # crumpled one
            b=(b+rng.integers(-18,18,b.shape)).astype(np.int32)
        blob(fr,b,(60,60,200) if i%4 else (200,200,205),6); cv2.line(fr,tuple(b[0]),tuple(b[2]),(235,235,235),6,cv2.LINE_AA)
_old=old
def old(*a,**k):
    fr,d,h=_old(*a,**k); packs(fr); packs(fr,3,4,1420,1560); return fr,d,h
def face_cu(fr,md,cx=540,cy=900,r=330,bob=0):
    S.bust(fr,cx,cy+bob,r,True); S.head(fr,md,cx,cy+bob,r,True)
def room_cu(t):
    fr=cv2.GaussianBlur(night(),(0,0),14)*0.75; packs(fr,11,16,1600,1900); return np.ascontiguousarray(fr,np.float32)
_vg=None; _gr=[]
def vintage(fr,t):
    global _vg
    if _vg is None:
        y,x=np.mgrid[0:H,0:W].astype(np.float32); _vg=np.clip(1.3-np.hypot((x-W/2)/(W*0.66),(y-H/2)/(H*0.64)),0,1)[...,None]**0.9
        rng=np.random.default_rng(1)
        for i in range(6): _gr.append(cv2.resize(rng.normal(0,15,(H//3,W//3)).astype(np.float32),(W,H))[...,None])
    i=int(t*FPS); g=cv2.cvtColor(np.clip(fr,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]
    o=(g*np.array((0.66,0.90,1.10),np.float32)+np.array((14,20,30),np.float32))*(1+0.07*math.sin(i*2.7))
    o=o*_vg+_gr[i%6]
    rng=np.random.default_rng(i//2)
    for x in rng.integers(100,980,3): o[:,x:x+3]+=75
    for _ in range(14): cv2.circle(o,(int(rng.uniform(0,W)),int(rng.uniform(0,H))),int(rng.uniform(2,7)),(20,20,25),-1,cv2.LINE_AA)
    o[:,:62]=8; o[:,-62:]=8
    for y in range(-120+(i*26)%120,H,120):
        for x in (14,W-48): cv2.rectangle(o,(x,y),(x+34,y+58),(170,185,200),-1)
    dy=int(rng.integers(-5,6)); return np.roll(o,dy,axis=0)
# ---------- shots (t = video time) ----------
def s_hand(t):
    fr=q1().copy(); M=np.float32([[1,0,26*math.sin(t*19)],[0,1,18*math.sin(t*27)]])
    return cv2.warpAffine(fr,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
def s_ask(t):
    fr=room_cu(t); md=mood(t,[(0,'sad:d'),(1.9,'angry'),(3.2,'sad:d')])
    face_cu(fr,md,bob=int(14*lv('dee',t))); return done(fr,1.0+0.12*sm(t,1.2,4.1))
def s_cough(t):
    c=max([max(0,1-abs(t-x-0.12)/0.26) for x in (4.35,5.15)])
    fr,d,h=old('shock' if c>0.25 else 'tired',rest=(560,1200),tilt=6+26*c,sl=int(65*c))
    if c>0.3:
        mx,my=h[0]-60,h[1]+95
        for ang in (148,166,186,206):
            co,sn=math.cos(math.radians(ang)),math.sin(math.radians(ang))
            cv2.line(fr,(int(mx+80*co),int(my+80*sn)),(int(mx+(130+140*c)*co),int(my+(130+140*c)*sn)),(245,245,245),12,cv2.LINE_AA)
        fr=np.roll(fr,int(18*math.sin(t*50)),axis=0)
    return done(fr)
def s_coins(t):
    fr=np.zeros((H,W,3),np.float32)+np.array((45,38,40),np.float32)
    blob(fr,[(470,260),(930,260),(930,1500),(470,1500)],(215,200,190))
    k=sm(t,6.15,6.55); blob(fr,[(520,310),(880,310),(880,1440),(520,1440)],lerp((90,80,70),(255,244,225),k))
    for y in (620,930,1210): bar(fr,(530,y),(870,y),14,(190,180,170))
    blob(fr,[(930,260),(int(930+150*k),int(260-60*k)),(int(930+150*k),int(1500+80*k)),(930,1500)],(200,186,176))
    skin=(190,222,255); bar(fr,(-60,1900),(300,1600),210,(230,120,70)); oval(fr,(430,1520),(270,150),skin,-18)
    for i,c in enumerate(((360,1490),(470,1530),(520,1450))):
        a=sm(t,6.8+i*0.3,7.0+i*0.3)
        if a>0: oval(fr,(c[0],int(c[1]-(1-a)*600)),(52,40),(60,190,235))
    packs(fr,21,5,1720,1880)
    face_cu(fr,mood(t,[(0,'think:l'),(7.0,'think:d'),(7.9,'sad:d')],False),250,560,170); return done(fr,1.0+0.05*sm(t,6,8.6))
def s_throw(t):
    k=sm(t,8.9,9.15)
    fr,d,h=old('angry:l' if t<10.0 else 'tired:d',rest=lerp((450,1200),(230,760),k*(1-sm(t,9.9,10.4))),tilt=8-14*k)
    a=t-9.1
    if 0<a<1.4:
        for i,(vx,vy) in enumerate(((-420,-900),(-300,-1150),(-520,-620),(-200,-800))):
            x=260+vx*a*0.7; y=760+vy*a+1900*a*a
            if y<1900: oval(fr,(int(x),int(y)),(36,30),(60,190,235))
        b=cv2.boxPoints(((270-700*a,700-600*a+1500*a*a),(130,85),a*700)).astype(np.int32); blob(fr,b,(60,60,200),6)
    return done(fr)
def s_shadow(t):
    k=sm(t,10.6,10.95)
    fr,d,h=old(mood(t,[(0,'tired:d'),(10.8,'shock:l'),(11.7,'scared:l'),(12.9,'sad:d')]),rest=(600,1150),tilt=10,
        ghost_kw=dict(hx=330,hy=int(1100-400*k),Rr=int(60+140*k)+int(8*math.sin(t*9)),look=(690,900),mouth=0.05+0.95*min(1,lv('shadow',t)),t=t*1.8))
    return done(fr,1.0+0.1*sm(t,10.6,13.6))
def s_tv(t):
    base=F_(22.0+(t-13.6)*1.5)
    face=np.clip(base,0,255).astype(np.float32)
    return face
def s_week(t):
    n=sum(t>=m for m in WM); gs=int(210-135*sm(t,18,22.4))
    fr=np.zeros((H,W,3),np.float32)+np.array((150,190,215),np.float32); blob(fr,[(0,1600),(W,1600),(W,H),(0,H)],(70,100,140))
    for i in range(n):
        x=180+i*80; k=sm(t,WM[i],WM[i]+0.2); bar(fr,(x,520),(int(x-20*k),int(520+240*k)),16,(40,40,50))
    ghost(fr,860,int(1100-gs+18*math.sin(t*7)),gs,(400,1000),mouth=0.6*(1-sm(t,18,22))+0.05,t=t*1.8)
    md=('determined','scared:r','tired','think:u','calm','happy','happy')[n]
    d=A('dee',380,1800,1.6,mood=mood(t,[(0,md)]),name='d')
    i=max(0,n-1); nx=sm(t,WM[i],WM[i]+0.2)
    reach(d,'r',rest_q((180+i*80-20*nx,540+250*nx))); d.draw(fr,T)
    text(fr,'THAT ONE WEEK' if t<18.5 else 'DAY %d'%n,330,3.0)
    return vintage(done(fr),t)
WM=[18.0,18.75,19.45,20.1,20.75,21.4]
def s_party(t):
    d,o=two(); k=sm(t,23.0,24.6); reach(o,'r',rest_q((760-200*k,1330+10*k)))
    d.face(1,mood(t,[(0,'happy:r'),(23.3,'shock:r'),(24.3,'scared:d'),(25.5,'think:r'),(26.1,'smirk')])); o.face(1,'smirk:l' if t<25 else 'happy:l')
    fr=party(12); h=at(d,'head')
    ghost(fr,560,int(900-200*k+14*math.sin(t*8)),int(230+200*sm(t,22.8,24.0)),h,mouth=0.1+0.9*min(1,lv('shadow',t)),t=t*1.8)
    d.draw(fr,T); o.draw(fr,T); return vintage(done(fr,1.0+0.14*sm(t,22.6,26.6)),t)
def s_lips(t):
    fr=room_cu(t)*0.9
    ghost(fr,290,520,int(280+90*sm(t,26.6,30)),(640,1000),mouth=0.95 if t<29 else 0.3,t=t*2)
    cx,cy,r=640,930,310; md=mood(t,[(0,'zombie:d'),(28.0,'tired:d'),(29.0,'shock:l')])
    S.bust(fr,cx,cy,r,True); S.head(fr,md,cx,cy,r,True)
    mx,my=S.mouth_xy(cx,cy,r); k=sm(t,26.8,28.8)
    mx,my=int(mx-90*(1-k)+4*math.sin(t*40)),int(my+430*(1-k))
    butt(fr,mx,my,2.8,250); hx,hy=mx-250,my+100
    bar(fr,(260,1980),(hx-20,hy+60),170,(230,120,70)); oval(fr,(hx,hy+20),(85,70),(190,222,255),-25)
    for dd in (0,48): bar(fr,(hx+dd-20,hy-10+dd//3),(hx+dd+10,hy-75+dd//3),34,(190,222,255))
    return done(fr,1.0+0.1*sm(t,26.6,30.2))
def s_wait(t):
    fr=room_cu(t); ghost(fr,900,560,int(240-110*sm(t,31,35.5)),(540,900),mouth=0.05,t=t*1.6)
    md=mood(t,[(0,'shock'),(30.9,'think:u'),(32.6,'think:l'),(33.6,'calm:u'),(34.9,'determined')])
    face_cu(fr,md,540,880,320,int(14*lv('dee',t)))
    y=1350+300*sm(t,31,33); butt(fr,300,int(y),2.8,250); bar(fr,(-90,int(y)+620),(50,int(y)+160),150,(230,120,70)); oval(fr,(70,int(y)+120),(85,70),(190,222,255),-25)
    return done(fr,1.0+0.1*sm(t,30.2,36))
def s_day1(t):
    a=sm(t,36.0,36.35); b=sm(t,38.6,39.0); c=sm(t,39.0,39.4)
    rest=lerp((520,1150),(560,1500),a) if t<38.6 else lerp((560,1500),(230,730),b)
    fr,d,h=old(mood(t,[(0,'determined:d'),(36.6,'think:r'),(37.5,'determined:r'),(39.4,'happy')]),rest=rest,cig=t<36.3,
        ghost_kw=dict(hx=930,hy=560,Rr=int(140-75*sm(t,37,40)),look=(690,900),mouth=0.0,t=t*1.6))
    if c>0: bar(fr,(215,560),(int(215-20*c),int(560+200*c)),18,(235,235,240))
    if t>=36.3: butt(fr,520,int(1300+420*sm(t,36.3,36.55)),0.15,120)
    if t>39.4: text(fr,'DAY 1',350,3.2)
    return done(fr,1.0+0.07*sm(t,36,40.6))*(1-sm(t,40.35,40.6))
def s_end(t): return end(t-40.6+55.0)
SHOTS=[(0,1.2,s_hand),(1.2,4.1,s_ask),(4.1,6.0,s_cough),(6.0,8.6,s_coins),(8.6,10.6,s_throw),(10.6,13.6,s_shadow),(13.6,17.6,s_tv),
       (17.6,22.6,s_week),(22.6,26.6,s_party),(26.6,30.2,s_lips),(30.2,36.0,s_wait),(36.0,40.6,s_day1),(40.6,99,s_end)]
def frame(t):
    global T
    T=10.0+t
    for a,b,f in SHOTS:
        if a<=t<b: break
    fr=np.ascontiguousarray(f(t),np.float32)
    p=1-sm(t,a,a+0.22)
    if p>0 and 0<a<40:                                     # punch-in on every cut
        M=cv2.getRotationMatrix2D((W/2,H/2),0,1+0.09*p); fr=cv2.warpAffine(fr,M,(W,H))
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1]; cv2.setNumThreads(1)
    if m=='sheet':
        ts=[0.6,1.8,2.6,4.4,7.7,9.3,11.4,12.6,16,19,21.8,23.6,25.8,28.5,31,34,37,39.8]
        tl=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in ts]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(tl[i:i+6]) for i in range(0,18,6)]))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
