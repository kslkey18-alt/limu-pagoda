#include "vkcore.h"
#include <cmath>
int main(int c,char**v){
  uint32_t N=c>1?atoi(v[1]):100000, B=c>2?atoi(v[2]):2; Gpu g; g.init();
  // 单位立方体（每面 2 三角）
  float P[8][3]; for(int i=0;i<8;i++){P[i][0]=i&1?1:-1;P[i][1]=i&2?1:-1;P[i][2]=i&4?1:-1;}
  uint32_t I[36]={0,1,3,0,3,2,4,7,5,4,6,7,0,5,1,0,4,5,2,3,7,2,7,6,0,2,6,0,6,4,1,5,7,1,7,3};
  Buf vb=g.buf(sizeof P,0x80020),ib=g.buf(sizeof I,0x80020); memcpy(vb.p,P,sizeof P); memcpy(ib.p,I,sizeof I);
  auto build=[&](VkCommandBuffer cb,VkAccelerationStructureGeometryKHR&ge,uint32_t cnt,int type,VkFlags fl,AS&as,Buf&scr){
    VkAccelerationStructureBuildGeometryInfoKHR bi{1000150000,0,type,fl,0,0,0,1,&ge,0,{0}}; VkAccelerationStructureBuildSizesInfoKHR sz{1000150020,0,0,0,0};
    g.asSizes(g.dev,1,&bi,&cnt,&sz);
    if(!as.h){ as.mem=g.buf(sz.accelerationStructureSize,0x100000|0x20); VkAccelerationStructureCreateInfoKHR ci{1000150017,0,0,as.mem.b,0,sz.accelerationStructureSize,type,0}; VK(g.createAS(g.dev,&ci,0,&as.h));
      VkAccelerationStructureDeviceAddressInfoKHR ai{1000150002,0,as.h}; as.addr=g.asAddr(g.dev,&ai); scr=g.buf(sz.buildScratchSize+256,0x20); printf("加速结构 %.2f MB, 临时 %.2f MB\n",sz.accelerationStructureSize/1e6,sz.buildScratchSize/1e6); }
    bi.dstAccelerationStructure=as.h; bi.scratchData.deviceAddress=(scr.addr+127)&~127ull; VkAccelerationStructureBuildRangeInfoKHR r{cnt,0,0,0}; const VkAccelerationStructureBuildRangeInfoKHR* pr=&r; g.cmdBuildAS(cb,1,&bi,&pr); };
  VkAccelerationStructureGeometryKHR gt{1000150006,0,0,{},1}; gt.geometry.triangles={1000150005,0,106,{vb.addr},12,7,1,{ib.addr},{0}};
  AS blas,tlas; Buf s1,s2; VkCommandBuffer cb=g.cmd(); g.begin(cb); build(cb,gt,12,1,4,blas,s1); g.submitWait(cb);
  Buf inst=g.buf(N*64ull,0x80020); auto*in=(VkAccelerationStructureInstanceKHR*)inst.p; srand(1); auto R=[]{return rand()/(float)RAND_MAX;};
  for(uint32_t i=0;i<N;i++){ float h=R()*60, r=(16-h*0.12f)*sqrtf(0.4f+0.6f*R()), a=R()*6.2832f, y=a+(R()-.5f)*.2f; float sx=.05f+R()*.1f,sy=.4f+R()*.8f,sz=.05f+R()*.1f; if(i==0){r=0;h=-1;sx=sy=400;sz=1;y=0;}
    float C=cosf(y),S=sinf(y); VkAccelerationStructureInstanceKHR q{}; float m[3][4]={{C*sx,-S*sy,0,r*cosf(a)},{S*sx,C*sy,0,r*sinf(a)},{0,0,sz,h}}; memcpy(q.transform,m,48); q.mask=255; q.flags=0; q.accelerationStructureReference=blas.addr; in[i]=q; }
  VkAccelerationStructureGeometryKHR gi{1000150006,0,2,{},1}; gi.geometry.instances={1000150004,0,0,{inst.addr}};
  for(int k=0;k<4;k++){ double t=nowMs(); vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb); build(cb,gi,N,0,k<2?4:8,tlas,s2); g.submitWait(cb); printf("顶层重建 %u 个实例: %.1f ms\n",N,nowMs()-t); }
  uint32_t W=1920,Hh=1080; Buf acc=g.buf(W*Hh*16ull,0x20,true); Kernel k; k.make(g,"bench.spv",true,1,16); k.bind(g,tlas.h,{&acc});
  for(uint32_t f=0;f<12;f++){ uint32_t pc[4]={W,Hh,f,B}; double t=nowMs(); vkResetCommandBuffer(cb,0); g.begin(cb); g.barrier(cb); k.go(cb,pc,16,(W+7)/8,(Hh+7)/8); g.barrier(cb); g.submitWait(cb); if(f==0||f>8) printf("第 %u 遍 1080p, 弹 %u 次: %.1f ms\n",f,B,nowMs()-t); }
  FILE*o=fopen("../test/bench.ppm","wb"); fprintf(o,"P6 %u %u 255\n",W,Hh); float*a=(float*)acc.p; for(uint32_t i=0;i<W*Hh;i++){unsigned char q[3];for(int j=0;j<3;j++){float x=a[i*4+j]/a[i*4+3]; x=x/(1+x); q[j]=(unsigned char)(255*powf(x,1/2.2f));} fwrite(q,1,3,o);} fclose(o);
  printf("显存合计 %.0f MB\n",g.total/1e6);
}
