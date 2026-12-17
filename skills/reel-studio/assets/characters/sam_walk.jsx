import React from "react";
import {registerRoot,Composition,AbsoluteFill,useCurrentFrame,interpolate,Easing} from "remotion";
const K="#0E0B0A";
const P=({d,f,w=8,...r})=><path d={d} fill={f} stroke={K} strokeWidth={w} strokeLinejoin="round" strokeLinecap="round" {...r}/>;
const ik=(a,t,l1,l2,s)=>{let dx=t[0]-a[0],dy=t[1]-a[1],d=Math.min(Math.hypot(dx,dy),l1+l2-1);
 const base=Math.atan2(dy,dx), A=Math.acos(Math.max(-1,Math.min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))));
 const j=[a[0]+l1*Math.cos(base+s*A),a[1]+l1*Math.sin(base+s*A)];
 return [a,j,[a[0]+d*Math.cos(base),a[1]+d*Math.sin(base)]];};
const Limb=({p,w,c})=>{const d="M"+p.map(q=>q.join(" ")).join("L");return <><path d={d} fill="none" stroke={K} strokeWidth={w+18} strokeLinecap="round" strokeLinejoin="round"/><path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round"/></>};
const E=Easing.inOut(Easing.cubic);
const t=(s,a,b,x,y,e=E)=>interpolate(s,[a,b],[x,y],{extrapolateLeft:"clamp",extrapolateRight:"clamp",easing:e});
const mix=(a,b,k)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k];
const Scene=()=>{
 const f=useCurrentFrame(), n=Math.floor(f/2.5), s=n/12; // drawn on 12 fps
 // walk in (0-3.2s), turn (3.3-3.8), sit (4-5.4), think (5.8+)
 const w=t(s,0,3.2,0,1,Easing.linear), hx=s<3.2?1230-750*w:t(s,3.8,5.4,480,400);
 const dir=s<3.45?-1:s<3.55?-.55:s<3.65?.55:1;
 const walking=s<3.2, cyc=w*2, amp=t(s,2.8,3.2,1,0);
 const foot=o=>{const u=(cyc+o)%1, L=188; const x=u<.5?L/2-L*u*2:-L/2+L*(u-.5)*2; const lift=u<.5?0:Math.sin((u-.5)*2*Math.PI)*70; return [x*amp+(o?-22:22)*(1-amp),-lift*amp];};
 const sit=t(s,4.1,5.3,0,1), think=t(s,5.7,6.8,0,1);
 const bob=walking?Math.abs(Math.sin(cyc*2*Math.PI))*18*amp:0;
 const hip=[0,1095-bob+sit*175];
 const lean=(walking?6:0)+Math.sin(sit*Math.PI)*28+think*17;
 const r=lean*Math.PI/180, sh=[hip[0]+Math.sin(r)*285,hip[1]-Math.cos(r)*285];
 const leg=o=>{const ft=foot(o), a=walking?[ft[0],1480+ft[1]]:[(o?-22:22)+sit*(o?185:235),1480]; return ik(hip,a,212,212,-1);};
 const arm=(o,front)=>{const sw=Math.sin((cyc+o)*2*Math.PI)*95*amp;
  let h=[sh[0]+(walking?sw:0)+12,sh[1]+288-Math.abs(walking?sw:0)*.25];
  h=mix(h,[hip[0]+165+(front?0:-25),hip[1]-35],sit);
  const tap=(s>7.6&&s<8.8&&n%3===0)?-9:0;
  if(front) h=mix(h,[sh[0]+108,sh[1]-10+tap],think);
  return ik(sh,h,165,160,1);};
 const shoe=p=><P d={`M${p[0]-34} ${p[1]-16}Q${p[0]+20} ${p[1]-38} ${p[0]+78} ${p[1]+2}L${p[0]+74} ${p[1]+24}L${p[0]-36} ${p[1]+22}Z`} f="#4A2F25"/>;
 const L1=leg(.5), L2=leg(0), A1=arm(.0,false), A2=arm(.5,true);
 const headTilt=think*(-9)+(s>8.6?t(s,8.6,9.1,0,-6):0);
 const blink=[5.5,7.4,9.3].some(b=>s>=b&&s<b+.16);
 const look=think*(s<8.2?1:t(s,8.2,8.6,1,.2));
 const bubble=t(s,7,7.5,0,1,Easing.bezier(.2,1.7,.4,1));
 const zoom=t(s,5,10,1,1.16);
 const cap=s<1?"":s<3.3?"Sam walks in.":s<5.6?"He sits down.":s<7.2?"Time to work...":s<8.8?"But first...":"...tomorrow?";
 return <AbsoluteFill style={{background:K}}><svg viewBox="0 0 1080 1920" width="1080" height="1920">
  <defs>
   <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#152039"/><stop offset="1" stopColor="#345378"/></linearGradient>
   <radialGradient id="lamp"><stop offset="0" stopColor="#FFDE7A" stopOpacity=".55"/><stop offset="1" stopColor="#FFDE7A" stopOpacity="0"/></radialGradient>
   <filter id="ink" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence baseFrequency=".018" numOctaves="2" seed={3+(n%3)}/><feDisplacementMap in="SourceGraphic" scale="7"/></filter>
   <filter id="grain"><feTurbulence baseFrequency=".7" numOctaves="2" seed={n}/><feColorMatrix type="saturate" values="0"/></filter>
  </defs>
  <g transform={`translate(460 1000) scale(${zoom}) translate(-460 -1000)`}>
   <rect x="-200" y="-200" width="1480" height="2320" fill="url(#wall)"/>
   <g filter="url(#ink)">
    <P d="M650 260L990 270L985 750L655 745Z" f="#22385C" w={16}/><circle cx="880" cy="390" r="65" fill="#F3E7C6"/><P d="M820 265V745M650 505H990" f="none" w={16}/>
    <g transform="translate(230 390)"><circle r="120" fill="#D9482B" stroke={K} strokeWidth="12"/><circle r="94" fill="#EBDDBB" stroke={K} strokeWidth="7"/><path d="M0 0V-58" stroke={K} strokeWidth="12" transform={`rotate(${s*36})`}/><path d="M0 0H44" stroke={K} strokeWidth="14"/></g>
    <P d="M-200 1490H1280V2120H-200Z" f="#59392C" w={14}/><P d="M-200 1620H1280M-200 1770H1280" f="none" w={5} opacity=".5"/>
    <ellipse cx={hx} cy="1505" rx="170" ry="28" fill={K} opacity=".45"/>
    {/* chair */}
    <P d="M235 930L280 930L305 1330L260 1330Z" f="#8E5A40"/><P d="M250 1310H520L515 1355H255Z" f="#A86C48"/><P d="M270 1355L255 1500H290L305 1355ZM470 1355L485 1500H520L505 1355Z" f="#6B4A3A"/>
    <g transform={`translate(${hx} 0) scale(${dir} 1)`}>
     <Limb p={L1} w={66} c="#18223A"/>{shoe(L1[2])}
     <Limb p={A1} w={50} c="#264A53"/><circle cx={A1[2][0]} cy={A1[2][1]} r="31" fill="#9C6444" stroke={K} strokeWidth="8"/>
     <Limb p={[hip,sh]} w={138} c="#3F6B73"/>
     <Limb p={L2} w={72} c="#26345A"/>{shoe(L2[2])}
     <g transform={`translate(${sh[0]} ${sh[1]-28}) rotate(${headTilt+lean*.35})`}>
      <P d="M-32 10L-28 -70H34L38 10Z" f="#A96F4B"/>
      <P d="M-105 -250L70 -255L88 -175L150 -112L88 -96L96 -42L40 -28L-40 -62Z" f="#D59C70" w={10}/>
      <P d="M-112 -60L-145 -190L-175 -250L-118 -255L-140 -330L-60 -300L-35 -385L15 -310L90 -350L80 -285L135 -262L70 -232L0 -238L-35 -180L-30 -110Z" f="#5A3D31" w={10}/>
      <P d="M-62 -170Q-30 -195 -22 -150Q-28 -118 -55 -128Z" f="#C98F65"/>
      {blink?<P d="M28 -168H76" f="none" w={9}/>:<><P d="M24 -184L82 -180L70 -148L34 -150Z" f="#F3E7C6" w={6}/><circle cx={60+look*5} cy={-163-look*9} r="11" fill={K}/></>}
      <P d={`M18 ${-202-look*8}L90 ${-205-look*14}`} f="none" w={12}/><P d="M48 -74L86 -80" f="none" w={8}/>
     </g>
     <Limb p={A2} w={54} c="#4A7C85"/>
     <g transform={`translate(${A2[2][0]} ${A2[2][1]})`}><circle r="33" fill="#D59C70" stroke={K} strokeWidth="8"/>{think>.6&&<Limb p={[[0,-18],[24,-40]]} w={16} c="#D59C70"/>}</g>
    </g>
   </g>
   <circle cx="720" cy="980" r="620" fill="url(#lamp)" opacity=".5" style={{mixBlendMode:"screen"}}/>
   <g transform={`translate(755 560) scale(${bubble})`} filter="url(#ink)">
    <circle cx="-190" cy="200" r="20" fill="#EBDDBB" stroke={K} strokeWidth="7"/><circle cx="-135" cy="140" r="34" fill="#EBDDBB" stroke={K} strokeWidth="7"/>
    <ellipse cx="30" cy="0" rx="190" ry="150" fill="#EBDDBB" stroke={K} strokeWidth="10"/>
    {s<8.8?<g><P d="M-25 -95H85V95H-25Z" f="#26345A"/><P d="M-10 -72H70V62H-10Z" f="#F4C543" w={5}/><P d="M17 -35L52 -5L17 25Z" f="#D9482B" w={5}/></g>
     :<text x="30" y="55" textAnchor="middle" fontFamily="Montserrat" fontWeight="900" fontSize="160" fill="#D9482B">?</text>}
   </g>
  </g>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".15" style={{mixBlendMode:"overlay"}}/>
  <text x="540" y="1690" textAnchor="middle" fontFamily="Montserrat" fontWeight="900" fontSize="96" fill="#F4C543" stroke={K} strokeWidth="22" paintOrder="stroke">{cap.toUpperCase()}</text>
 </svg></AbsoluteFill>};
registerRoot(()=><Composition id="w" component={Scene} durationInFrames={300} fps={30} width={1080} height={1920}/>);
