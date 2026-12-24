// 逐帧大气：与 limu.cpp 里同一段公式；另外烘一份“太阳仰角×相对方位×视线仰角”的天空图集
#include "../rt/atmos.h"
#include <cstdio>
#include <cstdlib>
int main(){ const int N=2496; std::vector<float> P(N*64),X(N*32); FILE*f=fopen("env_p.bin","rb"); if(fread(P.data(),256,N,f)!=(size_t)N) return 1; fclose(f); f=fopen("env_x.bin","rb"); if(fread(X.data(),128,N,f)!=(size_t)N) return 1; fclose(f);
  std::vector<float> O(N*32); SkyLut sky; std::vector<float> L(SkyLut::SW*SkyLut::SH*4);
  for(int i=0;i<N;i++){ float*p=&P[i*64],*x=&X[i*32],*o=&O[i*32]; for(int e=0;e<32;e++) o[e]=0; auto nz=[&](int a){ float l=sqrtf(p[a]*p[a]+p[a+1]*p[a+1]+p[a+2]*p[a+2]); if(l>0){p[a]/=l;p[a+1]/=l;p[a+2]/=l;} }; nz(16); nz(52); float expo=1;
    if(x[0]>.5f){ V3 Is{p[20],p[21],p[22]},Im=V3{.70f,.84f,1.10f}*x[2]; sky.make(p+16,Is,p+52,Im,x[1],L.data()); V3 Ts=sky.A.trans(1,p[18])*Is,Tm=sky.A.trans(1,p[54])*Im,Cs=sky.A.trans(7,p[18])*Is,Cm=sky.A.trans(7,p[54])*Im; bool day=Ts.x>=Tm.x||(p[18]>-.06f&&Cs.x>Cm.x); V3 D=day?Ts:Tm,C=day?Cs:Cm;
      float d[3]={day?p[16]:p[52],day?p[17]:p[53],day?p[18]:p[54]}; o[0]=1; o[1]=d[0];o[2]=d[1];o[3]=d[2]; o[4]=D.x;o[5]=D.y;o[6]=D.z; { float l=.30f*C.x+.60f*C.y+.10f*C.z,k=.42f; o[7]=C.x+(l*1.55f-C.x)*k;o[8]=C.y+(l*.86f-C.y)*k;o[9]=C.z+(l*.62f-C.z)*k; }
      float se=std::max(d[2],0.f); V3 E{sky.irr.x+D.x*se,sky.irr.y+D.y*se,sky.irr.z+D.z*se}; o[10]=sky.mean.x+E.x*.035f;o[11]=sky.mean.y+E.y*.033f;o[12]=sky.mean.z+E.z*.029f; o[13]=.040f*E.x;o[14]=.036f*E.y;o[15]=.028f*E.z; o[16]=sky.zen.x;o[17]=sky.zen.y;o[18]=sky.zen.z;o[19]=sky.hor.x;o[20]=sky.hor.y;o[21]=sky.hor.z; o[22]=sky.irr.x;o[23]=sky.irr.y;o[24]=sky.irr.z; o[25]=day; 
      float lum=.3f*(E.x+D.x*.12f)+.6f*(E.y+D.y*.12f)+.1f*(E.z+D.z*.12f); expo=powf(std::max(lum/14.f,1e-6f),-x[3]); }
    else { o[1]=p[16];o[2]=p[17];o[3]=p[18];o[4]=p[20];o[5]=p[21];o[6]=p[22]; o[10]=p[24]; o[11]=p[25]; o[12]=p[26]; }
    o[26]=expo; }
  f=fopen("env_o.bin","wb"); fwrite(O.data(),128,N,f); fclose(f);
  // 图集：K 档太阳仰角，每格 AW×EH；方位 0..180°（朝太阳加密），视线仰角按平方分布
  const int K=48,AW=64,EH=64; static float el[K]; for(int k=0;k<K;k++){ float u=k/(K-1.f)*2-1; float s=u<0?-1:1,a=fabsf(u); el[k]= s<0? -19.f*powf(a,1.5f) : 62.f*powf(a,1.9f); }
  Atmos A; A.init(1.45f); std::vector<float> T(K*AW*EH*3); Atmos::par(K,[&](int k){ float e=el[k]*3.14159265f/180; V3 s{cosf(e),0,sinf(e)}; for(int j=0;j<EH;j++){ float v=(float)j/(EH-1),ev=v*v*1.5707963f+.0006f; for(int i=0;i<AW;i++){ float u=(float)i/(AW-1),az=u*u*3.14159265f; V3 d{cosf(ev)*cosf(az),cosf(ev)*sinf(az),sinf(ev)}; V3 L=A.radiance(d,s,1.0f); float*o=&T[((k*EH+j)*AW+i)*3]; o[0]=L.x;o[1]=L.y;o[2]=L.z; } } });
  f=fopen("atlas.bin","wb"); int h[4]={K,EH,AW,3}; fwrite(h,16,1,f); fwrite(el,4,K,f); fwrite(T.data(),4,T.size(),f); fclose(f); printf("图集 %d 档 %dx%d，仰角 %.1f..%.1f\n",K,AW,EH,el[0],el[K-1]); }
