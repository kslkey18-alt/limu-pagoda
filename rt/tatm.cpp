#include "atmos.h"
#include <cstdio>
#include <cstring>
#include <chrono>
int main(){ SkyLut S; std::vector<float> o(SkyLut::SW*SkyLut::SH*4); for(float el:{50.f,20.f,8.f,2.f,-2.f,-5.f}){ float a=el*.0174533f; float s[3]={cosf(a),0,sinf(a)},m[3]={-1,0,0}; auto t=std::chrono::steady_clock::now(); S.make(s,{16,16,16},m,{0,0,0},1.5f,o.data()); double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count(); V3 T=S.A.trans(1,s[2])*16; V3 d1=S.A.radiance({.9998f,0,.02f},{s[0],0,s[2]},1)*16,d2=S.A.radiance({-.9998f,0,.02f},{s[0],0,s[2]},1)*16; printf("仰角 %5.1f  直射 %.2f %.2f %.2f  天顶 %.3f %.3f %.3f  平均 %.3f %.3f %.3f  日侧地平 %.2f %.2f %.2f  对侧 %.2f %.2f %.2f  %.0f ms\n",el,T.x,T.y,T.z,S.zen.x,S.zen.y,S.zen.z,S.mean.x,S.mean.y,S.mean.z,d1.x,d1.y,d1.z,d2.x,d2.y,d2.z,ms); } }
