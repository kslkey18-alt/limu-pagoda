struct Inst { uint vo,to,mat,seed; vec4 sc; };
struct TI { vec4 r0,r1,r2; uint idm,sb,lo,hi; };
layout(binding=0) uniform accelerationStructureEXT tlas;
layout(binding=1,std430) readonly buffer B1 { Params P; vec4 X[8]; vec4 Sk[]; };   // X0 云层受到的日光/大气开关  X1 平均天光  X2 云海 底、厚、密度、尺度  X3 云海 漂移、细节、-
layout(binding=2,std430) readonly buffer B2 { vec4 V[]; };
layout(binding=3,std430) readonly buffer B3 { uint I[]; };
layout(binding=4,std430) readonly buffer B4 { Inst In[]; };
layout(binding=5,std430) buffer B5 { vec4 acc[]; };
layout(binding=6,std430) buffer B6 { vec4 aux[]; };
layout(binding=7,std430) buffer B7 { vec4 nrm[]; };
layout(binding=8,std430) readonly buffer B8 { vec4 L[]; };
layout(binding=9,std430) buffer B9 { uvec4 Hit[]; };      // 实例序号(最高位=头顶无遮挡)、三角形、重心坐标、距离
layout(binding=10,std430) buffer B10 { vec4 Rq[]; };      // 每像素 5 格：下一条光线、通量、太阳贡献、灯
layout(binding=11,std430) readonly buffer B11 { TI Tm[]; };
layout(binding=12) uniform accelerationStructureEXT tlasP;
layout(push_constant) uniform PC { uint W,Hh,seed,sidx,bounces,nL,flags; float indW; } pc;
struct M { vec3 alb,n,emit; float rough,metal,spec; };
vec3 octD(uint p){ vec2 e=vec2(float(int(p<<16)>>16),float(int(p)>>16))/32767.0; vec3 v=vec3(e,1.0-abs(e.x)-abs(e.y)); if(v.z<0.0) v.xy=(1.0-abs(v.yx))*vec2(v.x>=0.0?1.0:-1.0,v.y>=0.0?1.0:-1.0); return normalize(v); }
uint octE(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); vec2 e=n.z>=0.0?n.xy:(1.0-abs(n.yx))*vec2(n.x>=0.0?1.0:-1.0,n.y>=0.0?1.0:-1.0); return packSnorm2x16(e); }
vec3 octU(uint p){ vec2 e=unpackSnorm2x16(p); vec3 v=vec3(e,1.0-abs(e.x)-abs(e.y)); if(v.z<0.0) v.xy=(1.0-abs(v.yx))*vec2(v.x>=0.0?1.0:-1.0,v.y>=0.0?1.0:-1.0); return normalize(v); }
void seedPix(uint pi,uint k){ pixH=uvec2(pcg(pi*2u+1u+pc.seed*0x51633E2Du),pcg(pi*2u+77u+pc.seed*0x2545F491u)); seqN=pc.sidx; rs=pcg(pi+pcg(seqN*131u+pc.seed*7919u+k*0x3C6EF372u)); }
void camRay(uvec2 px,out vec3 ro,out vec3 rd){ vec2 j=ld2(0u); vec2 g=vec2(px)+vec2(0.5)+vec2(j.x<0.5?sqrt(2.0*j.x)-1.0:1.0-sqrt(2.0-2.0*j.x),j.y<0.5?sqrt(2.0*j.y)-1.0:1.0-sqrt(2.0-2.0*j.y))*0.85;
  vec2 uv=(g-0.5*vec2(pc.W,pc.Hh))/float(pc.Hh)*2.0*P.cam.w; rd=normalize(P.Fw.xyz+uv.x*P.R.xyz-uv.y*P.U.xyz); ro=P.cam.xyz;
  if(P.R.w>0.0){ vec2 q=ld2(1u); float a=q.x*2.0*PI,r=sqrt(q.y)*P.R.w; vec3 fp=ro+rd*(P.U.w/dot(rd,P.Fw.xyz)); ro+=(cos(a)*P.R.xyz+sin(a)*P.U.xyz)*r; rd=normalize(fp-ro); } }
float sunT(float z){ return P.fog.w>0.0?exp(-P.fog.w*P.fog2.x*exp(-max(z,0.0)/P.fog2.x)/max(P.sun.z,0.10)):1.0; }
void addC(uint pi,vec3 c){ if(any(isnan(c))||any(isinf(c))) return; float lm=max(c.r,max(c.g,c.b)); if(lm>P.misc.y) c*=P.misc.y/lm; acc[pi].rgb+=c; }
vec3 sunDir(vec2 u){ vec3 tx,ty; basis(P.sun.xyz,tx,ty); float ct=mix(P.sun.w,1.0,u.x),st=sqrt(max(1.0-ct*ct,0.0)),ph=u.y*2.0*PI; return normalize(P.sun.xyz*ct+(tx*cos(ph)+ty*sin(ph))*st); }
// 影棚聚光：只照亮光束半径内的东西（grade.w=0 时关闭）
float spotL(vec3 x){ if(P.grade.w<=0.0) return 1.0; float d=length(cross(x-P.grade.xyz,P.sun.xyz)); return 1.0-smoothstep(P.grade.w*0.45,P.grade.w,d); }

// ---------- 天空 ----------
float ridge(float az,float f,float sd){ float s=0.0,a=0.5; vec3 p=vec3(cos(az)*f,sin(az)*f,sd); for(int i=0;i<6;i++){ float n=1.0-abs(vnoise(p)*2.0-1.0); s+=a*n*n; p=p*2.1+vec3(3.1,7.7,1.3); a*=0.48; } return s; }
vec3 atm(vec3 d){ float u=(atan(d.y,d.x)/(2.0*PI)+0.5)*256.0, v=sqrt(asin(clamp(d.z,0.0,1.0))*(2.0/PI))*111.0; int i=int(floor(u)),j=min(int(v),110); float a=fract(u),b=v-float(j); int i0=i&255,i1=(i+1)&255; return mix(mix(Sk[j*256+i0].rgb,Sk[j*256+i1].rgb,a),mix(Sk[(j+1)*256+i0].rgb,Sk[(j+1)*256+i1].rgb,a),b); }
float hg(float c,float g){ return (1.0-g*g)/(4.0*PI*pow(1.0+g*g-2.0*g*c,1.5)); }
// detail: 0 供漫反射光线用（便宜），1 供相机直视（云、星、远山、日月轮）
vec3 sky(vec3 d,int detail){
  if(X[0].w<0.5){ float h=max(d.z,0.0); return mix(P.hor.rgb,P.zen.rgb,1.0-exp(-h*3.2)); }
  vec3 c=atm(d); float m=dot(d,P.sun.xyz), cov=P.zen.w; vec3 hz=atm(vec3(normalize(d.xy+vec2(1e-5,0)),0.016));
  if(detail>0&&P.gnd.w>0.0&&d.z>0.0){ vec3 q=d*150.0; ivec3 i=ivec3(floor(q)); float r=h31(i); if(r>0.985){ vec3 o=vec3(h31(i+ivec3(7)),h31(i+ivec3(13)),h31(i+ivec3(29)))*0.6+0.2; float dd=length(fract(q)-o); float mg=h31(i+ivec3(3)); c+=P.gnd.w*mix(vec3(0.75,0.88,1.2),vec3(1.15,0.95,0.75),h31(i+ivec3(5)))*exp(-dd*dd*90.0)*(0.22+3.4*pow(mg,7.0))*smoothstep(0.0,0.25,d.z); }
    float band=exp(-pow(dot(d,normalize(vec3(0.62,-0.35,0.70)))*4.2,2.0)); c+=P.gnd.w*vec3(0.030,0.034,0.048)*band*(0.35+1.3*fbm(d*7.0,4)); }
  if(detail>0){ float ca=P.sun.w; if(m>ca) c+=P.sunC.rgb*P.sunC.w*16.0*smoothstep(ca,mix(ca,1.0,0.35),m);
    if(P.moon.w>0.0){ float mm=dot(d,P.moon.xyz),r=0.99993; c+=P.moon.w*(smoothstep(r-0.000012,r+0.000008,mm)*vec3(1.0,0.97,0.88)*(0.70+0.55*vnoise(d*210.0))*2.4+vec3(0.5,0.6,0.8)*0.07*pow(max(mm,0.0),900.0)); } }
  if(cov>0.001&&d.z>0.006){ float ds=1.0/(d.z+0.085); vec2 q=d.xy*ds*1.05+vec2(P.misc.x*0.012,0.005*P.misc.x); float tz=P.misc.x*0.007+3.0;
    if(detail>0){ vec2 w=vec2(vnoise(vec3(q*0.8,tz)),vnoise(vec3(q*0.8+19.0,tz)))-0.5; q+=w*0.75; }
    vec2 k2=vec2(0.82,1.45); float n=fbm(vec3(q*k2,tz),detail>0?6:3); float th=1.0-cov*0.85; float den=smoothstep(th-0.16,th+0.30,n*1.25); if(den>0.002){ vec2 sd=normalize(P.sun.xy+1e-4)*0.16; float n2=detail>0?fbm(vec3((q+sd)*k2,tz),4):n; float lite=detail>0?clamp((n-n2)*3.4+0.62,0.05,1.5):0.6; float mm=clamp(m,-1.0,1.0);
      float fw=0.55*hg(mm,0.80)+0.45*hg(mm,0.35); vec3 cc=X[0].rgb*(0.080*lite*(1.0-0.35*den)+fw*(0.62-0.44*den)*(0.6+0.4*lite))+X[1].rgb*(0.95-0.38*den*(1.0-0.5*lite)); float fade=exp(-0.050*ds)*smoothstep(0.006,0.05,d.z); c=mix(c,cc,den*fade*P.hor.w); } }
  // 远山：四层，越远越淡，山脚化进雾里；颜色由天光和空气透视决定
  if(detail>0&&P.fog2.w>0.0&&d.z<0.17){ float az=atan(d.y,d.x), el=d.z; vec3 dark=X[1].rgb*0.085+P.sunC.rgb*0.004;
      for(int i=0;i<4;i++){ float fi=float(i); float hh=(0.092-0.020*fi)*ridge(az+fi*1.7,2.2+1.3*fi,fi*9.1+2.0)*1.5-0.002; hh*=0.65+0.55*vnoise(vec3(cos(az)*1.7,sin(az)*1.7,fi*3.0));
        float e=smoothstep(-0.0006,0.0006,hh-el); if(e<=0.0) continue; float up=clamp(el/max(hh,1e-3),0.0,1.0); float T=P.fog2.w*(0.30+0.17*fi)*(0.25+0.75*pow(up,1.1)); c=mix(c,mix(hz,dark,min(T,1.0)),e); } }
  if(d.z<0.0) c=mix(hz,P.gnd.rgb,clamp(-d.z*5.0,0.0,1.0));
  return c;
}
// ---------- 云海：真正的体积云，太阳从侧面照进来 ----------
float bill(vec3 p){ float s=0.0,a=0.58; for(int i=0;i<3;i++){ s+=a*abs(vnoise(p)*2.0-1.0); p=p*2.17+vec3(5.3,1.9,8.1); a*=0.46; } return s; }
float cden(vec3 p,int o){ float h=(p.z-X[2].x)/X[2].y; if(h>=1.0) return 0.0; if(h<-0.25) return 1.0; vec3 q=vec3(p.xy+X[3].xy,p.z*1.25)*X[2].w; float lo=smoothstep(0.30,0.72,fbm(vec3(q.xy*0.30,1.7),2)); float tp=0.10+0.42*lo+0.78*bill(q)*(0.45+0.55*lo); float e=o>0?(fbm(q*5.1+vec3(0,0,-X[3].x*0.03),o)-0.46)*X[3].z:0.0; return smoothstep(0.0,0.16,tp-h+e); }
// 主光线撞不撞上雾：沿光线累积光学厚度，目标值取低差异序列，同一像素的几十次采样把 0..1 铺匀，半透明处的颗粒小好几倍
bool cloudHit(vec3 ro,vec3 rd,float tm,out float tc,out float te){ float z1=X[2].x+X[2].y,t=0.0; te=0.0; if(ro.z>z1){ if(rd.z>=-1e-5) return false; t=(z1-ro.z)/rd.z; te=t; } if(t>=tm) return false;
  float u=fract(float(pcg(pixH.x+0x51ED270Bu)>>8)*(1.0/16777216.0)+float(seqN)*0.6180339887), j=fract(float(pcg(pixH.y+0x3F84D5B5u)>>8)*(1.0/16777216.0)+float(seqN)*0.4142135624); bool thin=X[2].z<0.08; if(thin) j=0.5; float want=-log(1.0-u*0.99999),od=0.0;
  for(int i=0;i<140;i++){ float s=X[2].z/(1.0+t*0.0045),ds=min(min(0.5/s,X[2].y*(thin?0.40:0.9)),tm-t); vec3 x=ro+rd*(t+ds*j); float q=s*ds*cden(x,t<260.0?3:(t<900.0?2:1)); if(od+q>=want){ tc=t+ds*clamp((want-od)/q,0.0,1.0); return true; } od+=q; t+=ds; if(t>=tm) return false; if(rd.z>0.0&&ro.z+rd.z*t>z1) return false; } tc=t; return true; }
