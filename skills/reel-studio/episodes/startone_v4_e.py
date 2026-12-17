"""IT STARTS WITH ONE v4 (17 Dec, approved by him): storyboard first, then animated. Audio = startone.mp4.
  python3 startone_v4_e.py sheet                      -> sheet.jpg (check frames)
  python3 startone_v4_e.py part 0 996 out.mp4         -> frames 0..995 (24 fps), silent; concat parts + mux the audio
"""
import sys, math, subprocess, os
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'startone_v4_board.py')).read().split("OUT=sys.argv")[0])
SRC=os.path.join(HERE,'../../../media/shorts/startone/startone.mp4')
FPS=24; TOT=S.TOT
au=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def loud(t):
    seg_=au[int(t*8000):int(t*8000)+400]; return float(np.sqrt((seg_**2).mean())) if len(seg_) else 0.0
def talk(t):
    for _,_,a,b in S.SUBS:
        if a<=t<b: return min(1.0,loud(t)*7)
    return 0.0
def sm(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def L(key,x,feet,sc,flip=False,mood='idle',name=None,pose='idle'):
    a=rig.Actor(key,x=x,feet=feet,sc=sc,flip=flip,name=name); a.key(-1,pose,mood=mood,dur=0.01); return a
def rc(a,t0,t1,side,tgt,ramp=0.45): a.reach(t0,t1,side,tgt,ramp=ramp)
def gh(fr,t,d,off,R,k=1.0,mouth=None,eyes=0.9,extra=0.0):
    """ghost rises from behind the head (k 0..1) to offset off"""
    if k<=0.01: return
    h=d.joint(t,'head'); bob=10*math.sin(t*2.6)
    hx=h[0]+off[0]*k; hy=h[1]+off[1]*k+bob
    m=talk(t) if mouth is None else mouth
    ghost(fr,hx,hy,R*(0.45+0.55*k),h,mouth=max(m,extra),alpha=min(1,k*1.6),eyes=eyes,t=t)
def fin(fr,t,z): return finish(fr,t,z,beat=False)
def proom(t,b): 
    fr=S.bg_party(t,b); S.smoke(fr,t,0.25,(120,100,130),0.25); return fr
# A 0-3
dA=L('dee',285,1940,1.75,mood='idle',name='dA'); oA=L('ob',850,1940,1.75,True,'idle:l','oA'); oA.hold(-1,'r','cig',lit=True)
rc(oA,0.15,3.2,'r',(575,1340)); dA.face(1.1,'idle:r'); dA.face(2.2,'think:r')
def A_(t):
    fr=proom(t,10); dA.draw(fr,t); oA.draw(fr,t); return fin(fr,t,1.0+0.07*sm(t,0,3))
# B 3-6.8
dB=L('dee',225,1940,1.75,mood='idle:r',name='dB'); oB=L('ob',925,1940,1.75,True,'idle:l','oB'); oB.hold(-1,'r','cig',lit=True)
rc(oB,2.0,6.9,'r',(700,1350)); dB.face(3.6,'scared:l'); dB.lean(3.7,-3); dB.face(5.0,'scared:r')
rc(dB,5.1,6.3,'r',(495,1350),ramp=0.8); dB.lean(5.4,0); oB.give(6.55,'r',dB,'r',dur=0.5)
def B_(t):
    fr=proom(t,14); gh(fr,t,dB,(90,-450),200,sm(t,3.0,4.3)); dB.draw(fr,t); oB.draw(fr,t); return fin(fr,t,1.0+0.05*sm(t,3,6.8))
# C 6.8-9.5
dC=L('dee',470,2150,2.3,mood='scared:d',name='dC'); dC.hold(-1,'r','cig',lit=True)
rc(dC,7.1,9.2,'r','mouth',ramp=0.55); dC.drag(7.8,8.9); dC.face(7.7,'determined'); dC.face(9.0,'calm'); dC.puff(9.2,'exhale',0.8)
def C_(t):
    fr=proom(t,20); gh(fr,t,dC,(170,-460),170,1.0,eyes=0.9-0.4*sm(t,7.8,8.6),extra=0.15+0.5*sm(t,8.4,9.2))
    dC.draw(fr,t); return fin(fr,t,1.0+0.09*sm(t,6.8,9.5))
# D cough 9.5-10.9
dD=L('dee',500,2000,2.0,mood='tired',name='dD'); dD.hold(-1,'r','cig',lit=True)
rc(dD,9.2,11.2,'l','mouth',ramp=0.3)
for i,tc in enumerate((9.75,10.2,10.65)):
    dD.lean(tc-0.08,17,0.1); dD.key(tc-0.08,None,tilt=16,dur=0.1); dD.lean(tc+0.18,7,0.22); dD.key(tc+0.18,None,tilt=5,dur=0.22)
def D_(t):
    fr=proom(t,16); dD.draw(fr,t); mx,my=dD.joint(t,'mouth')
    for tc in (9.75,10.2,10.65):
        a=(t-tc)/0.55
        if 0<=a<1:
            m=np.zeros((H,W),np.float32)
            for dx,dy,rr in ((-190,40,45),(-280,0,65),(-390,45,90),(-300,120,55)):
                cv2.circle(m,(int(mx+dx*(0.5+0.7*a)),int(my+dy*(0.6+0.5*a))),int(rr*(0.5+0.8*a)),0.9*(1-a),-1,cv2.LINE_AA)
            m=cv2.GaussianBlur(m,(0,0),14)[...,None]; fr[:]=fr*(1-m)+np.array([205,203,212],np.float32)*m
    j=9*math.sin(t*40) if any(0<=t-tc<0.15 for tc in (9.75,10.2,10.65)) else 0
    fr[:]=np.roll(fr,int(j),axis=0); return fin(fr,t,1.02)
# D2 dizzy 10.9-12.5
dE=L('dee',540,1960,1.9,mood='sleep',name='dE'); dE.hold(-1,'r','cig',lit=True)
rc(dE,10.9,13,'l','head',ramp=0.4)
for tc,deg in ((10.9,-6),(11.25,12),(11.75,-18),(12.25,-4)):
    dE.lean(tc,deg,0.45); dE.key(tc,None,tilt=deg,ll=(-4-deg*0.8,0),rl=(4-deg*0.5,0),dur=0.45)
def D2(t):
    fr=proom(t,20); dE.draw(fr,t); h=dE.joint(t,'head')
    for i in range(3):
        a=i*2.1+t*4.5; c=(int(h[0]+250*math.cos(a)),int(h[1]-170+70*math.sin(a)))
        cv2.drawMarker(fr,c,(90,220,255),cv2.MARKER_STAR,60,7,cv2.LINE_AA)
    k=sm(t,10.9,11.6); S.tilt(fr,8*k*math.sin((t-10.9)*3)); S.wobble(fr,t,0.45*k); S.dark(fr,sm(t,11.9,12.5)); return fin(fr,t,1.0+0.1*sm(t,10.9,12.5))
def card1(t): return finish(S.card(np.zeros((H,W,3),np.float32),'A FEW DAYS\nLATER',sm(t,12.5,12.85),120),t,1.0,grain=False,beat=False)
# F street 14.5-19.8
dF=L('dee',420,1800,1.6,mood='idle:r',name='dF'); mF=L('mo',860,1800,1.6,True,'happy:l','mF'); oF=L('ob',110,1680,1.25,False,'smirk:r','oF')
mF.hold(-1,'r','cig',lit=True); oF.hold(-1,'r','cig',lit=True)
rc(oF,14.6,16.0,'r','mouth'); oF.drag(15.1,15.8); oF.puff(16.4,'exhale',0.8); rc(oF,17.6,18.8,'r','mouth')
rc(mF,15.2,18.9,'r',(645,1270),ramp=0.6); dF.face(15.5,'scared:r'); dF.lean(15.8,-2.5); dF.face(16.6,'think:d'); dF.face(17.7,'idle:r'); dF.lean(18.0,0)
mF.give(18.7,'r',dF,'r',dur=0.7); dF.face(19.1,'idle:d'); mF.face(19.2,'happy')
def F_(t):
    fr=S.bg_street(t); gh(fr,t,dF,(30,-350),175,sm(t,14.7,15.6))
    for a in (oF,dF,mF): a.draw(fr,t)
    return fin(fr,t,1.0+0.07*sm(t,14.5,19.8))
# G 19.8-25
dG=L('dee',480,2150,2.3,mood='idle:d',name='dG'); dG.hold(-1,'r','cig',lit=True)
rc(dG,20.0,21.6,'r','mouth',ramp=0.5); dG.drag(20.7,21.5); dG.face(20.6,'calm'); dG.puff(22.0,'exhale',1.2); dG.lean(20.6,-4,0.6); dG.lean(22.2,0,0.6)
rc(dG,23.0,24.4,'r','mouth',ramp=0.45); dG.drag(23.6,24.3); dG.face(22.6,'zombie')
bgG=None
def G_(t):
    fr=cv2.GaussianBlur(S.bg_street(t),(0,0),12); k=sm(t,19.8,24.5)
    gh(fr,t,dG,(-40,-500-30*k),200+60*k,1.0,extra=0.15+0.6*sm(t,23.8,24.3))
    dG.draw(fr,t); S.smoke(fr,t,0.3+0.25*k,(150,146,156),0.45); S.wobble(fr,t,0.3*sm(t,23.2,24.6)); return fin(fr,t,1.0+0.08*k)
def card2(t): return finish(S.card(np.zeros((H,W,3),np.float32),'YEARS\nLATER',sm(t,25,25.35)),t,1.0,grain=False,beat=False)
# old Dee: front-facing seated, the seat hides everything below the waist
probe=L('dee',690,1500,1.7,name='probe'); probe.idle_on=False
drop=1500-probe.joint(10,'hip_l')[1]
old=L('dee',690,1420+drop,1.7,False,'idle',name='old'); old.hold(-1,'l','cig',lit=True)
rc(old,26.0,40,'l',(330,1270),ramp=0.5)
old.face(27.0,'zombie'); old.key(28.6,None,tilt=7,dur=0.8)
def seat(fr):
    def box(x0,y0,x1,y1,c):
        cv2.rectangle(fr,(x0,y0),(x1,y1),c,-1); cv2.rectangle(fr,(x0,y0),(x1,y1),(26,20,34),6)
    box(350,1400,1010,1520,(78,64,112)); box(350,1520,1010,1790,(62,52,92))
    cv2.line(fr,(680,1403),(680,1517),(26,20,34),5); box(330,1330,430,1790,(74,62,108)); box(950,1330,1060,1790,(74,62,108))
def sofaw(t,mood,ghostk=0.0,smk=0.2,laugh=0.0):
    fr=S.bg_sofa(t); S.sofa_back(fr); sh=9*math.sin(t*15)*laugh
    h=old.joint(t,'head')
    if ghostk>0.01:
        ghost(fr,560+sh,h[1]-330*ghostk,250*(0.4+0.6*ghostk),h,mouth=max(talk(t),laugh*abs(math.sin(t*11))),alpha=min(1,ghostk*1.5),t=t)
    old.draw(fr,t); seat(fr)
    v=talk(t) if 30.0<=t<31.6 else 0
    md=mood+('@O' if v>0.45 else '@E' if v>0.15 else '')
    try: hi=S.head_img(md,int(112*1.7),True)
    except Exception: hi=S.head_img(mood,int(112*1.7),True)
    paste(fr,hi,h[0],h[1]); pass
    tx,ty=old.tip(t,'l'); S.wisp(fr,t,tx,ty,8,520,0.55,1.0,1.1)
    S.coffee_table(fr,t); S.smoke(fr,t,smk,(120,118,126),0.5); S.tv_glow(fr,t,0.6)
    return fr,h
def I_(t):
    fr,h=sofaw(t,'zombie:l'); return fin(fr,t,1.0+0.08*sm(t,27,29.3))
memo=None
def I2(t):
    global memo
    fr,h=sofaw(t,'sad:d',smk=0.15); cx,cy=int(h[0]),int(h[1])
    k=sm(t,29.3,31.9); w_,hh=int(620-60*k),int(1100-106*k)
    x0=max(0,min(W-w_,cx-w_//2)); y0=max(0,cy-int(hh*0.66))
    fr=cv2.resize(fr[y0:y0+hh,x0:x0+w_],(W,H),interpolation=cv2.INTER_CUBIC)*0.8
    a=sm(t,29.6,30.1)
    if a>0:
        if memo is None:
            d,o=two(); reach(o,'r',(575,1340)); m=party(); d.draw(m,T); o.draw(m,T)
            g=m.mean(axis=2,keepdims=True); m=(m*0.45+g*0.55)*1.15+np.array([8,24,40],np.float32)
            memo=cv2.resize(m[800:1720,40:1040],(620,570))
        mask=np.zeros((570,620),np.float32); cv2.ellipse(mask,(310,285),(302,277),0,0,360,a,-1,cv2.LINE_AA)
        reg=fr[110:680,230:850]; reg[:]=reg*(1-mask[...,None])+memo*mask[...,None]
        col=(235*a,235*a,240*a)
        cv2.ellipse(fr,(540,395),(302,277),0,0,360,col,9,cv2.LINE_AA)
        for c,rr in (((510,720),32),((535,795),19)): cv2.circle(fr,c,rr,col,-1,cv2.LINE_AA)
    return fin(fr,t,1.0)
def J_(t):
    lau=sm(t,34.6,35.0)*(1-sm(t,36.2,37.0))
    fr,h=sofaw(t,'sad',ghostk=sm(t,32.0,32.9)*(1-sm(t,36.4,37.4)),smk=0.25+0.9*sm(t,35.4,37.4),laugh=lau)
    S.dark(fr,sm(t,36.9,38.0)); return fin(fr,t,1.0+0.06*sm(t,32,36))
def end(t): return S.sL(t,t-38,3.5,None)
SHOTS=[(0,3,A_),(3,6.8,B_),(6.8,9.5,C_),(9.5,10.9,D_),(10.9,12.5,D2),(12.5,14.5,card1),(14.5,19.8,F_),(19.8,25,G_),(25,27,card2),
       (27,29.3,I_),(29.3,32,I2),(32,38,J_),(38,99,end)]
def frame(t):
    for a,b,f in SHOTS:
        if a<=t<b: break
    fr=f(t)
    for spk,s,t0,t1 in S.SUBS: S.sub(fr,t,spk,s,t0,t1)
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        ts=[1,2.5,4.5,6,6.75,8.2,10.25,11.7,16,18.7,21,24,28,30.8,33.5,35.5]
        tl=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in ts]
        cv2.imwrite('sheet.jpg',np.vstack([np.hstack(tl[i:i+4]) for i in range(0,16,4)]))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-vf','scale=1080:1920','-c:v','libx264','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
