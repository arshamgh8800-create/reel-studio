K,S,SD,H,T,TD,N,SH,W="#0E0B0A","#D59C70","#A96F4B","#5A3D31","#3F6B73","#4A7C85","#26345A","#4A2F25","#F3E7C6"
o=[]
def P(d,f,w=7): return f'<path d="{d}" fill="{f}" stroke="{K}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def put(x,y,label,body,pivots=(),s=1,ly=150):
    dots="".join(f'<circle cx="{a}" cy="{b}" r="10" fill="#E8321E" stroke="#fff" stroke-width="3"/>' for a,b in pivots)
    o.append(f'<g transform="translate({x} {y}) scale({s})">{body}{dots}</g><text x="{x}" y="{y+ly}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="24" fill="{K}">{label}</text>')
def title(y,t): o.append(f'<text x="50" y="{y}" font-family="Montserrat" font-weight="900" font-size="38" fill="#D9482B">{t}</text>')
def eye(x,y,sc=1,f=1): return f'<g transform="translate({x} {y}) scale({sc*f} {sc})">{P("M-28 -8Q0 -24 28 -14Q18 14 -6 14Q-24 10 -28 -8Z",W,5)}<circle cx="0" cy="-2" r="9" fill="{K}"/></g>'
ear=lambda x: P(f"M{x} -15q-28 -8 -24 22q6 24 30 16Z" if x<0 else f"M{x} -15q28 -8 24 22q-6 24 -30 16Z",S,6)
neck=P("M-30 60L-32 122H32L30 60Z",SD)
front=neck+ear(-75)+ear(75)+P("M-78 -70H78L68 30L30 80L0 96L-30 80L-68 30Z",S)+eye(-33,-5)+eye(33,-5,1,-1)+P("M2 -2L-10 42L12 46","none",6)+P("M-22 64H22","none",6)+P("M-90 -5L-105 -80L-75 -70L-92 -125L-45 -105L-35 -145L0 -105L40 -140L48 -100L98 -115L78 -72L100 -70L88 -5L72 -50L25 -68L0 -38L-20 -68L-72 -42Z",H)
three=neck+ear(-68)+P("M-70 -70H72L76 0L92 28L68 36L44 80L14 94L-30 70L-62 30Z",S)+eye(-4,-6)+eye(52,-6,.8,-1)+P("M32 -2L42 42L22 46","none",6)+P("M6 66H48","none",6)+P("M-80 0L-108 -55L-80 -65L-100 -118L-52 -105L-45 -142L-8 -108L30 -140L40 -100L92 -118L72 -78L98 -62L78 -20L64 -52L28 -68L8 -40L-16 -66L-52 -40L-48 5Z",H)
side=neck+P("M-60 -80L58 -82L70 -25L112 22L70 34L74 70L34 80L-26 62Z",S)+eye(32,-10,.85)+P("M38 56H68","none",6)+P("M-64 62L-92 -30L-112 -75L-70 -75L-88 -128L-30 -105L-14 -148L20 -108L70 -132L64 -98L104 -84L60 -64L0 -62L-24 -30L-22 40Z",H)+f'<g transform="translate(-28 4)">{ear(8)}</g>'
title(60,"1. HEADS")
for x,l,b in [(200,"FRONT",front),(540,"3/4",three),(880,"SIDE",side)]: put(x,240,l,b,[(0,100)])
title(465,"2. EYES + MOUTHS")
brow=lambda a,b: P(f"M-58 {a}L-10 {b}M10 {b}L58 {a}","none",9)
eyes=[("OPEN",eye(-34,0)+eye(34,0,1,-1)+brow(-30,-30)),("BLINK",P("M-60 0H-10M10 0H60","none",8)+brow(-28,-28)),("LOOK UP",eye(-34,0)+eye(34,0,1,-1).replace('cy="-2"','cy="-12"')+brow(-42,-38)),("TIRED",eye(-34,0)+eye(34,0,1,-1)+P("M-66 -10H-4M4 -10H66","none",11))]
for i,(l,b) in enumerate(eyes): put(160+i*253,560,l,b,ly=60)
mouths=[("NEUTRAL",P("M-35 0H35","none",9)),("SMILE",P("M-38 -8Q0 26 38 -8","none",9)),("OPEN",P("M-34 -6Q0 -22 34 -6Q16 36 -16 36Z","#4E2117")),("HMM",P("M-32 8Q-8 -12 6 2Q18 12 36 -4","none",9))]
for i,(l,b) in enumerate(mouths): put(160+i*253,720,l,b,ly=75)
title(930,"3. HANDS")
def finger(x1,y1,x2,y2,w=24): return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{K}" stroke-width="{w+12}" stroke-linecap="round"/><path d="M{x1} {y1}L{x2} {y2}" stroke="{S}" stroke-width="{w}" stroke-linecap="round"/>'
palm=P("M-38 -10Q-42 50 -12 56H28Q48 40 42 -10Z",S)
put(200,1050,"OPEN",finger(-28,0,-38,-72)+finger(-5,-5,-7,-90)+finger(19,-5,23,-84)+finger(36,10,52,-54)+finger(-32,28,-72,0)+palm,[(8,50)])
put(540,1050,"FIST",P("M-45 -30Q0 -55 45 -30L48 30Q30 60 -20 55L-48 25Z",S)+P("M-18 -36V-8M8 -40V-12M32 -34V-8M-46 6Q-10 -6 12 16","none",6),[(0,52)])
put(880,1050,"CHIN / THINK",finger(8,-10,34,-78)+P("M-42 -22Q0 -40 40 -14L42 34Q20 58 -18 52L-46 22Z",S)+finger(-30,0,8,-20,20)+P("M2 8Q22 2 36 12M0 28Q20 22 34 32","none",6),[(-8,50)])
title(1260,"4. BODY + LIMBS")
def seg(a,b,L,c): return f'<path d="M0 {-L/2}L0 {L/2}" stroke="{K}" stroke-width="{a+14}" stroke-linecap="round"/><path d="M0 {-L/2}L0 {L/2}" stroke="{c}" stroke-width="{a}" stroke-linecap="round"/>'
put(230,1450,"TORSO",P("M-70 -110Q0 -145 70 -110L84 100Q0 130 -84 100Z",T)+P("M-30 -128Q0 -100 30 -128","none"),[(-58,-96),(58,-96),(0,-128),(0,104)])
for x,l,w,L,c in [(470,"UPPER ARM",50,165,TD),(620,"FOREARM",44,160,TD),(780,"THIGH",70,210,N),(930,"SHIN",58,210,N)]: put(x,1440,l,seg(w,w,L,c),[(0,-L/2),(0,L/2)],.85)
put(300,1720,"SHOE L",P("M-60 -10Q0 -40 66 10L62 36L-62 34Z",SH),[(-30,-8)])
put(780,1720,"SHOE R",f'<g transform="scale(-1 1)">{P("M-60 -10Q0 -40 66 10L62 36L-62 34Z",SH)}</g>',[(30,-8)])
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920"><rect width="1080" height="1920" fill="#EBDDBB"/>{"".join(o)}</svg>'
import os; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"sam_parts.png")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});g.set_content(f'<body style="margin:0">{svg}</body>');g.screenshot(path=OUT)
