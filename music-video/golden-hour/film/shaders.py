"""GLSL for the Golden Hour renderer. Everything is a pure function of the scene and the time: no random numbers per frame, so nothing can flicker."""
from geo import MATS, MI, hexc
V = lambda h, k=1.: 'vec3(%.5f,%.5f,%.5f)' % tuple(x * k for x in hexc(h)); D = lambda h: 'vec3(%.4f,%.4f,%.4f)' % tuple(int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
arr = lambda n, cs: f'const vec3 {n}[{len(cs)}]=vec3[]({",".join(V(c) for c in cs)});'
DEFS = ''.join(f'#define M_{n} {i}\n' for i, n in enumerate(MATS)); HEAD = '#version 430\n' + DEFS
PALS = arr('WALL', ['#e8c98d', '#c77f45', '#f2dfb4', '#a65a35', '#d9a45a', '#8c5a6e', '#efd09a', '#b9683c', '#e3b877', '#6d4a78', '#f0d7a4', '#cf8a4e']) + arr('ROOF', ['#b4472a', '#8a3226', '#d06a33', '#5a2f4d', '#a63d2a', '#c9582c', '#3d2a55', '#97402b']) + arr('SHUT', ['#2f5d6e', '#7a2f3a', '#3b3a7a', '#c9762f', '#56703f']) + arr('TILE', ['#d9b98a', '#c89f78', '#e6cfa2', '#b98a72', '#cdaa90', '#a87c7a', '#dcc096', '#8f6a80']) + arr('CLOTH', ['#e8b33a', '#d8432a', '#f3e2bb', '#3f3aa0', '#ee7d2c', '#7a4aa8', '#2f7f8a']) + arr('LEAF', ['#5f7a34', '#7d9440', '#3c5a3a', '#94a048', '#4a4a6a']) + arr('GREEN', ['#4a5a2f', '#5f6b34', '#2f3f3a', '#6d5a34', '#3c2f55', '#74803c']) + arr('SEAC', ['#1d2270', '#2a2f94', '#3b2a86', '#171a55', '#2b4aa8', '#4a3596', '#101240', '#233a8c', '#5b45a8']) + arr('SUNP', ['#ffd23f', '#ffab2e', '#ff7a1f', '#ffe48a', '#f2531f', '#ffc24a', '#ff9430', '#fff0b0']) + 'const float SUNE[8]=float[](2.4,1.9,1.6,2.9,1.35,2.2,1.8,3.2);' + arr('GLS', ['#ffe08a', '#ffb83a', '#ff8a2e', '#f2553f', '#c24a9a', '#7a4ad0', '#3f5ae0', '#2fa0e8']) + arr('SHARD', ['#ffd23f', '#ff9a2e', '#ff5a2a', '#fff0b8', '#ffb83a', '#c05ae0'])
# hero palette slots (uniform, so other dancers can wear other colours)
HP = ['indigo', 'cream', 'gold', 'orange', 'red', 'char', 'skin', 'lips', 'hair0', 'hair1', 'hair2', 'hair3', 'shell', 'pad', 'dark', 'ring', 'frame', 'lens', 'sole', 'cap']
HPAL = dict(indigo='#2c2a78', cream='#f4e2bd', gold='#f3b32c', orange='#ea6a24', red='#d5402a', char='#1d1826', skin='#9c5a36', lips='#7c3b2c', hair0='#150e22', hair1='#2c1a3e', hair2='#e2701f', hair3='#ffc53d', shell='#f6e4bf', pad='#1b1524', dark='#231a33', ring='#ff8a1f', frame='#d99a2b', lens='#ff9a3a', sole='#f7ead0', cap='#170f22')
HDEF = ''.join(f'#define P_{n} PAL[{i}]\n' for i, n in enumerate(HP))
MATERIAL = PALS + '\n' + HDEF + '''
uniform vec3 PAL[20]; uniform sampler3D NZ; uniform sampler2D EMB; uniform float PULSE, RING, LITK, TIME, PANEL, BULBK, GLASSK; uniform vec4 LW; vec3 WPOS;
float lwave(){ return LW.z<0.?1.:clamp((LW.z-length(WPOS.xy-LW.xy))/max(LW.w,.01),0.,1.); }
float nz(vec3 p){ return texture(NZ,p).r; }
float paint(vec3 p){ return .80+.38*clamp((nz(p*vec3(.178,.178,.62))-.3)/.4,0.,1.); }
// rows of clay tiles on a roof plane; fades out before it gets smaller than a few pixels
float tiles(vec3 p,vec3 n){ vec3 d=normalize(vec3(n.xy*n.z,-(1.-n.z*n.z))+1e-5); vec3 s=cross(n,d); float v=dot(p,d)/.46,u=dot(p,s)/.34; float w=max(fwidth(v),fwidth(u)); float r=floor(v); float a=smoothstep(0.,.16,fract(v))*smoothstep(1.,.9,fract(v)); float b=smoothstep(0.,.10,abs(fract(u+.5*mod(r,2.))-.5)); float t=.62+.38*a*mix(1.,b,.6); t*=.90+.20*fract(sin(dot(vec2(r,floor(u+.5*mod(r,2.))),vec2(12.99,78.23)))*43758.5); return mix(t,.86,smoothstep(.12,.40,w)); }
float brick(vec3 p,vec3 n){ vec3 t=normalize(cross(n,vec3(0,0,1))+1e-5); float v=p.z/.20,u=dot(p,t)/.44; float w=max(fwidth(v),fwidth(u)); float r=floor(v); float a=smoothstep(.0,.10,fract(v))*smoothstep(1.,.90,fract(v)),b=smoothstep(0.,.05,fract(u+.5*mod(r,2.)))*smoothstep(1.,.95,fract(u+.5*mod(r,2.))); float m=smoothstep(.60,.66,nz(p*vec3(.10,.10,.13)+.37)); return mix(1.,.70+.30*a*b,m*(1.-smoothstep(.15,.45,w))); }
void material(int m,float r,vec2 uv,float ex,vec3 p,vec3 n,float ir,out vec3 c,out float e){
  e=0.; c=vec3(.5);
  if(m==M_wallA) c=WALL[int(ir*11.99)]*paint(p)*brick(p,n);
  else if(m==M_wallB) c=(WALL[int(ir*11.99)]*.385+@T1@*.45)*paint(p)*brick(p,n);
  else if(m==M_wallC) c=WALL[int(ir*11.99)]*1.12*paint(p)*brick(p,n);
  else if(m==M_roofA) c=ROOF[int(fract(ir*7.31)*7.99)]*paint(p)*(abs(n.z)>.2&&abs(n.z)<.985?tiles(p,n):1.);
  else if(m==M_roofB) c=(ROOF[int(fract(ir*7.31)*7.99)]*.407+@T2@*.45)*paint(p)*(abs(n.z)>.2&&abs(n.z)<.985?tiles(p,n):1.);
  else if(m==M_trim) c=@TRIM@; else if(m==M_pane){ float h=fract(sin(dot(floor(p*1.1)+floor(ir*997.),vec3(12.9898,78.233,37.719)))*43758.5453); float on=clamp((PANEL*lwave()*1.15-h)*7.,0.,1.); c=mix(@PANE@,mix(@LIT@,vec3(1.,.62,.30),fract(h*7.7)),on); e=2.6*on*(.6+.8*fract(h*13.3)); } else if(m==M_cream) c=@CREAM@*paint(p);
  else if(m==M_lit){ float k=LITK*mix(1.,lwave(),step(0.,LW.z)); c=mix(@PANE@,@LIT@,clamp(k*2.,0.,1.)); e=2.2*k*(.55+.75*nz(floor(p*.9)*.137)); }
  else if(m==M_shut) c=SHUT[int(fract(ir*3.7)*4.99)]*paint(p);
  else if(m==M_tile) c=TILE[int(r*7.99)]*paint(p*1.3); else if(m==M_cloth) c=CLOTH[int(r*6.99)]*paint(p*1.5); else if(m==M_leaf) c=LEAF[int(r*4.99)]; else if(m==M_pot) c=@POT@*paint(p*2.);
  else if(m==M_bulb){ float k=BULBK*lwave(); c=mix(vec3(.20,.12,.10),@BULB@,clamp(k,0.,1.)); e=7.*k; }
  else if(m==M_land){ c=uv.x<.6?@SAND2@:(uv.x<5.6?@SAND@:@SOIL@); c*=paint(p*.7); }
  else if(m==M_green) c=GREEN[int(fract(ir*5.99+r*.35)*5.99)]*paint(p);
  else if(m==M_sea) c=SEAC[int(r*8.99)]; else if(m==M_sun){ int i=int(r*7.99); c=SUNP[i]; e=SUNE[i]; } else if(m==M_lead){ c=@LEAD@; e=1.; }
  else if(m==M_shard){ c=SHARD[int(r*5.99)]; e=2.0; } else if(m==M_bird) c=@BIRD@; else if(m==M_core){ c=@CORE@; e=14.; }
  else if(m==M_paint) c=vec3(uv,r);
  else if(m==M_glass||m==M_x26){ int i=int(r*7.99); c=GLS[i]*(m==M_x26?.82:1.); e=uv.x*GLASSK; } else if(m==M_x27){ c=vec3(uv,r); e=GLASSK*2.2; } else if(m==M_x28) c=vec3(uv,r)*paint(p*1.6);
  else if(m==M_skin) c=mix(P_skin,P_lips,ex);
  else if(m==M_eyeW) c=@EYEW@; else if(m==M_iris) c=@IRIS@; else if(m==M_pupil) c=@PUPIL@; else if(m==M_hair_dark) c=P_hair0; else if(m==M_cap) c=P_cap;
  else if(m==M_hair) c=r<.5?mix(P_hair0,P_hair1,r*2.):(r<.72?mix(P_hair1,P_hair2,(r-.5)/.22):mix(P_hair2,P_hair3,(r-.72)/.28));
  else if(m==M_jbody){ vec2 q=vec2(r,uv.x-1.262)/.37+.5; vec4 t=(q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.)?textureGrad(EMB,vec2(q.x,1.-q.y),dFdx(q),dFdy(q)):vec4(0); float f=t.a*uv.y; c=mix(P_indigo,t.rgb,f); e=f*PULSE; }
  else if(m==M_sleeve){ float d=abs(r-.47); c=d<.055?P_gold:(d<.115?P_indigo:P_cream); }
  else if(m==M_rib){ float y=uv.x; c=abs(y-.64)<.07?P_cream:(abs(y-.34)<.10?P_gold:P_indigo); }
  else if(m==M_pants){ float x=abs(r); c=x<.055?P_orange:(x<.20?P_gold:P_char); }
  else if(m==M_rib2) c=P_gold; else if(m==M_pcuff) c=P_char*.7; else if(m==M_sock) c=P_cream; else if(m==M_zip) c=P_frame;
  else if(m==M_sh_sole||m==M_sh_toecap||m==M_sh_tongue||m==M_sh_laces) c=P_sole; else if(m==M_sh_upper) c=P_red; else if(m==M_sh_heelcap||m==M_sh_strap) c=P_indigo; else if(m==M_sh_flash) c=P_gold;
  else if(m==M_hp_shell) c=P_shell; else if(m==M_hp_pad) c=P_pad; else if(m==M_hp_dark) c=P_dark; else if(m==M_hp_ring){ c=P_ring; e=RING; } else if(m==M_frame) c=P_frame; else if(m==M_lens) c=P_lens;
}
'''
for k, h in dict(T1='#5a3a7a', T2='#4a2a68', TRIM='#2a1c30', PANE='#241a3a', CREAM='#f3e2bb', LIT='#ffb244', POT='#b8522e', BULB='#ffb84a', SAND2='#c9a878', SAND='#f0d9a2', SOIL='#5b4630', LEAD='#1a0a12', BIRD='#1c1026', CORE='#ffd05a', EYEW='#efe6dc', IRIS='#3a1c10', PUPIL='#050304').items(): MATERIAL = MATERIAL.replace(f'@{k}@', V(h))
OCT = '''
vec2 octe(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); return n.z>=0.?n.xy:(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); }
vec3 octd(vec2 e){ vec3 n=vec3(e,1.-abs(e.x)-abs(e.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); return normalize(n); }
'''
VW = HEAD + '''in vec3 p; in vec3 n; in vec4 a; in vec4 i0; in vec4 i1; in vec4 i2; in vec4 ia; uniform mat4 VP,VPA,VPB; out vec3 ca,cb; out vec3 wp,ap,nn; flat out vec2 mr; out vec2 uv; flat out vec4 ii;
void main(){ vec4 q=vec4(p,1); wp=vec3(dot(i0,q),dot(i1,q),dot(i2,q)); vec3 r0=i0.xyz,r1=i1.xyz,r2=i2.xyz; vec3 s=vec3(dot(vec3(r0.x,r1.x,r2.x),vec3(r0.x,r1.x,r2.x)),dot(vec3(r0.y,r1.y,r2.y),vec3(r0.y,r1.y,r2.y)),dot(vec3(r0.z,r1.z,r2.z),vec3(r0.z,r1.z,r2.z))); vec3 m=n/s; nn=vec3(dot(r0,m),dot(r1,m),dot(r2,m)); ap=p*ia.z; mr=a.xy; uv=a.zw; ii=ia; ca=(VPA*vec4(wp,1)).xyw; cb=(VPB*vec4(wp,1)).xyw; gl_Position=VP*vec4(wp,1); }'''
VH = HEAD + '''in vec3 p; in vec3 n; in vec3 p1; in vec3 n1; in vec4 a; in vec4 r; uniform mat4 VP,VPA,VPB; out vec3 ca,cb; uniform float MIX; out vec3 wp,ap,nn; flat out vec2 mr; out vec2 uv; flat out vec4 ii; out float rr; uniform float IDB;
void main(){ wp=mix(p,p1,MIX); nn=mix(n,n1,MIX); ap=r.xyz; mr=a.xy; rr=a.y; uv=a.zw; ii=vec4(0,r.w+IDB,1,0); ca=(VPA*vec4(p,1)).xyw; cb=(VPB*vec4(p1,1)).xyw; gl_Position=VP*vec4(wp,1); }'''
FG = HEAD + OCT + MATERIAL + '''in vec3 ca,cb; uniform vec2 RES; in vec3 wp,ap,nn; flat in vec2 mr; in vec2 uv; flat in vec4 ii; #RR#
uniform vec3 EYE,FWD; uniform float ZCLIP; layout(location=0) out vec4 g0; layout(location=1) out vec4 g1; layout(location=2) out vec4 g2;
void main(){ int m=int(mr.x+.5); vec3 v=wp-EYE; vec3 n=normalize(nn); if(dot(n,v)>0.&&#FLIP#) n=-n; vec3 c; float e; WPOS=wp; material(m,#R#,uv,uv.y,ap,n,ii.x,c,e); g0=vec4(sqrt(clamp(c,0.,1.)),sqrt(clamp(e/16.,0.,1.))); g1=vec4(octe(n),dot(v,FWD),ii.y+1024.*float(m)); vec2 vv=clamp((cb.xy/max(cb.z,.03)-ca.xy/max(ca.z,.03))*RES*.5,-900.,900.); g2=vec4(ap,uintBitsToFloat(packHalf2x16(vv))); }'''
FGW = FG.replace('#RR#', '').replace('#R#', 'mr.y').replace('#FLIP#', 'true'); FGH = FG.replace('#RR#', 'in float rr;').replace('#R#', 'rr').replace('#FLIP#', 'dot(n,v)>.25*length(v)')
FD = HEAD + 'void main(){}'
SKYF = '''
uniform vec3 SUND,SKYC[7]; uniform float SKYP[7],SKYG,STARK,STARP; uniform sampler2D SKY,SUNT; uniform vec3 SUNO,SUNX,SUNY,SUNF; uniform float SUNR,SUNON;
vec3 ramp(float a){ a=clamp(a,0.,1.); vec3 c=SKYC[0]; for(int i=1;i<7;i++) c=mix(c,SKYC[i],clamp((a-SKYP[i-1])/(SKYP[i]-SKYP[i-1]),0.,1.)); return c; }
vec2 soct(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); return n.z>=0.?n.xy:(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); }
vec3 soctd(vec2 e){ vec3 n=vec3(e,1.-abs(e.x)-abs(e.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); return normalize(n); }
vec3 h32(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yzz)*q.zyx); }
vec3 starlay(vec3 d,float n,float share,float R){ vec2 u=(soct(d)*.5+.5)*n,k=floor(u); vec3 h=h32(k+n*7.); if(h.z>share) return vec3(0); vec3 g=h32(k+n*3.+17.); vec3 s=soctd((k+.28+.44*h.xy)/n*2.-1.); vec3 a=normalize(cross(vec3(.12,.07,1.),s)),b=cross(s,a); vec2 q=vec2(dot(d,a),dot(d,b)); float r=R*(.45+1.1*g.x*g.x*g.x); vec2 w=abs(q); float disc=clamp((r*.42-length(q))/STARP+.5,0.,1.); float sp=clamp((r-(w.x+w.y+7.*sqrt(w.x*w.y)))/(STARP*1.6)+.35,0.,1.); vec3 c=g.y<.5?vec3(1.,.93,.74):(g.y<.8?vec3(.80,.86,1.):vec3(1.,.72,.55)); return c*max(disc,g.x>.55?sp:0.)*(.55+.6*g.z); }
vec3 skycol(vec3 d,float j){ float a=acos(clamp(dot(d,SUND),-1.,1.))/1.75; vec2 s=textureLod(SKY,vec2(atan(d.y,d.x)/6.2831853,asin(clamp(d.z,-1.,1.))/3.1415927+.5),0.).rg; vec3 c=ramp(a+(s.x-.5)*.09*j)*(1.+j*(-.14+.26*clamp((s.y-.3)/.4,0.,1.)))*SKYG; if(STARK>0.&&j>.9){ float up=smoothstep(-.02,.22,d.z); float mw=exp(-pow(dot(d,normalize(vec3(.62,.30,.62)))/.20,2.)); c+=vec3(.20,.13,.34)*mw*STARK*(.35+.65*s.y)*up; vec3 q=starlay(d,26.,.42,.0052)+starlay(d,58.,.30+.3*mw,.0026)*.9+starlay(d,110.,.22+.5*mw,.0014)*.75; c+=q*STARK*up*1.6; } return c; }
// the shattered sun seen along a ray (for reflections); lod blurs it
vec4 sunray(vec3 p,vec3 d,float lod){ float k=dot(d,SUNF); if(k>-.02||SUNON<.5) return vec4(0); float t=dot(SUNO-p,SUNF)/k; vec3 q=p+d*t-SUNO; vec2 u=vec2(dot(q,SUNX),dot(q,SUNY))/(SUNR*5.2)+.5; if(t<0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec4(0); return textureLod(SUNT,u,lod); }
'''
FQ = 'in vec2 q; void main(){ gl_Position=vec4(q,0,1); }'
VQ = '#version 430\nin vec2 q; void main(){ gl_Position=vec4(q,0,1); }'
SHADE = HEAD + OCT + SKYF + '''
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3; uniform mat4 VPA,VPB; uniform vec2 CLIPY;
uniform sampler2D G0,G1,G2,REFL; uniform sampler2DShadow S0,S1; uniform mat4 L0,L1; uniform sampler3D NZ;
uniform vec3 EYE,FWD,RGT,UPV; uniform vec2 RES,JIT,TT; uniform float WGT,PXS; uniform int SUB;
uniform vec3 KDIR,KCOL,AMB0,AMB1,FDIR[4],FCOL[4],PPOS[4],PCOL[4]; uniform int NF,NP; uniform float AOR,BOUNCE,LENSM; uniform vec2 S0R;
uniform float HAZE,FOGD,HX,ZF,RAYK; uniform vec2 SUNS; uniform vec3 FOGW,FOGC; uniform float DOTP,DOTK,HATK,INKK; uniform vec3 LCU[2],LCX,LCZ; uniform float LCR,TEX;
const vec3 LUM=vec3(.2126,.7152,.0722);
float ss(float x,float a,float b){ float t=clamp((x-a)/(b-a),0.,1.); return t*t*(3.-2.*t); }
vec3 srgb(vec3 c){ return mix(1.055*pow(max(c,1e-6),vec3(1./2.4))-.055,12.92*c,lessThanEqual(c,vec3(.0031308))); }
vec3 tone(vec3 c){ float m=max(c.r,max(c.g,c.b))+1e-6; float k=m<.72?m:.72+.28*(1.-exp(-(m-.72)/.55)); c*=k/m; c+=(vec3(1,.97,.86)-c)*ss(m,2.2,9.)*.55; return srgb(c); }
vec3 rayat(vec2 px){ vec2 nd=(px-JIT)/RES*2.-1.; return FWD+RGT*nd.x*TT.x+UPV*nd.y*TT.y; }
// half-tone printed on the surface itself: the dots keep their place on the object and split/merge smoothly with distance
float dots(vec2 u,float s,float d,float aa){ if(d<=.004) return 0.; float l=log2(s),k=floor(l),f=l-k,S=exp2(k); vec2 p=u/(2.*S); float r1=S*sqrt(d/3.14159*(1.-f)),r0=S*sqrt(d/3.14159*(1.+3.*f)); vec2 q=abs(fract(p+.5)-.5)*2.*S; float m=(r0-length(q))/aa+.5; q=abs(fract(p+vec2(0,.5))-.5)*2.*S; float c=(r1-length(q))/aa+.5; q=abs(fract(p+vec2(.5,0))-.5)*2.*S; c=max(c,(r1-length(q))/aa+.5); q=abs(fract(p)-.5)*2.*S; c=max(c,(r1-length(q))/aa+.5); if(r1<aa*.5) c=min(c,r1/aa); return clamp(max(m,c),0.,1.); }
float lines(float u,float s,float d,float aa){ if(d<=.01) return 0.; float l=log2(s),k=floor(l),f=l-k,S=exp2(k); float p=u/(2.*S); float w1=S*.5*d*(1.-f),w0=S*.5*d*(1.+f); float a=abs(fract(p+.5)-.5)*2.*S,b=abs(fract(p)-.5)*2.*S; return clamp(max((w0-a)/aa+.5,min((w1-b)/aa+.5,2.*w1/aa)),0.,1.); }
mat2 rt(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float shadow(vec3 P,vec3 N,float nl){ float s=1.; vec3 q=P+N*S0R.x*2.2; vec4 a=L0*vec4(q,1); vec3 u=a.xyz*.5+.5; vec2 e=abs(u.xy-.5); float j=float(SUB)*2.39996; vec2 o=vec2(cos(j),sin(j));
  if(max(e.x,e.y)<.49&&u.z<1.){ float t=1.2/float(textureSize(S0,0).x); s=.25*(texture(S0,vec3(u.xy+o*t,u.z))+texture(S0,vec3(u.xy-o*t,u.z))+texture(S0,vec3(u.xy+o.yx*vec2(-t,t),u.z))+texture(S0,vec3(u.xy+o.yx*vec2(t,-t),u.z))); }
  q=P+N*S0R.y*1.8; a=L1*vec4(q,1); u=a.xyz*.5+.5; e=abs(u.xy-.5); if(max(e.x,e.y)<.495&&u.z<1.){ float t=1.1/float(textureSize(S1,0).x); s=min(s,.5*(texture(S1,vec3(u.xy+o*t,u.z))+texture(S1,vec3(u.xy-o*t,u.z)))); } return s; }
bool ishero(int m){ return m>=30; } bool bare(int m){ return m==0||m==M_sea||m==M_sun||m==M_lead||m==M_shard||m==M_bird||m==M_core; }
void main(){
  ivec2 ip=ivec2(gl_FragCoord.xy),mx=ivec2(RES)-1; vec4 g1=texelFetch(G1,ip,0); int code=int(g1.w+.5),mat=code/1024,id=code%1024; float z=g1.z; vec3 ry=rayat(gl_FragCoord.xy),V_=normalize(ry); float px=2.*TT.y/RES.y; vec2 sc=gl_FragCoord.xy; float r=length(sc-SUNS)/RES.y;
  if(gl_FragCoord.y<CLIPY.x||gl_FragCoord.y>CLIPY.y){ bool nr=mat>=30; for(int k=0;k<8&&!nr;k++){ float an=float(k)*.785398; ivec2 q=clamp(ip+ivec2(round(vec2(cos(an),sin(an))*3.*PXS)),ivec2(0),mx); nr=int(texelFetch(G1,q,0).w+.5)/1024>=30; } if(!nr){ o0=o1=o2=o3=vec4(0); return; } }
  bool hero=ishero(mat),sky=mat==0,sea=mat==M_sea,sun=mat==M_sun||mat==M_lead,shd=mat==M_shard||mat==M_core,env=!hero&&!sky&&!sea&&!sun&&!shd; vec3 L=vec3(0),alb=vec3(1),c,P=EYE+ry*z,N=vec3(0,0,1); float S=1.,lo=0.,li=0.,le=0.;
  if(sky){ L=skycol(V_,1.); S=1.; }
  else{ vec4 g0=texelFetch(G0,ip,0); alb=g0.rgb*g0.rgb; float em=g0.a*g0.a*16.; N=octd(g1.xy); vec3 emi=alb*em;
    if(sun||shd) L=emi;
    else{
      // ambient occlusion
      float ao=1.; if(!sea){ float oc=0.,h=fract(52.9829189*fract(dot(vec2(ip%64),vec2(.06711056,.00583715)))+float(SUB)*.618034); float R=hero?AOR*.35:AOR; vec3 t=normalize(abs(N.z)<.9?cross(N,vec3(0,0,1)):cross(N,vec3(1,0,0))),b=cross(N,t); for(int i=0;i<4;i++){ float f=(float(i)+h)/4.,an=(float(i)*2.39996+h*6.2832); float rr=R*(.12+.88*f*f); vec3 d=(t*cos(an)+b*sin(an))*sqrt(f*.92)+N*sqrt(1.-f*.90); vec3 q=P+N*(.004*z*px*400.)+d*rr; vec3 w=q-EYE; float zq=dot(w,FWD); if(zq>.02){ vec2 s2=vec2(dot(w,RGT)/TT.x,dot(w,UPV)/TT.y)/zq; ivec2 pq=ivec2((s2*.5+.5)*RES+JIT); if(pq.x>=0&&pq.y>=0&&pq.x<=mx.x&&pq.y<=mx.y){ float zs=texelFetch(G1,pq,0).z; if(zs>0.) oc+=smoothstep(.0,.02*R+.0015*z,zq-zs)*smoothstep(R*2.6,R*.9,zq-zs); } } } ao=1.-oc/4.; ao=mix(1.,ao,.92); }
      float nl=dot(N,KDIR),sh=nl>-.35?shadow(P,N,nl):0.; vec3 E=mix(AMB0,AMB1,clamp((N.z*.66+.3)/1.3,0.,1.))*ao; E+=BOUNCE*KCOL*(.5-.5*N.z)*ao; vec3 K=KCOL*max(nl,0.)*sh; if(mat==M_skin) K=KCOL*vec3(max((nl+.17)/1.17,0.),max((nl+.09)/1.09,0.),max((nl+.06)/1.06,0.))*mix(sh,1.,.0); E+=K;
      for(int i=0;i<NF;i++) E+=FCOL[i]*max(dot(N,FDIR[i]),0.)*(.35+.65*ao); for(int i=0;i<NP;i++){ vec3 d=PPOS[i]-P; float dd=dot(d,d); E+=PCOL[i]*max(dot(N,d)/sqrt(dd),0.)/(dd+.004); }
      S=dot(E,LUM); if(mat==M_skin) E=mix(E,vec3(S),.36)*.90; L=alb*E+emi; vec3 R=reflect(V_,N); float nv=max(-dot(N,V_),0.);
      if(sea){ float ds=length(P-EYE); vec3 rip=vec3(texture(NZ,vec3(P.xy*.031+vec2(TEX*.12*.010,TEX*.12*.006),TEX*.12*.004)).r-.5,texture(NZ,vec3(P.yx*.043+vec2(.3-TEX*.12*.007,TEX*.12*.009),.5+TEX*.12*.005)).r-.5,0.)*.22*exp(-ds/90.); vec3 n2=normalize(N+rip); R=reflect(V_,n2); R.z=abs(R.z)+.004; R=normalize(R); nv=max(-dot(n2,V_),0.); float F=.065+.935*pow(1.-nv,4.2); vec3 rc=skycol(R,.35); vec4 su=sunray(P,R,2.6); vec4 s3=sunray(P,normalize(R+vec3(0,0,-.05)),4.6); rc=mix(rc,su.rgb*1.7,su.a*.95); rc+=s3.rgb*s3.a*.42; vec2 uvr=(gl_FragCoord.xy-JIT)/RES+vec2(dot(n2,RGT),dot(n2,FWD)*.8)*.055*clamp(18./ds,.18,1.); vec4 rf=textureLod(REFL,uvr,0.); rc=mix(rc,rf.rgb,rf.a*.92); L=alb*E*.85+F*rc; S=1.; }
      else if(mat==M_lens){ vec3 q=R; if(LENSM>0.){ int e=dot(P-LCU[0],P-LCU[0])<dot(P-LCU[1],P-LCU[1])?0:1; vec3 d=P-LCU[e]; vec3 hx=normalize(cross(SUND,vec3(0,0,1))); q=normalize(mix(R,normalize(SUND-hx*dot(d,LCX)*LCR+vec3(0,0,1)*dot(d,LCZ)*LCR),LENSM)); } vec3 rc; if(q.z<-.012){ float t=max(0.,1.-abs(dot(normalize(q.xy+1e-6),normalize(vec2(-SUND.y,SUND.x))))*3.2); rc=mix(vec3(.10,.05,.20),vec3(1.8,.62,.10),t*(.55+.45*sin(-240.*q.z)))+vec3(.35,.12,.05); } else{ rc=skycol(q,.6); vec4 su=sunray(vec3(0),q,1.2); if(dot(q,SUND)>0.) rc=mix(rc,su.rgb,su.a); } L=rc*mix(alb,vec3(1.,.86,.62),.55)*1.75+alb*E*.06; S=1.; }
      else if(hero){ float ro=.62,ks=.5; if(mat==M_skin){ ro=.46; ks=.7; } else if(mat==M_hair||mat==M_hair_dark){ ro=.42; ks=.9; } else if(mat==M_hp_shell||mat==M_frame||mat==M_zip||mat==M_hp_dark){ ro=.26; ks=1.6; } else if(mat==M_sleeve||mat==M_sh_upper||mat==M_sh_toecap){ ro=.48; ks=.7; } else if(mat==M_eyeW||mat==M_iris||mat==M_pupil){ ro=.16; ks=1.4; }
        vec3 H=normalize(KDIR-V_); float a2=ro*ro*ro*ro,nh=max(dot(N,H),0.),d=nh*nh*(a2-1.)+1.; float sp=a2/(d*d)*.25*(.04+.96*pow(1.-max(dot(H,-V_),0.),5.)); L+=KCOL*sp*ks*max(nl,0.)*sh; for(int i=0;i<NF;i++){ H=normalize(FDIR[i]-V_); nh=max(dot(N,H),0.); d=nh*nh*(a2-1.)+1.; L+=FCOL[i]*a2/(d*d)*.0105*ks*max(dot(N,FDIR[i]),0.); }
        float F=.04+.55*pow(1.-nv,5.); vec3 rs=R.z>-.05?skycol(R,0.):vec3(.10,.05,.12); L+=rs*F*ks*(1.-ro)*ao*(mat==M_frame||mat==M_zip?alb*3.:vec3(1)); }
    } }
  // ---- ink: compares each pixel with its neighbours in distance, direction and object
  vec3 Pc=P-EYE; float zh=max(z,.01),Ro=clamp(2.2*pow(4./zh,.35),.95,2.7),Ri=clamp(.95*pow(4./zh,.35),.30,1.2); bool bc=bare(mat);
  // quick look at 8 neighbours: flat inside areas have no line to draw
  bool edge=false; { float iz0=z>0.?1./z:0.; int r3=int(ceil(2.6*PXS)),r2=int(ceil(1.7*PXS)); for(int k=0;k<4&&!edge;k++){ ivec2 o=k==0?ivec2(r3,0):(k==1?ivec2(0,r3):(k==2?ivec2(r2,r2):ivec2(r2,-r2))); vec4 a=texelFetch(G1,clamp(ip+o,ivec2(0),mx),0),b=texelFetch(G1,clamp(ip-o,ivec2(0),mx),0); if(a.w!=g1.w||b.w!=g1.w) edge=true; else if(!bc){ vec2 e=abs(a.xy-g1.xy)+abs(b.xy-g1.xy); if(e.x+e.y>.16||abs(1./max(a.z,.01)+1./max(b.z,.01)-2.*iz0)*z>.006) edge=true; } } }
  if(edge) for(int k=0;k<20;k++){ int g=k<8?0:(k<16?1:2); float rho=g==0?1.:(g==1?1.75:2.6),an=(float(k)+(g==1?.5:0.))*.785398; if(g==2) an=float(k-16)*1.5708+.6+float(SUB)*.7; ivec2 q=ip+ivec2(round(vec2(cos(an),sin(an))*rho*PXS)); q=clamp(q,ivec2(0),mx); vec4 h=texelFetch(G1,q,0); int c2=int(h.w+.5),m2=c2/1024; bool h2=ishero(m2),b2=bare(m2); if(c2==code&&g>0&&bc) continue; if(bc&&b2) continue;
    float zq=h.z>0.?h.z:1e5,zc=sky?1e5:z,zn=min(zq,zc);
    if(hero!=h2){ float zz=hero?zc:zq; float R=clamp(2.2*pow(4./zz,.35),.95,2.7); lo=max(lo,clamp(R-rho+.55,0.,1.)); continue; }
    if(hero){ float w=clamp(Ri-rho+.75,0.,1.); if(w<=0.) continue; bool e=c2!=code&&!(mat==M_eyeW||mat==M_iris||mat==M_pupil); vec3 n2=octd(h.xy); float pd=dot(Pc,N)/min(dot(rayat(vec2(q)+.5),N),-1e-4); float dz=min(abs(zq-pd),abs(zq-zc))/zn; bool f=dz>(mat==M_hair?.010:.012); if(e||f) li=max(li,w); else if(mat!=M_hair&&dot(N,n2)<.80) li=max(li,w*.6); continue; }
    float R=clamp(1.45*sqrt(10./zn),.42,1.45),al=clamp(1.04-.0030*zn,.45,1.); float w=clamp(R-rho+.75,0.,1.)*al; if(w<=0.) continue; bool e=(c2%1024)!=id||bc!=b2; if(!e&&!bc&&!b2){ float pd=dot(Pc,N)/min(dot(rayat(vec2(q)+.5),N),-1e-4); e=min(abs(zq-pd),abs(zq-zc))/zn>.035; }
    if(e) le=max(le,w); else if(g==0&&!bc&&!b2){ vec3 n2=octd(h.xy); if(dot(N,n2)<.90||m2!=mat) le=max(le,clamp(R*.62,0.,1.)*al*ss(zn,170.,40.)*.85); } }
  // ---- print: tone, haze, dots, hatching, ink
  vec3 rgb=L; if(hero) rgb*=HX; c=tone(rgb*1.06); float iz=sky?0.:1./z; float hw=exp(-(r/.75)*(r/.75)); vec3 hz=mix(FOGC,FOGW,hw); float fog=(1.-exp(-max((sky?0.:z)-12.,0.)/FOGD))*((env?1.:0.)+(sea?.25:0.))*HAZE*2.4; c=mix(c,hz,clamp(fog,0.,.78));
  if(!sun&&!shd&&!sea){ float s0=DOTP*PXS*px*(sky?1.:z),aa=1.1*px*(sky?1.:z);
    if(sky){ float dn=1.+dot(V_,SUND); vec2 u=2.*vec2(dot(V_,SUNX),dot(V_,SUNY))/max(dn,.05); u=rt(.26)*u; float sk=ss(r,.35,1.25); float d3=dots(u,s0*1.5,.05+.36*sk,aa); c=mix(c,clamp(c*vec3(.80,.58,.72),0.,1.),d3*.36*DOTK); }
    else{ vec3 A=texelFetch(G2,ip,0).xyz; vec3 na; if(hero){ vec3 dx=dFdx(A),dy=dFdy(A); na=cross(dx,dy); float ln=length(na); na=ln>1e-12?abs(na/ln):vec3(0,1,0); } vec2 u; if(hero){ u=na.y>.55?A.xz:(na.x>na.z?A.yz:A.xy); } else{ vec3 t=abs(N.z)>.95?vec3(1,0,0):normalize(cross(N,vec3(0,0,1))),b=cross(N,t); u=vec2(dot(A,t),dot(A,b)); }
      float gz=ss(max(-dot(N,V_),0.),.10,.38),dk=DOTK*gz*(.25+.75*ss(dot(alb,LUM),.015,.12)); float D_=ss(S,.80,.16)*.42; float d1=dots(rt(.384)*u,s0,D_,aa); c=mix(c,clamp(c*.55+vec3(.353,.247,.816)*.42,0.,1.),d1*(hero?.40:.34)*dk); float hD=ss(S,1.15,1.9)*.36; float d2=dots(rt(1.17)*u,s0,hD,aa); c=mix(c,vec3(1.,.941,.722),d2*.30*dk);
      float hv=hero?ss(S,.50,.10)*.50:ss(S,.42,.08)*.42; vec2 w=rt(hero?.66:-.73)*u; float h1=lines(w.x,s0*.95,hv,aa); c=mix(c,vec3(.09,.045,.17),h1*(hero?.46:.28)*HATK*gz); } }
  float lit=exp(-(r/.55)*(r/.55)); vec3 ink=vec3(.078,.039,.125),inkc=mix(ink,vec3(.29,.078,.063),lit*.5); c=mix(c,inkc,clamp(le,0.,1.)*.92*INKK); c=mix(c,ink,clamp(max(lo,li),0.,1.)*.97*INKK);
  float hr=hero?1.:0.,coc=clamp(abs(1.-ZF*iz),0.,1.)*(1.-hr)+.10*hr; float lum=dot(clamp(rgb,0.,4.),LUM); float src=clamp((sun?1.:0.)+(sky?exp(-(r/.42)*(r/.42))*.8:0.)+(shd?1.:0.),0.,1.)*clamp(lum,0.,1.6); float hot=dot(clamp(rgb-1.05,0.,5.),LUM); float rw=hero?.30:(env?.5:(sky?.22:(sea?.18:.05)));
  vec2 vv; if(sky){ vec3 qa=(VPA*vec4(V_,0)).xyw,qb=(VPB*vec4(V_,0)).xyw; vv=clamp((qb.xy/max(qb.z,.03)-qa.xy/max(qa.z,.03))*RES*.5,-900.,900.); } else vv=unpackHalf2x16(floatBitsToUint(texelFetch(G2,ip,0).w)); float vl=length(vv); o3=vec4(vv*vl,vl,0.)*WGT;
  c=clamp(c,0.,1.); o0=vec4(pow(c,vec3(2.2)),max(hr,lo))*WGT; o1=vec4(src,hot,coc,sun?1.:0.)*WGT; o2=vec4(rw,clamp(max(max(lo,li),le),0.,1.),hr,z>0.?1.:0.)*WGT; }
'''
# water mirror: quick forward shading of everything above the surface
def FR(hero): return HEAD + SKYF + MATERIAL + '''in vec3 wp,ap,nn; flat in vec2 mr; in vec2 uv; flat in vec4 ii; #RR#
uniform vec3 EYE,KDIR,KCOL,AMB0,AMB1,FDIR[4],FCOL[4]; uniform int NF; uniform float ZCLIP,FOGD,HAZE; uniform vec3 FOGL; layout(location=0) out vec4 o;
void main(){ if(wp.z<ZCLIP) discard; int m=int(mr.x+.5); vec3 n=normalize(nn),v=wp-EYE; if(dot(n,v)>0.) n=-n; vec3 c; float e; WPOS=wp; material(m,#R#,uv,uv.y,ap,n,ii.x,c,e); vec3 E=mix(AMB0,AMB1,clamp((n.z*.66+.3)/1.3,0.,1.))*.8+KCOL*max(dot(n,KDIR),0.)*.75; for(int i=0;i<NF;i++) E+=FCOL[i]*max(dot(n,FDIR[i]),0.)*.7; vec3 L=c*E+c*min(e,4.); float f=(1.-exp(-max(length(v)-12.,0.)/FOGD))*HAZE*2.; o=vec4(mix(L,FOGL,clamp(f,0.,.7)),1.); }'''.replace('#RR#', 'in float rr;' if hero else '').replace('#R#', 'rr' if hero else 'mr.y')
# flat picture of the sun for reflections
FS = HEAD + MATERIAL + '''flat in vec2 mr; layout(location=0) out vec4 o; void main(){ int m=int(mr.x+.5); vec3 c; float e; WPOS=vec3(0); material(m,mr.y,vec2(0),0.,vec3(0),vec3(0,0,1),0.,c,e); o=vec4(c*e,1.); }'''
