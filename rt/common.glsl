// 公用：随机数、噪声、天空、雾
#define PI 3.14159265359
struct Params { vec4 cam,R,U,Fw,sun,sunC,zen,hor,gnd,fog,fog2,mat,lit,moon,grade,misc; };
uint rs; uint seqN; uvec2 pixH;
uint pcg(uint v){ uint s=v*747796405u+2891336453u; uint w=((s>>((s>>28u)+4u))^s)*277803737u; return (w>>22u)^w; }
float rf(){ rs=rs*747796405u+2891336453u; uint w=((rs>>((rs>>28u)+4u))^rs)*277803737u; return float(((w>>22u)^w)>>8)*(1.0/16777216.0); }
// 低差异序列（R2）+ 每像素随机平移：同样的采样数噪点更少
vec2 ld2(uint d){ uint h=pcg(pixH.x+d*0x9E3779B9u), g=pcg(h^pixH.y); return fract(vec2(h>>8,g>>8)*(1.0/16777216.0)+float(seqN)*vec2(0.7548776662466927,0.5698402909980532)); }
float h11(float n){ return fract(sin(n*127.1)*43758.5453); }
uint hu(ivec3 p){ uint h=uint(p.x)*0x8da6b343u^uint(p.y)*0xd8163841u^uint(p.z)*0xcb1ab31fu; h^=h>>13; h*=0x9E3779B1u; h^=h>>15; h*=0x85ebca6bu; return h^(h>>16); }
float h31(ivec3 p){ return float(hu(p)>>8)*(1.0/16777216.0); }
float vnoise(vec3 x){ ivec3 i=ivec3(floor(x)); vec3 f=fract(x); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(h31(i),h31(i+ivec3(1,0,0)),f.x),mix(h31(i+ivec3(0,1,0)),h31(i+ivec3(1,1,0)),f.x),f.y),mix(mix(h31(i+ivec3(0,0,1)),h31(i+ivec3(1,0,1)),f.x),mix(h31(i+ivec3(0,1,1)),h31(i+ivec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p,int o){ float a=0.5,s=0.0; for(int i=0;i<o;i++){ s+=a*vnoise(p); p=p*2.03+vec3(17.1,9.2,5.7); a*=0.5; } return s; }
void basis(vec3 n,out vec3 t,out vec3 b){ float s=n.z>=0.0?1.0:-1.0,a=-1.0/(s+n.z),c=n.x*n.y*a; t=vec3(1.0+s*n.x*n.x*a,s*c,-s*n.x); b=vec3(c,s+n.y*n.y*a,-n.y); }
float fogTau(vec3 o,vec3 d,float t,Params P){ float s=P.fog.w,H=P.fog2.x; float e0=exp(-max(o.z,0.0)/H); if(abs(d.z)<1e-4) return s*e0*t; return s*H/d.z*e0*(1.0-exp(-t*d.z/H)); }
