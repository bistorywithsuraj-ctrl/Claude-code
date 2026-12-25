"""edit-only versions of the last two shaders: the world can lose its colour while he keeps his; zoom transition"""
import post as PO
def sub(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
FINAL = sub(PO.FINAL, 'uniform float WAMT;', 'uniform float WAMT,WSAT,GAIN;'); FINAL = sub(FINAL, 'float pop=a.a; vec2 tv=vec2(uv.x,1.-uv.y);', 'float pop=a.a; vec2 tv=vec2(uv.x,1.-uv.y); c=clamp(c*GAIN,0.,1.); if(WSAT<1.){ float g=dot(c,LUM); vec3 gr=mix(vec3(g),smoothstep(-.04,1.02,vec3(g)),.55)*vec3(.92,.98,1.12); c=mix(mix(gr,c,WSAT),c,pop); }')
TRANS = sub(PO.TRANS, '  vec2 d=G.xy*(T-step(.5,T));', '''  if(KIND==4){ vec4 s=vec4(0); for(int i=0;i<30;i++){ float t=T+((float(i)+.5)/30.-.5)*G.w; bool b=t>.5; float e=b?(t-1.)*G.z:t*G.z; vec2 q=G.xy+(uv-G.xy)*exp(-e); vec2 lo=vec2(.002,.0927),hi=vec2(.998,.9073),u=(q-lo)/(hi-lo),z=step(vec2(0.),u)*step(u,vec2(1.)); u=mod(u,2.); u=mix(u,2.-u,step(1.,u)); q=lo+u*(hi-lo); vec4 x=b?texture(P1,q):texture(P0,q); x.a*=z.x*z.y; s+=x; } o0=s/30.; return; }
  vec2 d=G.xy*(T-step(.5,T));''')
