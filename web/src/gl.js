// ===== 着色器 =====
const VS_COMMON=`#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
precision highp usampler2D;
layout(location=0) in uvec2 aI; uniform usampler2D uV;   // 实例号、这种零件的顶点在表里的起点
uniform sampler2D uT,uD; uniform mat4 uVP; uniform vec4 uA;   // 进度、飞行时长、分层拆开、整体散开
vec3 qrot(vec4 q,vec3 v){ vec3 t=2.0*cross(q.xyz,v); return v+q.w*t+cross(q.xyz,t); }
vec3 arot(vec3 a,float g,vec3 v){ float c=cos(g),s=sin(g); return v*c+cross(a,v)*s+a*dot(a,v)*(1.0-c); }
vec4 t0,t1,t2,t3;
void part(int i,out vec3 wp,out vec3 wn,out vec3 op){
  int vi=int(aI.y)+gl_VertexID; uvec4 vd=texelFetch(uV,ivec2(vi&2047,vi>>11),0); vec3 aP=uintBitsToFloat(vd.xyz); vec2 oe=vec2(float(int(vd.w<<16)>>16),float(int(vd.w)>>16))/32767.0; vec3 aN=vec3(oe,1.0-abs(oe.x)-abs(oe.y)); if(aN.z<0.0) aN.xy=(1.0-abs(aN.yx))*vec2(aN.x>=0.0?1.0:-1.0,aN.y>=0.0?1.0:-1.0); bool noN=vd.w==0xFFFFFFFFu;
  ivec2 b=ivec2((i&511)<<2,i>>9); t0=texelFetch(uT,b,0); t1=texelFetch(uT,b+ivec2(1,0),0); t2=texelFetch(uT,b+ivec2(2,0),0); t3=texelFetch(uT,b+ivec2(3,0),0);
  op=aP*t2.xyz; vec3 c=t0.xyz, r=qrot(t1,op); wn=normalize(qrot(t1,aN/t2.xyz)); ivec2 d=ivec2((i&511)*3,i>>9);
  float u=clamp((uA.x-t0.w)/uA.y+1.0,0.0,1.0);
  if(u<1.0){ float k=1.0-u; vec3 f=texelFetch(uD,d+ivec2(2,0),0).xyz; c+=f*k*k; vec3 ax=normalize(f.yzx+vec3(0.3,-0.7,0.2)); float g=(fract(f.x*7.3+f.z*3.1)-0.5)*4.4*k*k; r=arot(ax,g,r)*smoothstep(0.0,0.14,u); wn=arot(ax,g,wn); }
  if(uA.z+uA.w>0.0) c+=texelFetch(uD,d,0).xyz*uA.z+texelFetch(uD,d+ivec2(1,0),0).xyz*uA.w;
  wp=c+r; if(noN) wn=vec3(0.0); }
`;
const VS_MAIN=VS_COMMON+`
out vec3 vW,vN,vO; flat out int vI,vB; flat out vec2 vA; flat out vec4 vC;
void main(){ vec3 op; part(int(aI.x),vW,vN,op); vO=op; vI=int(aI.x); vB=int(t2.w+0.5); vA=t3.xy; vC=t0; gl_Position=uVP*vec4(vW,1.0); }`;
const VS_DEPTH=VS_COMMON+`
#ifdef CUT
out vec3 vW;
#endif
flat out int vI;
void main(){ vec3 w,n,o; part(int(aI.x),w,n,o); vI=int(aI.x);
#ifdef CUT
 vW=w;
#endif
 gl_Position=uVP*vec4(w,1.0); }`;
const FS_DEPTH=`#version 300 es
precision highp float;
#ifdef CUT
in vec3 vW; uniform vec4 uClip;
#endif
void main(){
#ifdef CUT
 if(dot(vW,uClip.xyz)>uClip.w) discard;
#endif
}`;
const FS_ID=`#version 300 es
precision highp float; precision highp int; flat in int vI; out vec4 o;
#ifdef CUT
in vec3 vW; uniform vec4 uClip;
#endif
void main(){
#ifdef CUT
 if(dot(vW,uClip.xyz)>uClip.w) discard;
#endif
 int i=vI+1; o=vec4(float(i&255),float((i>>8)&255),float((i>>16)&255),255.0)/255.0; }`;
// 光照公用：两盏方向光的阴影图；实时时第二盏不用，静止细化时它轮流扮演天空与地面的每个方向
const LIGHT=`
precision highp float;
//TM precision highp int; precision highp sampler2D; precision highp sampler2DShadow; precision highp sampler3D;
uniform sampler2DShadow uS1,uS2; uniform mat4 uM1,uM2; uniform vec3 uL1,uE1,uL2,uE2; uniform vec2 uTx;   // uTx：两张图一格多少米
uniform vec3 uSky[3];                       // 实时环境光：上、侧、下
uniform vec3 uInd; uniform vec3 uCam; uniform float uSz;
float sh(sampler2DShadow s,mat4 m,vec3 p,vec3 n,vec3 l,float tx,bool soft){ float c=max(dot(n,l),0.0); vec3 q=(m*vec4(p+n*tx*(0.9+1.6*(1.0-c)),1.0)).xyz*0.5+0.5; if(q.x<0.0||q.y<0.0||q.x>1.0||q.y>1.0) return 1.0; q.z-=0.00012+tx*0.0035;
  if(!soft) return texture(s,q); float o=1.05/uSz,a=0.0; a+=texture(s,q+vec3(-o,-o*0.4,0)); a+=texture(s,q+vec3(o*0.4,-o,0)); a+=texture(s,q+vec3(o,o*0.4,0)); a+=texture(s,q+vec3(-o*0.4,o,0)); a+=texture(s,q); return a*0.2; }
`;
const FS_MAIN=`#version 300 es
`+LIGHT+`
in vec3 vW,vN,vO; flat in int vI,vB; flat in vec2 vA; flat in vec4 vC; out vec4 o;
uniform sampler3D uN; uniform vec4 uA; uniform float uFoot; uniform vec4 uSel;   // 选中件、选中种类、强调程度、-
uniform vec3 uFade;
#ifdef CUT
uniform vec4 uClip; uniform vec2 uCutA;
#endif
float h1(int n){ uint h=uint(n)*747796405u+2891336453u; h=((h>>((h>>28u)+4u))^h)*277803737u; h=(h>>22u)^h; return float(h>>8)*(1.0/16777216.0); }
vec4 nz(vec3 p){ return texture(uN,p*(1.0/32.0)); }
vec3 wood(vec3 p,vec3 r,vec3 c0,vec3 c1,float foot){
  vec3 col=mix(c0,c1,0.30); float tone=0.84+0.32*r.y;
  if(foot<0.034){ vec3 q=vec3(p.x+r.x*31.0,p.yz); vec4 a=nz(vec3(q.x*0.9,q.yz*3.0)+r*17.0); vec2 c=p.yz+(r.yz-0.5)*vec2(0.34,0.5)+vec2(0.0,0.10)+0.075*(a.xy-0.5);
    float rr=length(c)+0.007*a.z, ph=rr/(0.0078+0.0042*r.x), f=fract(ph); float ring=smoothstep(0.05,0.80,f)*(1.0-smoothstep(0.90,1.0,f))*(0.60+0.55*a.w), k=smoothstep(0.034,0.004,foot);
    col=mix(col,mix(c0,c1,ring*0.95),k); float bl=nz(vec3(q.x*0.7,q.yz*5.0)+r*9.0).y; col*=0.86+0.28*bl;
    if(foot<0.0045){ float k2=smoothstep(0.0045,0.0009,foot); vec4 fb=nz(vec3(q.x*7.0,q.yz*210.0)); col*=mix(1.0,0.78+0.44*fb.x,k2); col*=1.0-0.28*k2*smoothstep(0.66,0.80,fb.z); } }
  return col*tone*vec3(1.0+0.06*(r.z-0.5),1.0,1.0-0.12*(r.z-0.5)); }
void main(){
#ifdef CUT
  float cd=dot(vW,uClip.xyz)-uClip.w; if(cd>0.0) discard;
#endif
  int mt=vB&15, sb=(vB>>4)&127, sd=(vB>>11)&7; bool open=((vB>>14)&1)==1;
  vec3 r=vec3(h1(vI),h1(vI+300007),h1(vI+700001)); vec3 v=uCam-vW; float t=length(v); v/=t; float foot=t*uFoot; vec3 wp=vW; vec3 n=dot(vN,vN)<0.2?normalize(cross(dFdx(vW),dFdy(vW))):normalize(vN); if(dot(vN,vN)<0.2&&dot(n,v)<0.0) n=-n;
#ifdef CUT
  if(!gl_FrontFacing&&!open){ vec3 c=mt==1||mt==12?vec3(0.085,0.078,0.072):mt==5?vec3(0.030,0.034,0.038):mt==6||mt==10||mt==13?vec3(0.05,0.045,0.04):vec3(0.47,0.075,0.040); c*=0.86+0.28*r.x; if(uSel.z>0.0&&sb!=int(uSel.y)) c=mix(c,uFade,0.72*uSel.z); o=vec4(c*1.25,1.0); return; }
#endif
  if(dot(n,v)<0.0){ if(open) n=-n; else n=normalize(n-v*(dot(n,v)-0.02)); }
  vec3 a; float rough=0.6,metal=0.0,sp=0.04,em=0.0;
  if(mt==2||mt==11) a=wood(vO,r,vec3(0.690,0.455,0.245),vec3(0.420,0.215,0.090),foot)*(mt==11?0.88:1.0);
  else if(mt==4) a=wood(vO.zxy,r,vec3(0.650,0.420,0.225),vec3(0.400,0.200,0.085),foot);
  else if(mt==3) a=wood(vO,r,vec3(0.560,0.335,0.170),vec3(0.300,0.145,0.060),foot);
  else if(mt==1||mt==12){ vec4 q=nz(vC.xyz*3.7+vO*3.0),q2=nz(vC.xyz*5.1+vO*26.0); float s=q.x*0.6+q2.y*0.4; a=(mt==1?vec3(0.40,0.365,0.305):vec3(0.30,0.245,0.205))*(0.80+0.30*r.x)*(0.72+0.52*s); rough=0.8; if(foot<0.012) a*=0.90+0.2*nz(vO*120.0+vC.xyz).z; }
  else if(mt==5){ float s=nz(vC.xyz*2.0+vO*2.0).x; a=vec3(0.088,0.098,0.108)*(0.66+0.62*r.x)*(0.74+0.52*s); a=mix(a,a*vec3(1.16,1.02,0.84),r.y); rough=0.52; if(foot<0.012) a*=0.88+0.24*nz(vO*90.0+r*8.0).y; }
  else if(mt==6){ a=vec3(0.17,0.155,0.14)*(0.8+0.4*nz(vO*8.0+r).x); metal=0.8; rough=0.42; }
  else if(mt==7){ a=vec3(0.44,0.125,0.070)*(0.80+0.42*nz(vW*1.3).x); rough=0.9; }
  else if(mt==8){ a=vec3(0.80,0.73,0.58); rough=0.95; em=0.16; }
  else if(mt==9){ a=vec3(0.315,0.060,0.032)*(0.82+0.36*nz(vO*6.0+r*9.0).x); rough=0.38; }
  else if(mt==10){ a=vec3(0.62,0.40,0.19); metal=0.9; rough=0.36; }
  else if(mt==14){ o=vec4(mix(vec3(0.030,0.019,0.012),uFade*0.74,0.88*uSel.z),1.0);
#ifdef LDR
 o.rgb=TM(o.rgb);
#endif
 return; }
  else { a=vec3(0.95,0.64,0.24); metal=1.0; rough=0.26; }
  // 六个方向能见多少天光（烘焙值），按当前法线插值；还没盖到这里、或已经拆开时，遮挡自然减弱
  float an=float(sd)*0.78539816; vec2 cs=vec2(cos(an),sin(an)); vec3 m=vec3(cs.x*n.x+cs.y*n.y,-cs.y*n.x+cs.x*n.y,n.z), w=m*m;
  int p0=int(vA.x+0.5),p1=int(vA.y+0.5); vec3 lo=vec3(p0&63,(p0>>6)&63,(p0>>12)&63)/63.0, hi=vec3(p1&63,(p1>>6)&63,(p1>>12)&63)/63.0;   // lo: +x -x +y   hi: -y +z -z
  float sx=m.x>0.0?lo.x:lo.y, sy=m.y>0.0?lo.z:hi.x, sz=m.z>0.0?hi.y:hi.z; float fre=max(uA.z,uA.w); fre=max(fre,(1.0-smoothstep(0.0,0.12,uA.x-vC.w))*(1.0-uSel.w));
#ifdef CUT
  fre=max(fre,0.42*uCutA.x*smoothstep(7.0,0.0,-cd));
#endif
  vec3 q=mix(vec3(sx,sy,sz),vec3(1.0),fre*0.85); float av=dot(q,w);
  float c1=max(dot(n,uL1),0.0); vec3 E=vec3(0.0);
#ifdef REFINE
  if(c1>0.0) E+=uE1*c1*sh(uS1,uM1,wp,n,uL1,uTx.x,false);
  float s1=c1>0.0?1.0:0.0; float c2=dot(n,uL2); if(c2>0.0) E+=uE2*c2*sh(uS2,uM2,wp,n,uL2,uTx.y,false);
  float vis=1.0;
#else
  float vis=c1>0.0?sh(uS1,uM1,wp,n,uL1,uTx.x,true):0.0; E+=uE1*c1*vis;
  E+=(uSky[1]*(w.x*q.x+w.y*q.y)+(m.z>0.0?uSky[0]:uSky[2])*w.z*q.z);
#endif
  E+=uInd*(1.0-av)*mix(vec3(1.0),a*2.2,0.6);
  vec3 F0=mix(vec3(sp),a,metal), H=normalize(uL1+v); float nh=max(dot(n,H),0.0),nv=max(dot(n,v),0.02),al=rough*rough,a2=al*al,dd=nh*nh*(a2-1.0)+1.0; vec3 F=F0+(1.0-F0)*pow(1.0-max(dot(v,H),0.0),5.0); float D=a2/(dd*dd), G=0.25/mix(nv*max(c1,0.02),1.0,al*0.5+0.1);
#ifdef REFINE
  vis=c1>0.0?sh(uS1,uM1,wp,n,uL1,uTx.x,false):0.0;
#endif
  vec3 R=reflect(-v,n); vec3 env=R.z>0.0?mix(uSky[1],uSky[0],R.z):mix(uSky[1],uSky[2],-R.z); vec3 Fa=F0+(max(vec3(1.0-rough),F0)-F0)*pow(1.0-nv,5.0);
  vec3 c=a*(1.0-metal)*E+uE1*c1*vis*F*min(D*G,14.0)+env*Fa*min(1.0,av*1.25)+a*em*vec3(1.0,0.72,0.42);
  // 点选强调
  if(uSel.z>0.0){ bool me=vI==int(uSel.x), kin=sb==int(uSel.y); float lum=dot(c,vec3(0.3,0.55,0.15)); if(me) c=mix(c,vec3(1.15,0.20,0.07)*(0.42+0.9*lum),0.86*uSel.z); else if(kin) c=mix(c,vec3(1.05,0.36,0.12)*(0.20+1.15*lum),0.60*uSel.z); else c=mix(c,uFade*(0.50+0.42*min(lum*1.6,1.0)),0.70*uSel.z); }
  o=vec4(c,1.0);
#ifdef LDR
  o.rgb=TM(o.rgb);
#endif
}`;
const VS_GND=`#version 300 es
precision highp float; uniform mat4 uVP; out vec3 vW; void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.0-1.0; vW=vec3(p*420.0,0.0); gl_Position=uVP*vec4(vW,1.0); }`;
const FS_GND=`#version 300 es
`+LIGHT+`
in vec3 vW; out vec4 o; uniform sampler2D uG; uniform vec3 uPaper; uniform vec2 uGa;
void main(){ vec3 n=vec3(0,0,1); float d=length(vW.xy), k=1.0-smoothstep(70.0,150.0,d); vec3 E0=uE1*uL1.z+uSky[0]; vec3 E=vec3(0.0);
#ifdef REFINE
  E+=uE1*uL1.z*sh(uS1,uM1,vW,n,uL1,uTx.x,false); if(uL2.z>0.0) E+=uE2*uL2.z*sh(uS2,uM2,vW,n,uL2,uTx.y,false);
  o=vec4(uPaper*mix(vec3(1.0),(E+0.10*E0)/(E0*1.10),k),1.0);
#else
  float g=texture(uG,vW.xy/128.0+0.5).r; g=mix(1.0,g,uGa.x*(1.0-smoothstep(52.0,63.0,max(abs(vW.x),abs(vW.y))))); E+=uE1*uL1.z*sh(uS1,uM1,vW,n,uL1,uTx.x,true)+uSky[0]*g; o=vec4(uPaper*mix(vec3(1.0),(E+0.10*E0)/(E0*1.10),k),1.0);
#endif
#ifdef LDR
  o.rgb=TM(o.rgb);
#endif
}`;
const TM=`vec3 TM(vec3 c){ c=max(c,0.0)*0.80; c=clamp((c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14),0.0,1.0); return pow(c,vec3(1.0/2.2)); }
`;
const VS_FULL=`#version 300 es
precision highp float; out vec2 vU; void main(){ vec2 p=vec2(gl_VertexID==1?3.0:-1.0,gl_VertexID==2?3.0:-1.0); vU=p*0.5+0.5; gl_Position=vec4(p,0,1); }`;
const FS_AVG=`#version 300 es
precision highp float; uniform sampler2D uX,uY; uniform float uK; in vec2 vU; out vec4 o; void main(){ ivec2 p=ivec2(gl_FragCoord.xy); vec3 c=min(texelFetch(uX,p,0).rgb,vec3(24.0)); o=vec4(uK>=1.0?c:mix(texelFetch(uY,p,0).rgb,c,uK),1.0); }`;
const FS_POST=`#version 300 es
precision highp float;
//TM
uniform sampler2D uX,uY; uniform vec4 uP; uniform vec2 uR; in vec2 vU; out vec4 o;   // uP：实时画面占用的比例 xy、混合度、是否已调色
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec3 c=vec3(0.0); if(uP.z<1.0) c=texture(uX,vU*uP.xy).rgb; if(uP.z>0.0) c=mix(c,texture(uY,vU).rgb,uP.z);
  vec2 q=(vU-vec2(0.5,0.54))*vec2(min(uR.x/uR.y,1.0),min(uR.y/uR.x,1.6)); float vg=1.0+0.085*(1.0-smoothstep(0.05,0.62,length(q))); if(uP.w<0.5) c=TM(c*vg); else c*=vg; o=vec4(c+(h(gl_FragCoord.xy)-0.5)/255.0,1.0); }`;
