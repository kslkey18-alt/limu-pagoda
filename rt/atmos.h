#pragma once
// 物理大气：瑞利 + 米氏 + 臭氧，多次散射用各向同性近似（Hillaire 2020）。长度单位千米，太阳照度取 1
#include <cmath>
#include <vector>
#include <thread>
#include <algorithm>
#include <cstring>
struct V3{ float x,y,z; V3 operator+(V3 b)const{return{x+b.x,y+b.y,z+b.z};} V3 operator*(V3 b)const{return{x*b.x,y*b.y,z*b.z};} V3 operator*(float s)const{return{x*s,y*s,z*s};} };
static inline V3 ex3(V3 a){ return {expf(-a.x),expf(-a.y),expf(-a.z)}; } static inline float dt3(V3 a,V3 b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
struct Atmos{
  static constexpr float Rg=6360.f,Rt=6460.f,PI_=3.14159265f; static constexpr int TW=256,TH=64,MN=32; float haze=-1; std::vector<V3> T,MS;
  struct Med{ V3 sR; float sM; V3 ext; };
  Med med(float h)const{ h=std::max(h,0.f); float r=expf(-h/8.f),m=expf(-h/1.2f)*haze,o=std::max(0.f,1-fabsf(h-25)/15); V3 sR=V3{5.802e-3f,13.558e-3f,33.1e-3f}*r; float sM=3.996e-3f*m,e=4.44e-3f*m; return {sR,sM,{sR.x+e+.650e-3f*o,sR.y+e+1.881e-3f*o,sR.z+e+.085e-3f*o}}; }
  static float top(float r,float mu){ float d=r*r*(mu*mu-1)+Rt*Rt; return std::max(0.f,-r*mu+sqrtf(std::max(d,0.f))); }
  static bool gnd(float r,float mu,float&t){ float d=r*r*(mu*mu-1)+Rg*Rg; if(mu>=0||d<0) return false; t=-r*mu-sqrtf(d); return true; }
  V3 lutT(float r,float mu)const{ const float H=sqrtf(Rt*Rt-Rg*Rg); float rho=sqrtf(std::max(r*r-Rg*Rg,0.f)),d=top(r,mu),d0=Rt-r,d1=rho+H; float u=(d1>d0?(d-d0)/(d1-d0):0)*(TW-1),v=rho/H*(TH-1); u=std::clamp(u,0.f,TW-1.001f); v=std::clamp(v,0.f,TH-1.001f); int i=(int)u,j=(int)v; float a=u-i,b=v-j; const V3*p=&T[j*TW+i]; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[TW]*(1-a)+p[TW+1]*a)*b; }
  // 某高度朝光源的透过率；落到地平线以下时按日轮大小渐隐
  V3 sunT(float r,float mu)const{ float mh=-sqrtf(std::max(0.f,1-(Rg/r)*(Rg/r))); float k=std::clamp((mu-mh+.0055f)/.011f,0.f,1.f); if(k<=0) return {0,0,0}; k=k*k*(3-2*k); return lutT(r,std::max(mu,mh+1e-4f))*k; }
  V3 msL(float r,float mu)const{ float u=(mu*.5f+.5f)*(MN-1),v=sqrtf(std::clamp((r-Rg)/(Rt-Rg),0.f,1.f))*(MN-1); u=std::clamp(u,0.f,MN-1.001f); v=std::clamp(v,0.f,MN-1.001f); int i=(int)u,j=(int)v; float a=u-i,b=v-j; const V3*p=&MS[j*MN+i]; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[MN]*(1-a)+p[MN+1]*a)*b; }
  template<class F> static void par(int n,F f){ int k=4; std::vector<std::thread> t; for(int w=1;w<k;w++) t.emplace_back([=]{ for(int i=w;i<n;i+=k) f(i); }); for(int i=0;i<n;i+=k) f(i); for(auto&x:t) x.join(); }
  void init(float hz){ if(fabsf(hz-haze)<1e-3f) return; haze=hz; T.assign(TW*TH,{0,0,0}); MS.assign(MN*MN,{0,0,0}); const float H=sqrtf(Rt*Rt-Rg*Rg);
    par(TH,[&](int j){ for(int i=0;i<TW;i++){ float rho=H*j/(TH-1),r=sqrtf(rho*rho+Rg*Rg),d0=Rt-r,d1=rho+H,d=d0+(d1-d0)*i/(TW-1); float mu=d<1e-3f?1:(H*H-rho*rho-d*d)/(2*r*d); mu=std::clamp(mu,-1.f,1.f); V3 s{0,0,0}; const int n=64; for(int k=0;k<n;k++){ float a=(k+.5f)/n,t=d*a*a,dt=d*2*a/n,rr=sqrtf(r*r+t*t+2*r*mu*t); s=s+med(rr-Rg).ext*dt; } T[j*TW+i]=ex3(s); } });
    par(MN,[&](int j){ for(int i=0;i<MN;i++){ float mus=2.f*i/(MN-1)-1,h=(float)j/(MN-1); float r=Rg+h*h*(Rt-Rg)*.999f+.001f; V3 L{0,0,0},f{0,0,0}; V3 sun{sqrtf(std::max(0.f,1-mus*mus)),0,mus}; const int nd=64,ns=20; for(int q=0;q<nd;q++){ float z=1-2*(q+.5f)/nd,ph=q*2.39996323f,s=sqrtf(1-z*z); V3 d{s*cosf(ph),s*sinf(ph),z}; float tm,tg; tm=top(r,z); bool g=gnd(r,z,tg); if(g) tm=tg; V3 Tv{1,1,1};
          for(int k=0;k<ns;k++){ float a=(k+.5f)/ns,t=tm*a*a,dt=tm*2*a/ns; V3 p{d.x*t,d.y*t,r+d.z*t}; float rr=sqrtf(dt3(p,p)); Med m=med(rr-Rg); V3 e=ex3(m.ext*dt); V3 sc{m.sR.x+m.sM,m.sR.y+m.sM,m.sR.z+m.sM}; V3 I{(1-e.x)/m.ext.x,(1-e.y)/m.ext.y,(1-e.z)/m.ext.z}; V3 st=sunT(rr,dt3(p,sun)/rr); L=L+Tv*sc*st*I*(1/(4*PI_)); f=f+Tv*sc*I; Tv=Tv*e; }
          if(g){ V3 p{d.x*tm,d.y*tm,r+d.z*tm}; float rr=sqrtf(dt3(p,p)),c=std::max(0.f,dt3(p,sun)/rr); L=L+Tv*sunT(Rg+.001f,c)*(c*.22f/PI_); } }
        L=L*(1.f/nd); f=f*(1.f/nd); MS[j*MN+i]={L.x/(1-f.x),L.y/(1-f.y),L.z/(1-f.z)}; } }); }
  V3 trans(float hKm,float sinEl)const{ return sunT(Rg+hKm,sinEl); }
  V3 radiance(V3 d,V3 sun,float hc)const{ float r=Rg+hc,tm=top(r,d.z),tg; bool g=gnd(r,d.z,tg); if(g) tm=tg; float c=dt3(d,sun); const float gg=.80f; float pR=3/(16*PI_)*(1+c*c),pM=3/(8*PI_)*(1-gg*gg)*(1+c*c)/((2+gg*gg)*powf(1+gg*gg-2*gg*c,1.5f)); V3 L{0,0,0},Tv{1,1,1}; const int n=32;
    for(int k=0;k<n;k++){ float a=(k+.5f)/n,t=tm*a*a,dt=tm*2*a/n; V3 p{d.x*t,d.y*t,r+d.z*t}; float rr=sqrtf(dt3(p,p)); Med m=med(rr-Rg); float mu=dt3(p,sun)/rr; V3 st=sunT(rr,mu),ms=msL(rr,mu),e=ex3(m.ext*dt); V3 s=(m.sR*pR+V3{m.sM*pM,m.sM*pM,m.sM*pM})*st+V3{m.sR.x+m.sM,m.sR.y+m.sM,m.sR.z+m.sM}*ms; L=L+Tv*s*V3{(1-e.x)/m.ext.x,(1-e.y)/m.ext.y,(1-e.z)/m.ext.z}; Tv=Tv*e; }
    return L; }
};
// 整张天空：方位 SW × 仰角 SH（仰角按平方分布，地平线附近更密），太阳和月亮的贡献相加
struct SkyLut{ static constexpr int SW=256,SH=112; Atmos A; float key[12]={9e9f}; V3 mean{},hor{},zen{},irr{}; bool dirty=false;
  bool make(const float*sun,V3 Is,const float*moon,V3 Im,float haze,float*out){ float k[12]={sun[0],sun[1],sun[2],Is.x,Is.y,Is.z,moon[0],moon[1],moon[2],Im.x+Im.y,Im.z,haze}; float e=0; for(int i=0;i<12;i++) e=std::max(e,fabsf(k[i]-key[i])/(i>2&&i<6?16.f:1.f)); if(e<2e-4f) return false; memcpy(key,k,sizeof k); A.init(haze); V3 s{sun[0],sun[1],sun[2]},m{moon[0],moon[1],moon[2]}; bool bs=Is.x+Is.z>1e-4f&&s.z>-.32f,bm=Im.x+Im.z>1e-5f&&m.z>-.1f;
    Atmos::par(SH,[&](int j){ float v=(float)j/(SH-1),el=v*v*1.5707963f+.0006f,cz=cosf(el),sz=sinf(el); for(int i=0;i<SW;i++){ float a=(i-SW/2)*(6.2831853f/SW); V3 d{cz*cosf(a),cz*sinf(a),sz},L{0,0,0}; if(bs) L=L+A.radiance(d,s,1.0f)*Is; if(bm) L=L+A.radiance(d,m,1.0f)*Im; float*o=out+(j*SW+i)*4; o[0]=L.x;o[1]=L.y;o[2]=L.z;o[3]=0; } });
    mean={0,0,0}; irr={0,0,0}; hor={0,0,0}; float w=0; for(int j=0;j<SH;j++){ float v=(float)j/(SH-1),el=v*v*1.5707963f,dw=cosf(el)*2*v; for(int i=0;i<SW;i++){ float*o=out+(j*SW+i)*4; V3 L{o[0],o[1],o[2]}; mean=mean+L*dw; irr=irr+L*(dw*sinf(el)); w+=dw; } } mean=mean*(1/w); irr=irr*(2*Atmos::PI_/w); int jh=(int)(sqrtf(.03f/1.5707963f)*(SH-1)); for(int i=0;i<SW;i++){ float*o=out+(jh*SW+i)*4; hor=hor+V3{o[0],o[1],o[2]}*(1.f/SW); } float*z=out+((SH-1)*SW)*4; zen={z[0],z[1],z[2]}; dirty=true; return true; }
};
