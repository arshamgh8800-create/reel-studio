"""SMOKING PART 2 "SEVEN DAYS" - animation of the approved board (smoke2_board.py).
  python3 smoke2_e.py sheet OUT.jpg | part A B out.mp4 | audio OUT.wav [shadow.mp3 dee.mp3]"""
import sys, os, math, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'smoke2_board.py')).read().split("OUT=sys.argv")[0])
FPS=24; TOT=58.0
def sm(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(int(x+(y-x)*k) for x,y in zip(a,b))
# voice: (file, src_from, src_to, video_at); word spans are the source timings from ElevenLabs
VO=[('dee',0.0,3.3,0.5),('shadow',0.2,2.3,17.0),('shadow',2.85,4.8,35.6),('dee',3.5,7.75,44.0),('dee',8.0,10.0,52.0)]
SUBS=[('dee',"Why can't you quit?",0.5,1.95),('dee',"You're losing everything.",1.95,3.75),('shadow',"No. But I'm still here.",17.0,19.2),
      ('shadow','Just one. You earned it.',35.6,37.8),('dee','But wait. Once, I did seven days',44.0,46.8),('dee','without one.',46.8,48.4),('dee','So maybe I can quit.',52.0,54.2)]
def talking(t,who):
    return any(s==who and a<=t<b for s,_,a,b in SUBS)
def mouth(t,who):
    return max(0.0,math.sin(t*17)*0.5+0.5) if talking(t,who) else 0.0
def lip(md,t):
    v=mouth(t,'dee'); return md+('@O' if v>0.6 else '@E' if v>0.3 else '')
def rest_q(p): return (round(p[0]),round(p[1]))
# A 0-4 hook: the shaking hand digs
def A_(t):
    fr=q1().copy()
    M=np.float32([[1,0,14*math.sin(t*9)*(t<3.4)],[0,1,10*math.sin(t*13)*(t<3.4)]])
    hi=cv2.warpAffine(np.clip(fr,0,255).astype(np.uint8),M,(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    z=1.0+0.09*sm(t,0,4); h,w=int(H/z),int(W/z); y0,x0=(H-h)//2,(W-w)//2
    return cv2.resize(hi[y0:y0+h,x0:x0+w],(W,H),interpolation=cv2.INTER_LINEAR)
COUGH=(4.5,5.3,6.2)
def B_(t):
    c=max([max(0,1-abs(t-x-0.15)/0.3) for x in COUGH])
    fr,d,h=old('scared:d',rest=(560,1200),tilt=8+18*c,sl=int(45*c))
    if c>0.3:
        mx,my=h[0]-60,h[1]+95
        for ang in (150,168,186,204):
            co,sn=math.cos(math.radians(ang)),math.sin(math.radians(ang))
            cv2.line(fr,(int(mx+80*co),int(my+80*sn)),(int(mx+(130+120*c)*co),int(my+(130+120*c)*sn)),(245,245,245),12,cv2.LINE_AA)
        text(fr,'KHH!',520,2.8,(120,200,255)); fr=np.roll(fr,int(10*math.sin(t*45)),axis=0)
    return done(fr)
def C_(t):
    fr=np.zeros((H,W,3),np.float32)+np.array((45,38,40),np.float32)
    blob(fr,[(470,260),(930,260),(930,1500),(470,1500)],(215,200,190))
    k=sm(t,7.6,8.3)
    blob(fr,[(520,310),(880,310),(880,1440),(520,1440)],lerp((90,80,70),(255,244,225),k))
    for y in (620,930,1210): bar(fr,(530,y),(870,y),14,(190,180,170))
    blob(fr,[(930,260),(int(930+150*k),int(260-60*k)),(int(930+150*k),int(1500+80*k)),(930,1500)],(200,186,176))
    oval(fr,(700,1180),(60,26),(120,130,140))
    skin=(190,222,255); bar(fr,(-60,1900),(300,1600),210,(230,120,70)); oval(fr,(430,1520),(270,150),skin,-18)
    for i,c in enumerate(((360,1490),(470,1530),(520,1450))):
        a=sm(t,8.4+i*0.6,8.75+i*0.6)
        if a>0: oval(fr,(c[0],int(c[1]-(1-a)*500)),(52,40),(60,190,235))
    if t>10.3: text(fr,'NOT ENOUGH',1760,2.8)
    return done(fr)
def D_(t):
    k=sm(t,12.4,12.9)
    fr,d,h=old('angry:l' if t>11.9 else 'sad:d',rest=lerp((450,1200),(230,760),k*(1-0.3*sm(t,13.4,14.0))),tilt=5-8*k*(1-sm(t,13.4,14.2)))
    rng=np.random.default_rng(8)
    for i in range(16):
        x,y=int(rng.uniform(40,1000)),int(rng.uniform(1680,1860)); a=rng.uniform(-40,40)
        kk=sm(t,11.4+i*0.09,11.75+i*0.09)
        if kk>0:
            b=cv2.boxPoints(((x,int(y-(1-kk)*420)),(130,85),a*kk)).astype(np.int32); blob(fr,b,(60,60,200),6); cv2.line(fr,tuple(b[0]),tuple(b[2]),(230,230,230),6,cv2.LINE_AA)
    a=t-12.8
    if 0<a<1.6:
        for i,(vx,vy) in enumerate(((-420,-900),(-300,-1150),(-520,-620),(-200,-800))):
            x=260+vx*a*0.6; y=760+vy*a+1500*a*a
            if y<1900: oval(fr,(int(x),int(y)),(36,30),(60,190,235))
    return done(fr)
def E_(t):
    k=sm(t,16.0,17.0)
    gk=dict(hx=330,hy=int(1100-400*k),Rr=int(60+130*k),look=(690,900),mouth=max(0.05,mouth(t,'shadow')),t=t+10) if k>0.01 else None
    fr,d,h=old('sad:d',rest=(600,1150),tilt=5+7*sm(t,15,16),ghost_kw=gk)
    return done(fr,1.0+0.07*sm(t,15,21))
_memo=None; _tv=None
def F_(t):
    global _memo,_tv
    if _memo is None:
        _memo=q6().copy()                                  # tv with the memory (finished look)
        bl=_memo.copy(); m=np.zeros((H,W),np.uint8); m[530:1400,100:980]=1
        z=bl[530:1400,100:980]; dk=np.zeros_like(z)+np.array((20,16,16),np.float32)
        sc=(z.sum(axis=2,keepdims=True)>0); bl[660:1270,230:850]=dk[130:740,130:750]
        bl[540:1390,110:970]=bl[540:1390,110:970]*0.12+np.array((16,13,13),np.float32)
        cv2.ellipse(bl,(540,965),(385,370),0,200,250,(90,95,100),14,cv2.LINE_AA); _tv=bl
    a=sm(t,22.3,24.0); fl=1.0+0.05*math.sin(t*31)*a
    fr=_tv*(1-a)+_memo*a*fl
    z=1.0+0.22*sm(t,21,28); h,w=int(H/z),int(W/z); cx,cy=540,int(960+5*sm(t,21,28))
    y0=max(0,min(H-h,cy-h//2)); x0=(W-w)//2
    return cv2.resize(np.clip(fr[y0:y0+h,x0:x0+w],0,255).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
MARKS=[28.6,30.4,31.3,32.1,32.9,33.7]
def G_(t):
    n=sum(t>=m for m in MARKS)
    gs=int(210-135*sm(t,29.5,34.4))
    fr=np.zeros((H,W,3),np.float32)+np.array((150,190,215),np.float32)
    blob(fr,[(0,1600),(W,1600),(W,H),(0,H)],(70,100,140))
    for i in range(n):
        x=180+i*80; k=sm(t,MARKS[i],MARKS[i]+0.35)
        bar(fr,(x,520),(int(x-20*k),int(520+240*k)),16,(40,40,50))
    ghost(fr,860,1100-gs,gs,(400,1000),mouth=0.6*(1-sm(t,30,34))+0.05,t=t+10)
    d=A('dee',380,1800,1.6,mood='determined' if n<4 else 'happy',name='d')
    i=max(0,n-1); nx=sm(t,MARKS[i],MARKS[i]+0.35)
    reach(d,'r',rest_q((180+i*80-20*nx, 540+250*nx))); d.draw(fr,T)
    text(fr,'THAT ONE WEEK' if t<30.4 else 'DAY %d'%n,330,3.0)
    return done(fr)
def H_(t):
    d,o=two(); k=sm(t,35.2,37.6); reach(o,'r',rest_q((760-200*k,1330+10*k))); d.face(1,'tired')
    fr=party(12); h=at(d,'head'); ghost(fr,560,int(900-200*k),int(230+190*sm(t,35.0,36.6)),h,mouth=max(0.3,mouth(t,'shadow')),t=t+10)
    d.draw(fr,T); o.draw(fr,T); return done(fr,1.0+0.1*sm(t,35,39))
def I_(t):
    fr=cv2.GaussianBlur(night(),(0,0),16)*0.7
    ghost(fr,290,520,int(280+60*sm(t,39,43)),(640,1000),mouth=1.0 if t<42 else 0.3,t=t+10)
    cx,cy,r=640,930,310
    md='zombie:d' if t<42.2 else 'think'
    S.bust(fr,cx,cy,r,True); S.head(fr,md,cx,cy,r,True)
    mx,my=S.mouth_xy(cx,cy,r); k=sm(t,39.3,41.6)
    mx,my=int(mx-90*(1-k)),int(my+430*(1-k))
    butt(fr,mx,my,2.8,250); hx,hy=mx-250,my+100
    bar(fr,(260,1980),(hx-20,hy+60),170,(230,120,70))
    oval(fr,(hx,hy+20),(85,70),(190,222,255),-25)
    for dd in (0,48): bar(fr,(hx+dd-20,hy-10+dd//3),(hx+dd+10,hy-75+dd//3),34,(190,222,255))
    return done(fr,1.0+0.08*sm(t,39,43.5))
def J_(t):
    fr,d,h=old(lip('think',t),rest=(520,1150),cig=True,ghost_kw=dict(hx=330,hy=690,Rr=int(230-90*sm(t,44,48.5)),look=(690,900),mouth=0.1,t=t+10))
    return done(fr,1.0+0.06*sm(t,43.5,49))
def K_(t):
    a=sm(t,49.3,50.0); b=sm(t,50.3,50.9); c=sm(t,51.0,51.6)
    rest=lerp((520,1150),(560,1500),a) if t<50.3 else lerp((560,1500),(230,730),b)
    fr,d,h=old(lip('determined',t),rest=rest,cig=t<49.9,ghost_kw=dict(hx=930,hy=560,Rr=int(140-70*sm(t,50.5,52.5)),look=(690,900),mouth=0.0,t=t+10))
    if c>0: bar(fr,(215,560),(int(215-20*c),int(560+200*c)),18,(235,235,240))
    if t>=49.9:
        k=sm(t,49.9,50.3); butt(fr,520,int(1300+420*k),0.15,120)
    if t>51.7: text(fr,'DAY 1',350,3.2)
    fr=done(fr); return fr*(1-sm(t,54.4,55.0))
def end(t):
    fr=np.zeros((H,W,3),np.float32); a=sm(t,55.0,55.4)
    text(fr,'A FAILED WEEK',640,2.6); text(fr,'IS NOT A FAILED QUIT.',750,2.2)
    text(fr,'Some smokers need 30+ tries.',990,1.8,(90,220,255),4)
    text(fr,'Chaiton, BMJ Open, 2016',1090,1.3,(190,190,190),3)
    return fr*a
SHOTS=[(0,4,A_),(4,7.5,B_),(7.5,11.2,C_),(11.2,15,D_),(15,21,E_),(21,28,F_),(28,35,G_),(35,39,H_),(39,43.5,I_),(43.5,49,J_),(49,55,K_),(55,99,end)]
def frame(t):
    global T
    T=10.0+t
    for a,b,f in SHOTS:
        if a<=t<b: break
    fr=np.ascontiguousarray(f(t),np.float32)
    for spk,s,t0,t1 in SUBS: S.sub(fr,t,spk,s,t0,t1)
    return np.clip(fr,0,255).astype(np.uint8)
def audio(out,voices):
    SR=44100; mix=np.zeros(int(TOT*SR),np.float32); D=os.path.join(HERE,'../assets/sound/')
    def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    def put(x,t,g):
        i=int(t*SR); n=min(len(x),len(mix)-i)
        if n>0: mix[i:i+n]+=x[:n]*g
    def sfx(n,t,g,dur=None):
        x=load(D+'sfx/'+n+'.mp3'); x=x/(np.abs(x).max() or 1)
        if dur: x=x[:int(dur*SR)]
        put(x,t,g)
    mu=load(D+'music/dark_tense_pulse.mp3'); mu=np.tile(mu,int(TOT*SR/len(mu))+1)[:len(mix)].copy(); mu/=np.abs(mu).max()
    ts=np.arange(len(mix))/SR
    g=np.interp(ts,[0,0.6,20.8,21.4,23,28,39,39.5,43.3,44,49,55,57,58],[0,.2,.2,0,.1,.22,.22,0,0,.12,.2,.2,0,0])
    for _,_,a,b in SUBS: g[int(a*SR):int(b*SR)]*=0.55
    mix+=mu*g
    for t in (0.1,1.2,2.3,3.4,40.2,41.4,42.6): sfx('heartbeat',t,0.35,1.0)
    for t in COUGH: sfx('thud',t,0.25,0.5)
    for n,t,v in (('whoosh_soft',4.0,.25),('whoosh_soft',7.5,.25),('tick',8.7,.5),('tick',9.3,.5),('tick',9.9,.5),('thud',10.3,.3),
                  ('thud',11.5,.35),('whoosh',12.8,.3),('click',13.7,.4),('click',14.0,.3),('boom',16.1,.28),('click',21.3,.5),('whoosh_low',22.3,.3),
                  ('whoosh_soft',28.0,.3),('riser',34.0,.25),('boom',36.3,.3),('thud',50.3,.35),('pen',51.0,.6),('boom',55.0,.3)):
        sfx(n,t,v,2.0)
    for m in MARKS: sfx('pen',m,0.45,0.45)
    if voices:
        vo={'shadow':load(voices[0]),'dee':load(voices[1])}
        for k in vo: vo[k]=vo[k]/np.abs(vo[k]).max()
        for k,a,b,t in VO: put(vo[k][int(a*SR):int(b*SR)],t,0.85)
    mix=np.tanh(mix*1.1)*0.92
    p=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5','-ar',str(SR),out],input=mix.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        ts=[1,4.65,10.5,13.1,18,25,33.9,37,42,46,52.5,56.5]
        tl=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in ts]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(tl[i:i+4]) for i in range(0,12,4)]))
    elif m=='audio': audio(sys.argv[2],sys.argv[3:5] if len(sys.argv)>4 else None)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-vf','scale=1080:1920','-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
