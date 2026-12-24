#pragma once
#include "vkmini.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <chrono>
#define VK(x) do{ VkResult _r=(x); if(_r!=0){ fprintf(stderr,"Vulkan 出错 %d @ %s:%d  %s\n",_r,__FILE__,__LINE__,#x); exit(1);} }while(0)
static inline double nowMs(){ using namespace std::chrono; return duration<double,std::milli>(steady_clock::now().time_since_epoch()).count(); }
struct Buf { VkBuffer b=0; VkDeviceMemory m=0; VkDeviceSize size=0; void* p=nullptr; VkDeviceAddress addr=0; };
struct AS { VkAccelerationStructureKHR h=0; Buf mem; VkDeviceAddress addr=0; };
struct Gpu {
  VkInstance inst; VkPhysicalDevice pd; VkDevice dev; VkQueue q; VkCommandPool pool; VkFence fence;
  VkPhysicalDeviceMemoryProperties mp;
  PFN_CreateAS createAS; PFN_DestroyAS destroyAS; PFN_ASSizes asSizes; PFN_CmdBuildAS cmdBuildAS; PFN_ASAddr asAddr;
  VkDeviceSize total=0;
  void init(){
    VkApplicationInfo ai{0,0,"limu",1,"limu",1,(1u<<22)|(2u<<12)};
    VkInstanceCreateInfo ici{1,0,0,&ai,0,0,0,0}; VK(vkCreateInstance(&ici,0,&inst));
    uint32_t n=1; VkResult r=vkEnumeratePhysicalDevices(inst,&n,&pd); if(n<1||r<0){fprintf(stderr,"没有可用的 Vulkan 设备\n");exit(1);}
    vkGetPhysicalDeviceMemoryProperties(pd,&mp);
    VkPhysicalDeviceRayQueryFeaturesKHR rq{1000348013,0,1};
    VkPhysicalDeviceAccelerationStructureFeaturesKHR af{1000150013,&rq,1,0,0,0,0};
    VkPhysicalDeviceBufferDeviceAddressFeatures bf{1000257000,&af,1,0,0};
    float pr=1; VkDeviceQueueCreateInfo qi{2,0,0,0,1,&pr};
    const char* ext[]={"VK_KHR_acceleration_structure","VK_KHR_ray_query","VK_KHR_deferred_host_operations"};
    VkDeviceCreateInfo di{3,&bf,0,1,&qi,0,0,3,ext,0}; VK(vkCreateDevice(pd,&di,0,&dev));
    vkGetDeviceQueue(dev,0,0,&q);
    VkCommandPoolCreateInfo pi{39,0,2,0}; VK(vkCreateCommandPool(dev,&pi,0,&pool));
    VkFenceCreateInfo fi{8,0,0}; VK(vkCreateFence(dev,&fi,0,&fence));
    createAS=(PFN_CreateAS)vkGetDeviceProcAddr(dev,"vkCreateAccelerationStructureKHR");
    destroyAS=(PFN_DestroyAS)vkGetDeviceProcAddr(dev,"vkDestroyAccelerationStructureKHR");
    asSizes=(PFN_ASSizes)vkGetDeviceProcAddr(dev,"vkGetAccelerationStructureBuildSizesKHR");
    cmdBuildAS=(PFN_CmdBuildAS)vkGetDeviceProcAddr(dev,"vkCmdBuildAccelerationStructuresKHR");
    asAddr=(PFN_ASAddr)vkGetDeviceProcAddr(dev,"vkGetAccelerationStructureDeviceAddressKHR");
    if(!createAS||!asSizes||!cmdBuildAS||!asAddr){fprintf(stderr,"驱动没有加速结构函数\n");exit(1);}
  }
  // cached=true：CPU 要读回的缓冲（带缓存且一致）
  Buf buf(VkDeviceSize size, VkFlags usage, bool cached=false){
    Buf o; o.size=size<16?16:size;
    VkBufferCreateInfo bi{12,0,0,o.size,usage|0x00020000,0,0,0}; VK(vkCreateBuffer(dev,&bi,0,&o.b));
    VkMemoryRequirements mr; vkGetBufferMemoryRequirements(dev,o.b,&mr);
    VkFlags want=cached?0xE:0x6; int t=-1;
    for(uint32_t i=0;i<mp.memoryTypeCount;i++) if((mr.memoryTypeBits>>i&1)&&(mp.memoryTypes[i].propertyFlags&want)==want){ t=i; break; }
    if(t<0){fprintf(stderr,"找不到合适的内存类型\n");exit(1);}
    VkMemoryAllocateFlagsInfo fl{1000060000,0,2,0}; VkMemoryAllocateInfo mi{5,&fl,mr.size,(uint32_t)t};
    VK(vkAllocateMemory(dev,&mi,0,&o.m)); VK(vkBindBufferMemory(dev,o.b,o.m,0)); VK(vkMapMemory(dev,o.m,0,~0ull,0,&o.p));
    VkBufferDeviceAddressInfo ai{1000244001,0,o.b}; o.addr=vkGetBufferDeviceAddress(dev,&ai); total+=mr.size; return o;
  }
  void freeBuf(Buf&b){ if(b.b){vkDestroyBuffer(dev,b.b,0);vkFreeMemory(dev,b.m,0);} b=Buf(); }
  VkCommandBuffer cmd(){ VkCommandBufferAllocateInfo a{40,0,pool,0,1}; VkCommandBuffer c; VK(vkAllocateCommandBuffers(dev,&a,&c)); return c; }
  void begin(VkCommandBuffer c){ VkCommandBufferBeginInfo b{42,0,1,0}; VK(vkBeginCommandBuffer(c,&b)); }
  void submitWait(VkCommandBuffer c){ VK(vkEndCommandBuffer(c)); VkSubmitInfo s{4,0,0,0,0,1,&c,0,0}; VK(vkQueueSubmit(q,1,&s,fence));
    VkResult r=vkWaitForFences(dev,1,&fence,1,60ull*1000000000ull); if(r!=0){fprintf(stderr,"显卡超时或挂起 %d\n",r);exit(3);} VK(vkResetFences(dev,1,&fence)); }
  void barrier(VkCommandBuffer c){ VkMemoryBarrier b{46,0,0x18000|0x40|0x400000,0x18000|0x60|0x600000}; vkCmdPipelineBarrier(c,0x10000|0x4000,0x10000|0x4000,0,1,&b,0,0,0,0); }
  VkShaderModule shader(const char* f){ FILE*fp=fopen(f,"rb"); if(!fp){fprintf(stderr,"读不到着色器 %s\n",f);exit(1);} fseek(fp,0,2); long n=ftell(fp); rewind(fp); std::vector<uint32_t> d(n/4); if(fread(d.data(),1,n,fp)!=(size_t)n)exit(1); fclose(fp);
    VkShaderModuleCreateInfo si{16,0,0,(size_t)n,d.data()}; VkShaderModule m; VK(vkCreateShaderModule(dev,&si,0,&m)); return m; }
};
// 一个计算管线：第 0 号绑定可选为加速结构，其余都是存储缓冲
struct Kernel {
  VkPipeline p; VkPipelineLayout pl; VkDescriptorSetLayout sl; VkDescriptorSet ds; bool hasAS; int nb;
  void make(Gpu&g,const char* spv,bool as,int nbuf,uint32_t pcSize,bool as2=false){
    hasAS=as; nb=nbuf; std::vector<VkDescriptorSetLayoutBinding> b;
    if(as) b.push_back({0,1000150000,1,0x20,0});
    for(int i=0;i<nbuf;i++) b.push_back({(uint32_t)(i+(as?1:0)),7,1,0x20,0}); if(as2) b.push_back({(uint32_t)nbuf+1,1000150000,1,0x20,0});
    VkDescriptorSetLayoutCreateInfo li{32,0,0,(uint32_t)b.size(),b.data()}; VK(vkCreateDescriptorSetLayout(g.dev,&li,0,&sl));
    VkPushConstantRange r{0x20,0,pcSize}; VkPipelineLayoutCreateInfo pi{30,0,0,1,&sl,pcSize?1u:0u,&r}; VK(vkCreatePipelineLayout(g.dev,&pi,0,&pl));
    VkComputePipelineCreateInfo ci{29,0,0,{18,0,0,0x20,g.shader(spv),"main",0},pl,0,-1}; VK(vkCreateComputePipelines(g.dev,0,1,&ci,0,&p));
    VkDescriptorPoolSize ps[2]={{7,(uint32_t)nbuf},{1000150000,2}}; VkDescriptorPoolCreateInfo dp{33,0,0,1,as?2u:1u,ps}; VkDescriptorPool pool; VK(vkCreateDescriptorPool(g.dev,&dp,0,&pool));
    VkDescriptorSetAllocateInfo da{34,0,pool,1,&sl}; VK(vkAllocateDescriptorSets(g.dev,&da,&ds));
  }
  void bind(Gpu&g,VkAccelerationStructureKHR as,std::vector<Buf*> bs,VkAccelerationStructureKHR as2=0){
    std::vector<VkWriteDescriptorSet> w; std::vector<VkDescriptorBufferInfo> bi(bs.size()); VkWriteDescriptorSetAccelerationStructureKHR wa{1000150007,0,1,&as},wb{1000150007,0,1,&as2};
    if(hasAS) w.push_back({35,&wa,ds,0,0,1,1000150000,0,0,0}); if(as2) w.push_back({35,&wb,ds,(uint32_t)bs.size()+1,0,1,1000150000,0,0,0});
    for(size_t i=0;i<bs.size();i++){ bi[i]={bs[i]->b,0,~0ull}; w.push_back({35,0,ds,(uint32_t)(i+(hasAS?1:0)),0,1,7,0,&bi[i],0}); }
    vkUpdateDescriptorSets(g.dev,(uint32_t)w.size(),w.data(),0,0);
  }
  void go(VkCommandBuffer c,const void* pc,uint32_t n,uint32_t x,uint32_t y){ vkCmdBindPipeline(c,1,p); vkCmdBindDescriptorSets(c,1,pl,0,1,&ds,0,0); if(n) vkCmdPushConstants(c,pl,0x20,0,n,pc); vkCmdDispatch(c,x,y,1); }
};
