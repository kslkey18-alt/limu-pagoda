// 《立木》渲染器：硬件光线追踪 + 逐帧重建顶层结构；输入 job.bin，标准输出 rgb24
#include "vkcore.h"
#include "atmos.h"
#include <cmath>
#include <thread>
#include <algorithm>
#include <atomic>
struct Rec{ float M[12]; float mesh,mat,seed,mode; float sc[3]; float tShow,tDep,tLand; float R,phi,z,om,bobA,bobP; float ax[3],ang0,angV; float app[3]; float hop,tHide,ex0,ex1; };
static_assert(sizeof(Rec)==160);
struct Frame{ float A[64],B[64]; float tA,tB,spp,sub,nL,seed,dynOff,dynN,swayX,swayY,bell,pad0; float post[16],ind,pp[3]; float ex[32]; };   // ex: 大气开关、浑浊度、月光、曝光自适应；云海 底、厚、密度、尺度；漂移 xy、细节
static_assert(sizeof(Frame)==768);
static inline uint32_t meshD(const Rec&r){ return (uint32_t)r.mesh&4095u; } static inline int meshP(const Rec&r){ return (int)((uint32_t)r.mesh>>12)-1; }
static float sm(float x){ x=x<0?0:x>1?1:x; return x*x*x*(x*(x*6-15)+10); }
static float landE(float s){ s=s<0?0:s>1?1:s; float a=1-powf(1-s,1.9f); float b=s*s*(3-2*s); return b+(a-b)*sm(s); }
static void rot(const float*k,float a,float R[9]){ float c=cosf(a),s=sinf(a),t=1-c,x=k[0],y=k[1],z=k[2]; R[0]=c+t*x*x;R[1]=t*x*y-s*z;R[2]=t*x*z+s*y;R[3]=t*x*y+s*z;R[4]=c+t*y*y;R[5]=t*y*z-s*x;R[6]=t*x*z-s*y;R[7]=t*y*z+s*x;R[8]=c+t*z*z; }
// 一个零件在时刻 t 的变换；返回 false = 此刻不可见
static bool xf(const Rec&r,float t,const Frame&f,float o[12]){
  if(t<r.tShow||t>=r.tHide) return false;
  memcpy(o,r.M,48);
  if(t<r.tLand){
    float s=r.tLand>r.tDep?(t-r.tDep)/(r.tLand-r.tDep):1, T[3]={r.M[3],r.M[7],r.M[11]},P[3],Rm[9]; float g=r.ex0>0?sm((t-r.tShow)/r.ex0):1;
    if(r.mode==5||r.mode==6){ // 特写：悬停再落下 / 自由落体
      float e=s<0?0:s>1?1:s; e=r.mode==6?e*e:(e<.74f?.945f*sm(e/.74f):.945f+.055f*((e-.74f)/.26f)*((e-.74f)/.26f)); for(int i=0;i<3;i++) P[i]=T[i]+r.app[i]*(1-e); rot(r.ax,r.ang0*(1-e),Rm); }
    else { // 散开的塔：沿柱坐标向里收拢，姿态始终朝着塔心
      float e=landE(s), pT=atan2f(T[1],T[0]), rT=hypotf(T[0],T[1]), pi_=r.phi+r.om*t; float d=pi_-pT; d-=6.2831853f*floorf((d+3.14159265f)/6.2831853f); float ez=s<=0?0:sm(std::min(1.f,s*1.15f)); float R=r.R+(rT-r.R)*e, a=pT+d*(1-e), k=1-e;
      P[0]=R*cosf(a); P[1]=R*sinf(a); P[2]=r.z+(T[2]-r.z)*ez+r.bobA*sinf(r.bobP+t*.8f)*k+r.hop*4*e*k*(1-.5f*e)+r.app[2]*4*e*k*k;
      float w[9],z[9]; float up[3]={0,0,1}; rot(up,a-pT,z); rot(r.ax,(r.ang0*sinf(r.bobP+t*r.angV)+3.0f*r.app[0]*e*k*k)*(k>0?1:0)*std::min(1.f,k*6),w); for(int i=0;i<3;i++)for(int j=0;j<3;j++) Rm[i*3+j]=z[i*3]*w[j]+z[i*3+1]*w[3+j]+z[i*3+2]*w[6+j]; }
    for(int i=0;i<3;i++){ for(int j=0;j<3;j++) o[i*4+j]=(Rm[i*3]*r.M[j]+Rm[i*3+1]*r.M[4+j]+Rm[i*3+2]*r.M[8+j])*g; o[i*4+3]=P[i]; }
  } else if(r.mode==1){ float a=f.bell*(0.10f*sinf(t*(3.1f+r.ex1)+r.bobP)+0.05f*sinf(t*(5.3f+r.ex1*2)+r.bobP*3)); float R[9]; rot(r.ax,a,R); for(int i=0;i<3;i++) for(int j=0;j<3;j++) o[i*4+j]=R[i*3]*r.M[j]+R[i*3+1]*r.M[4+j]+R[i*3+2]*r.M[8+j];
  } else if(r.mode==6&&t<r.tLand+0.9f){ float d=t-r.tLand; o[11]+=0.030f*fabsf(sinf(d*17.f))*expf(-d*6.5f);
  } else if(r.mode==5&&t<r.tLand+0.5f){ float d=t-r.tLand; o[11]+=0.0035f*expf(-d*16)*sinf(d*70); }
  if((f.swayX!=0||f.swayY!=0)&&r.mode!=9){ float h=o[11]-4; if(h>0){ float q=h/63; q=0.35f*q+0.65f*q*q; float w=sinf(h*0.11f+t*9)*0.12f; o[3]+=f.swayX*(q+w*q); o[7]+=f.swayY*(q-w*q); } }
  return true;
}
int main(int c,char**v){
  if(c<6){ fprintf(stderr,"用法: limu mesh.bin inst.bin job.bin 输出(-=标准输出) groups.bin\n"); return 2; }
  auto rd=[](const char*f){ FILE*p=fopen(f,"rb"); if(!p){fprintf(stderr,"读不到 %s\n",f);exit(1);} fseek(p,0,2); long n=ftell(p); rewind(p); std::vector<char> d(n); if(fread(d.data(),1,n,p)!=(size_t)n)exit(1); fclose(p); return d; };
  auto mb=rd(v[1]),ib=rd(v[2]),jb=rd(v[3]),gb=rd(v[5]); double t0=nowMs();
  uint32_t nm=*(uint32_t*)mb.data(); auto*mi=(uint32_t*)(mb.data()+4); uint32_t nV=mi[nm*4],nT=mi[nm*4+1]; char*pv=(char*)(mi+nm*4+2); uint32_t*pt=(uint32_t*)(pv+nV*16ull);
  uint32_t N=ib.size()/160; Rec*rec=(Rec*)ib.data();
  auto*jh=(uint32_t*)jb.data(); uint32_t W=jh[0],Hh=jh[1],nF=jh[2],maxDyn=jh[3],nLm=jh[4],bounces=jh[5]; auto*fr=(Frame*)(jb.data()+64); char*rest=(char*)(fr+nF); // rest: 灯（每帧 nLm*8 float）、动态实例（Mesh/mat/seed/mask + A12 + B12 + sc3 + pad）
  float*lampF=(float*)rest; struct Dyn{ float mesh,mat,seed,mask; float A[12],B[12]; float sc[3],pad; }; Dyn*dyn=(Dyn*)(rest+(size_t)nF*nLm*32);
  // ---- 合并组 ----
  uint32_t*gh=(uint32_t*)gb.data(); uint32_t nU=gh[0],nG=gh[1]; if(getenv("LIMU_NOGROUP")) nU=nG=0; struct GH{uint32_t a,b,c,d;}; GH*gu=(GH*)(gh+4),*gI=gu+gh[0]; uint32_t*gm=(uint32_t*)(gI+gh[1]);
  std::vector<int> own(N,-1); std::vector<float> gL(nG,-1e30f),gS(nG,-1e30f),gHd(nG,1e30f); for(uint32_t i=0;i<nG;i++) for(uint32_t j=0;j<gI[i].d;j++){ uint32_t m=gm[gI[i].c+j]; own[m]=i; Rec&r=rec[m]; gL[i]=std::max(gL[i],r.tLand+(r.mode==5?0.55f:0.f)); gS[i]=std::max(gS[i],r.tShow); gHd[i]=std::min(gHd[i],r.tHide); }
  std::vector<uint32_t> uV(nU+1),uT(nU+1); uint64_t eV=0,eT=0; uint32_t nP=0; std::vector<uint32_t> uP(nU+1); for(uint32_t i=0;i<nU;i++){ uV[i]=eV; uT[i]=eT; uP[i]=nP; for(uint32_t j=0;j<gu[i].b;j++){ uint32_t*m=mi+meshD(rec[gm[gu[i].a+j]])*4; eV+=m[1]; eT+=m[3]; } nP+=gu[i].b; } uV[nU]=eV; uT[nU]=eT; uP[nU]=nP;
  Gpu g; g.init(); uint32_t cap=N+maxDyn+nG+4;
  Buf vb=g.buf((nV+eV)*16ull,0x80020),tb=g.buf((nT+eT)*12ull,0x80020),tpb=g.buf(std::max<uint64_t>(4,eT*4),0x20); memcpy(vb.p,pv,nV*16ull); memcpy(tb.p,pt,nT*12ull);
  struct PartI{ float r[12],sc[4]; uint32_t mat,seed,a,b; }; static_assert(sizeof(PartI)==80); Buf ptb=g.buf(std::max(1u,nP)*80ull,0x20);
  { struct Vx{ float p[3]; int16_t n[2]; }; auto dec=[](const int16_t*e,float*o){ float x=e[0]/32767.f,y=e[1]/32767.f,z=1-fabsf(x)-fabsf(y); if(z<0){ float a=(1-fabsf(y))*(x>=0?1:-1),b=(1-fabsf(x))*(y>=0?1:-1); x=a;y=b; } o[0]=x;o[1]=y;o[2]=z; };
    auto enc=[](const float*n,int16_t*e){ float s=fabsf(n[0])+fabsf(n[1])+fabsf(n[2])+1e-20f,x=n[0]/s,y=n[1]/s; if(n[2]<0){ float a=(1-fabsf(y))*(x>=0?1:-1),b=(1-fabsf(x))*(y>=0?1:-1); x=a;y=b; } e[0]=(int16_t)lrintf(x*32767); e[1]=(int16_t)lrintf(y*32767); };
    auto one=[&](uint32_t i){ uint32_t vo=0,to=0; float a=-(float)gu[i].c*0.78539816339f,Ca=cosf(a),Sa=sinf(a); std::vector<Vx> tv; std::vector<uint32_t> ti;
      for(uint32_t j=0;j<gu[i].b;j++){ Rec&r=rec[gm[gu[i].a+j]]; uint32_t*m=mi+meshD(r)*4; float L[12]; for(int q=0;q<4;q++){ L[q]=Ca*r.M[q]-Sa*r.M[4+q]; L[4+q]=Sa*r.M[q]+Ca*r.M[4+q]; L[8+q]=r.M[8+q]; }
        PartI&P=((PartI*)ptb.p)[uP[i]+j]; for(int row=0;row<3;row++){ float s2=r.sc[row]*r.sc[row]; float d=0; for(int q=0;q<3;q++){ P.r[row*4+q]=L[q*4+row]/s2; d-=P.r[row*4+q]*L[q*4+3]; } P.r[row*4+3]=d; } P.sc[0]=r.sc[0];P.sc[1]=r.sc[1];P.sc[2]=r.sc[2];P.sc[3]=0; P.mat=(uint32_t)r.mat; P.seed=(uint32_t)r.seed-7919u*gu[i].c; P.a=P.b=0;
        Vx*sv=(Vx*)pv+m[0]; for(uint32_t q=0;q<m[1];q++){ Vx o; float n[3],w[3]; dec(sv[q].n,n); for(int e=0;e<3;e++){ n[e]/=r.sc[e]*r.sc[e]; } for(int e=0;e<3;e++){ o.p[e]=L[e*4]*sv[q].p[0]+L[e*4+1]*sv[q].p[1]+L[e*4+2]*sv[q].p[2]+L[e*4+3]; w[e]=L[e*4]*n[0]+L[e*4+1]*n[1]+L[e*4+2]*n[2]; } enc(w,o.n); tv.push_back(o); }
        uint32_t*st=pt+m[2]*3; for(uint32_t q=0;q<m[3]*3;q++) ti.push_back(st[q]+vo); for(uint32_t q=0;q<m[3];q++) ((uint32_t*)tpb.p)[uT[i]+to+q]=uP[i]+j; vo+=m[1]; to+=m[3]; }
      memcpy((char*)vb.p+(nV+(uint64_t)uV[i])*16,tv.data(),tv.size()*16); memcpy((char*)tb.p+(nT+(uint64_t)uT[i])*12,ti.data(),ti.size()*4); };
    std::vector<std::thread> th; std::atomic<uint32_t> nx{0}; for(int w=0;w<6;w++) th.emplace_back([&]{ for(uint32_t i;(i=nx++)<nU;) one(i); }); for(auto&x:th) x.join(); }
  std::vector<AS> bl(nm); VkCommandBuffer cb=g.cmd(); { // 每种零件一棵底层树
    std::vector<VkAccelerationStructureGeometryKHR> ge(nm); std::vector<VkAccelerationStructureBuildGeometryInfoKHR> bi(nm); std::vector<VkAccelerationStructureBuildRangeInfoKHR> ri(nm); std::vector<const VkAccelerationStructureBuildRangeInfoKHR*> pr(nm); std::vector<VkDeviceSize> so(nm),sz(nm),ao(nm); VkDeviceSize st=0,at=0;
    for(uint32_t i=0;i<nm;i++){ uint32_t*m=mi+i*4; ge[i]={1000150006,0,0,{},1}; ge[i].geometry.triangles={1000150005,0,106,{vb.addr+m[0]*16ull},16,m[1]-1,1,{tb.addr+m[2]*12ull},{0}}; bi[i]={1000150000,0,1,4,0,0,0,1,&ge[i],0,{0}}; VkAccelerationStructureBuildSizesInfoKHR s{1000150020,0,0,0,0}; g.asSizes(g.dev,1,&bi[i],&m[3],&s); so[i]=st; st+=(s.buildScratchSize+255)&~255ull; ao[i]=at; sz[i]=s.accelerationStructureSize; at+=(sz[i]+255)&~255ull; ri[i]={m[3],0,0,0}; pr[i]=&ri[i]; }
    Buf am=g.buf(at,0x100020),sc=g.buf(st+256,0x20); for(uint32_t i=0;i<nm;i++){ VkAccelerationStructureCreateInfoKHR ci{1000150017,0,0,am.b,ao[i],sz[i],1,0}; VK(g.createAS(g.dev,&ci,0,&bl[i].h)); VkAccelerationStructureDeviceAddressInfoKHR ai{1000150002,0,bl[i].h}; bl[i].addr=g.asAddr(g.dev,&ai); bi[i].dstAccelerationStructure=bl[i].h; bi[i].scratchData.deviceAddress=((sc.addr+127)&~127ull)+so[i]; }
    g.begin(cb); g.cmdBuildAS(cb,nm,bi.data(),pr.data()); g.submitWait(cb); g.freeBuf(sc); }
  std::vector<AS> ub(nU); { VkDeviceSize ms=0; std::vector<VkAccelerationStructureGeometryKHR> ge(nU); for(uint32_t i=0;i<nU;i++){ uint32_t nt=uT[i+1]-uT[i]; ge[i]={1000150006,0,0,{},1}; ge[i].geometry.triangles={1000150005,0,106,{vb.addr+(nV+(uint64_t)uV[i])*16},16,uV[i+1]-uV[i]-1,1,{tb.addr+(nT+(uint64_t)uT[i])*12},{0}}; VkAccelerationStructureBuildGeometryInfoKHR b{1000150000,0,1,4,0,0,0,1,&ge[i],0,{0}}; VkAccelerationStructureBuildSizesInfoKHR s{1000150020,0,0,0,0}; g.asSizes(g.dev,1,&b,&nt,&s); ub[i].mem=g.buf(s.accelerationStructureSize,0x100020); VkAccelerationStructureCreateInfoKHR ci{1000150017,0,0,ub[i].mem.b,0,s.accelerationStructureSize,1,0}; VK(g.createAS(g.dev,&ci,0,&ub[i].h)); VkAccelerationStructureDeviceAddressInfoKHR ai{1000150002,0,ub[i].h}; ub[i].addr=g.asAddr(g.dev,&ai); ms=std::max(ms,s.buildScratchSize); }
    if(nU){ Buf sc=g.buf(ms+256,0x20); for(uint32_t i=0;i<nU;i++){ VkAccelerationStructureBuildGeometryInfoKHR b{1000150000,0,1,4,0,0,ub[i].h,1,&ge[i],0,{(sc.addr+127)&~127ull}}; VkAccelerationStructureBuildRangeInfoKHR r{uT[i+1]-uT[i],0,0,0}; const VkAccelerationStructureBuildRangeInfoKHR*p=&r; vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb); g.cmdBuildAS(cb,1,&b,&p); g.submitWait(cb); } g.freeBuf(sc); } }
  Buf inst=g.buf(cap*64ull,0x80020), info=g.buf(cap*64ull,0x20),instP=g.buf(cap*64ull,0x80020), par=g.buf(256+128+SkyLut::SW*SkyLut::SH*16ull,0x20), lamps=g.buf(std::max(1u,nLm)*32ull,0x20);
  struct Info{ uint32_t vo,to,mat,seed; float sc[4]; }; Info*nf=(Info*)info.p; auto*ip=(VkAccelerationStructureInstanceKHR*)inst.p,*iq=(VkAccelerationStructureInstanceKHR*)instP.p;
  std::vector<uint32_t> prox; for(uint32_t i=0;i<N;i++) if(meshP(rec[i])>=0) prox.push_back(i); uint32_t NP=prox.size(),PB=cap; // 替身的说明从 PB 开始
  for(uint32_t i=0;i<NP;i++){ Rec&r=rec[prox[i]]; uint32_t*m=mi+meshP(r)*4; nf[PB+i]={m[0],m[2],(uint32_t)r.mat,(uint32_t)r.seed,{r.sc[0],r.sc[1],r.sc[2],0}}; }
  for(uint32_t i=0;i<N;i++){ if(meshD(rec[i])==4095u) continue; uint32_t*m=mi+meshD(rec[i])*4; nf[i]={m[0],m[2],(uint32_t)rec[i].mat,(uint32_t)rec[i].seed,{rec[i].sc[0],rec[i].sc[1],rec[i].sc[2],0}}; }
  VkAccelerationStructureGeometryKHR gi{1000150006,0,2,{},1}; gi.geometry.instances={1000150004,0,0,{inst.addr}}; VkAccelerationStructureGeometryKHR gip=gi; gip.geometry.instances.data.deviceAddress=instP.addr; AS tl,tlP; Buf scr,scrP; { VkAccelerationStructureBuildGeometryInfoKHR bi{1000150000,0,0,4,0,0,0,1,&gi,0,{0}}; VkAccelerationStructureBuildSizesInfoKHR s{1000150020,0,0,0,0}; g.asSizes(g.dev,1,&bi,&cap,&s); tl.mem=g.buf(s.accelerationStructureSize,0x100020); VkAccelerationStructureCreateInfoKHR ci{1000150017,0,0,tl.mem.b,0,s.accelerationStructureSize,0,0}; VK(g.createAS(g.dev,&ci,0,&tl.h)); scr=g.buf(s.buildScratchSize+256,0x20); tlP.mem=g.buf(s.accelerationStructureSize,0x100020); ci.buffer=tlP.mem.b; VK(g.createAS(g.dev,&ci,0,&tlP.h)); scrP=g.buf(s.buildScratchSize+256,0x20); }
  size_t px=(size_t)W*Hh; Buf acc=g.buf(px*16,0x20),aux=g.buf(px*16,0x20),nrm=g.buf(px*16,0x20),sml=g.buf((size_t)((W+3)/4)*((Hh+3)/4)*16*7,0x20),out=g.buf(px*4,0x20,true),dn1=g.buf(px*16,0x20),dn2=g.buf(px*16,0x20);
  std::string dir=v[0]; dir=dir.substr(0,dir.rfind('/')+1); Kernel K[5],PO,DN; const char*kn[5]={"k_prim.spv","k_shade.spv","k_direct.spv","k_fog.spv","k_bounce.spv"}; Buf hit=g.buf(px*16,0x20),rq=g.buf(px*80,0x20); for(int i=0;i<5;i++){ K[i].make(g,(dir+kn[i]).c_str(),true,11,32,true); K[i].bind(g,tl.h,{&par,&vb,&tb,&info,&acc,&aux,&nrm,&lamps,&hit,&rq,&inst},tlP.h); }
  PO.make(g,(dir+"post.spv").c_str(),false,3,80); 
  Kernel DA; DN.make(g,(dir+"denoise.spv").c_str(),false,5,32); DA.make(g,(dir+"denoise.spv").c_str(),false,5,32); DN.bind(g,0,{&acc,&aux,&nrm,&dn1,&dn2}); DA.bind(g,0,{&acc,&aux,&nrm,&dn2,&dn1});
  Kernel PD; PD.make(g,(dir+"post.spv").c_str(),false,3,80); PO.bind(g,0,{&acc,&sml,&out}); PD.bind(g,0,{&dn1,&sml,&out});
  fprintf(stderr,"零件 %u，网格 %u，显存 %.0f MB，准备 %.0f ms\n",N,nm,g.total/1e6,nowMs()-t0);
  FILE*fo=strcmp(v[4],"-")?fopen(v[4],"wb"):stdout; std::vector<unsigned char> rgb(px*3); double tR=nowMs(); int nth=4; std::vector<uint32_t> act; act.reserve(N); uint32_t gmask=getenv("LIMU_GMASK")?atoi(getenv("LIMU_GMASK")):63, tfl=getenv("LIMU_TFLAG")?atoi(getenv("LIMU_TFLAG")):4; const char*tm=getenv("LIMU_TIME");
  SkyLut sky; std::vector<float> skyL(SkyLut::SW*SkyLut::SH*4); float expo=1;
  for(uint32_t fi=0;fi<nF;fi++){ Frame&F=fr[fi]; double a0=nowMs(),tx=0,tg=0; uint32_t sub=std::max(1,(int)F.sub),spp=std::max(1,(int)F.spp),per=(spp+sub-1)/sub; uint32_t vis=0; uint32_t dN=(uint32_t)F.dynN; Dyn*D=dyn+(size_t)F.dynOff;
    if(nLm) memcpy(lamps.p,lampF+(size_t)fi*nLm*8,nLm*32ull);
    for(uint32_t k=0;k<sub;k++){ float u=(k+.5f)/sub,t=F.tA+(F.tB-F.tA)*u; double b0=nowMs();
      std::vector<char> gon(nG); act.clear(); uint32_t tot=0; for(uint32_t i=0;i<nG;i++){ gon[i]=(gmask>>gu[gI[i].a].d&1)&&t>=gL[i]&&t>=gS[i]&&t<gHd[i]; if(gon[i]){ float a=gI[i].b*0.78539816339f; VkAccelerationStructureInstanceKHR q{}; float o[12]={cosf(a),-sinf(a),0,0,sinf(a),cosf(a),0,0,0,0,1,0}; if(F.swayX!=0||F.swayY!=0){ float zc=rec[gm[gI[i].c]].M[11],e=2.0f; auto D=[&](float z,float*d){ float h=z-4; if(h<0)h=0; float q=h/63; q=0.35f*q+0.65f*q*q; float w=sinf(h*0.11f+t*9)*0.12f; d[0]=F.swayX*(q+w*q); d[1]=F.swayY*(q-w*q); }; float d0[2],d1[2]; D(zc-e,d0); D(zc+e,d1); for(int r=0;r<2;r++){ float k=(d1[r]-d0[r])/(2*e); o[r*4+2]=k; o[r*4+3]=(d0[r]+d1[r])/2-k*zc; } } memcpy(q.transform,o,48); q.mask=3; q.instanceCustomIndex=N+maxDyn+i; q.accelerationStructureReference=ub[gI[i].a].addr; memcpy(&ip[tot++],&q,64); } }
      for(uint32_t i=0;i<N;i++) if(meshD(rec[i])!=4095u&&(own[i]<0||nG==0||!gon[own[i]])&&t>=rec[i].tShow&&t<rec[i].tHide) act.push_back(i); uint32_t nA=act.size(); vis=nA;
      std::vector<std::thread> th; auto work=[&](int w){ uint32_t a=(uint64_t)nA*w/nth,b=(uint64_t)nA*(w+1)/nth; float o[12]; for(uint32_t k=a;k<b;k++){ uint32_t i=act[k]; VkAccelerationStructureInstanceKHR q{}; if(xf(rec[i],t,F,o)){ memcpy(q.transform,o,48); q.mask=3; q.accelerationStructureReference=bl[meshD(rec[i])].addr; } q.instanceCustomIndex=i; memcpy(&ip[tot+k],&q,64); } };
      if(nA<2000) { for(int w=0;w<nth;w++) work(w); } else { for(int w=1;w<nth;w++) th.emplace_back(work,w); work(0); for(auto&x:th) x.join(); } tot+=nA;
      uint32_t totP=0; { std::vector<uint32_t> cn(nth); auto wp=[&](int w){ uint32_t a=(uint64_t)NP*w/nth,b=(uint64_t)NP*(w+1)/nth,n=a; float o[12]; for(uint32_t k=a;k<b;k++){ Rec&r=rec[prox[k]]; if(!xf(r,t,F,o)) continue; VkAccelerationStructureInstanceKHR q{}; memcpy(q.transform,o,48); q.mask=3; q.instanceCustomIndex=PB+k; q.accelerationStructureReference=bl[meshP(r)].addr; memcpy(&iq[n++],&q,64); } cn[w]=n-a; }; std::vector<std::thread> t2; for(int w=1;w<nth;w++) t2.emplace_back(wp,w); wp(0); for(auto&x:t2) x.join(); for(int w=0;w<nth;w++){ uint32_t a=(uint64_t)NP*w/nth; if(a!=totP) memmove(&iq[totP],&iq[a],cn[w]*64ull); totP+=cn[w]; } }
      for(uint32_t i=0;i<dN;i++){ uint32_t j=N+i; uint32_t*m=mi+(uint32_t)D[i].mesh*4; nf[j]={m[0],m[2],(uint32_t)D[i].mat,(uint32_t)D[i].seed,{D[i].sc[0],D[i].sc[1],D[i].sc[2],0}}; VkAccelerationStructureInstanceKHR q{}; float o[12]; for(int e=0;e<12;e++) o[e]=D[i].A[e]+(D[i].B[e]-D[i].A[e])*u; memcpy(q.transform,o,48); q.mask=(uint32_t)D[i].mask; q.instanceCustomIndex=j; q.accelerationStructureReference=bl[(uint32_t)D[i].mesh].addr; memcpy(&ip[tot++],&q,64); if(q.mask&2) memcpy(&iq[totP++],&q,64); }
      float*P=(float*)par.p; for(int e=0;e<64;e++) P[e]=F.A[e]+(F.B[e]-F.A[e])*u; auto nrmz=[&](int o){ float l=sqrtf(P[o]*P[o]+P[o+1]*P[o+1]+P[o+2]*P[o+2]); if(l>0){P[o]/=l;P[o+1]/=l;P[o+2]/=l;} }; nrmz(4);nrmz(8);nrmz(12);nrmz(16);nrmz(52);
      { float*Xp=P+64; for(int e=0;e<32;e++) Xp[e]=0; for(int e=0;e<4;e++){ Xp[8+e]=F.ex[4+e]; Xp[12+e]=F.ex[8+e]; }
        if(F.ex[0]>.5f){ V3 Is{P[20],P[21],P[22]},Im=V3{.70f,.84f,1.10f}*F.ex[2]; sky.make(P+16,Is,P+52,Im,F.ex[1],skyL.data()); if(sky.dirty){ memcpy(Xp+32,skyL.data(),skyL.size()*4); sky.dirty=false; }
          V3 Ts=sky.A.trans(1,P[18])*Is,Tm=sky.A.trans(1,P[54])*Im,Cs=sky.A.trans(7,P[18])*Is,Cm=sky.A.trans(7,P[54])*Im; bool day=Ts.x>=Tm.x||(P[18]>-.06f&&Cs.x>Cm.x); V3 D=day?Ts:Tm,C=day?Cs:Cm; if(!day){ for(int e=0;e<3;e++) P[16+e]=P[52+e]; P[23]=0; }
          P[20]=D.x;P[21]=D.y;P[22]=D.z; { float l=.30f*C.x+.60f*C.y+.10f*C.z,k=.42f; Xp[0]=C.x+(l*1.55f-C.x)*k;Xp[1]=C.y+(l*.86f-C.y)*k;Xp[2]=C.z+(l*.62f-C.z)*k; } Xp[3]=1;   // 云的受光色：把落日的正红往橙粉里收一点
          float se=std::max(P[18],0.f); V3 E{sky.irr.x+D.x*se,sky.irr.y+D.y*se,sky.irr.z+D.z*se}; Xp[4]=sky.mean.x+E.x*.035f;Xp[5]=sky.mean.y+E.y*.033f;Xp[6]=sky.mean.z+E.z*.029f; P[36]*=Xp[4];P[37]*=Xp[5];P[38]*=Xp[6]; P[24]=sky.zen.x;P[25]=sky.zen.y;P[26]=sky.zen.z; P[28]=sky.hor.x;P[29]=sky.hor.y;P[30]=sky.hor.z; P[32]=.040f*E.x;P[33]=.036f*E.y;P[34]=.028f*E.z;
          float lum=.3f*(E.x+D.x*.12f)+.6f*(E.y+D.y*.12f)+.1f*(E.z+D.z*.12f); expo=powf(std::max(lum/14.f,1e-6f),-F.ex[3]); } else expo=1; }
      double b1=nowMs(); tx+=b1-b0; vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb);
      VkAccelerationStructureBuildGeometryInfoKHR bi{1000150000,0,0,tfl,0,0,tl.h,1,&gi,0,{(scr.addr+127)&~127ull}}; VkAccelerationStructureBuildRangeInfoKHR ri{tot,0,0,0}; const VkAccelerationStructureBuildRangeInfoKHR*pr=&ri; g.cmdBuildAS(cb,1,&bi,&pr); bi.pGeometries=&gip; bi.dstAccelerationStructure=tlP.h; bi.scratchData.deviceAddress=(scrP.addr+127)&~127ull; ri.primitiveCount=totP; g.cmdBuildAS(cb,1,&bi,&pr); g.barrier(cb);
      uint32_t ind=std::max(1u,(uint32_t)F.ind); struct{ uint32_t W,H,seed,s,b,nL,fl; float iw; } pc{W,Hh,(uint32_t)F.seed,0,bounces,(uint32_t)F.nL,0,(float)ind}; float*Pp=(float*)par.p; bool fog=Pp[39]>0;
      for(uint32_t q=0;q<per;q++){ pc.s=k*per+q; auto D=[&](int n){ K[n].go(cb,&pc,32,(W+7)/8,(Hh+7)/8); g.barrier(cb); }; D(0); D(1); D(2); if(fog) D(3); if(pc.s%ind==0&&bounces>0) D(4); if(q%8==7&&q+1<per){ g.submitWait(cb); vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb); } }
      g.submitWait(cb); tg+=nowMs()-b1; }
    double b2=nowMs(); vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb); int dnN=(int)F.pad0; Kernel*pk=&PO;
    if(dnN>0){ struct{uint32_t W,H,step,pass;float sc,sn,sz,pad;} d{W,Hh,1,0,0,0,0,0}; for(int i=0;i<=dnN;i++){ d.pass=i; d.step=i?1u<<(i-1):0; d.sc=(i==dnN)?1.f:0.f; Kernel&k=(i%2==0)?DN:DA; k.go(cb,&d,32,(W+7)/8,(Hh+7)/8); g.barrier(cb); } // 第 0 遍写 dn1，之后在 dn1/dn2 间来回
      if(dnN%2==0) pk=&PD; else { d.pass=99; DN.go(cb,&d,32,(W+7)/8,(Hh+7)/8); g.barrier(cb); pk=&PD; } }
    struct{ uint32_t W,H,mode,seed; float p[16]; } pp{W,Hh,0,(uint32_t)F.seed,{}}; memcpy(pp.p,F.post,64); pp.p[0]*=expo; uint32_t qx=((W+3)/4+7)/8,qy=((Hh+3)/4+7)/8; for(uint32_t m=0;m<=7;m++){ pp.mode=m; pk->go(cb,&pp,80,m<7?qx:(W+7)/8,m<7?qy:(Hh+7)/8); g.barrier(cb); } g.submitWait(cb);
    uint32_t*q=(uint32_t*)out.p; for(size_t i=0;i<px;i++){ rgb[i*3]=q[i];rgb[i*3+1]=q[i]>>8;rgb[i*3+2]=q[i]>>16; } fwrite(rgb.data(),1,rgb.size(),fo);
    if(tm||fi%60==59||fi+1==nF) fprintf(stderr,"帧 %u/%u 散件 %u  变换 %.0f 显卡 %.0f 后期 %.0f ms  平均 %.0f ms/帧\n",fi+1,nF,vis,tx,tg,nowMs()-b2,(nowMs()-tR)/(fi+1)); (void)a0; }
  fclose(fo); return 0; }
