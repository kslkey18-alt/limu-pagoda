// 本项目用到的那一小部分 Vulkan 声明（本机没有 vulkan-headers，按规范手写，避免为此下载安装）
#pragma once
#include <cstdint>
#include <cstddef>
extern "C" {
typedef uint32_t VkFlags; typedef uint32_t VkBool32; typedef uint64_t VkDeviceSize; typedef uint64_t VkDeviceAddress;
typedef int32_t VkResult; typedef int32_t VkEnum;
#define H(o) typedef struct o##_T* o;
H(VkInstance) H(VkPhysicalDevice) H(VkDevice) H(VkQueue) H(VkCommandBuffer) H(VkBuffer) H(VkDeviceMemory) H(VkFence)
H(VkShaderModule) H(VkPipeline) H(VkPipelineLayout) H(VkPipelineCache) H(VkDescriptorSetLayout) H(VkDescriptorPool)
H(VkDescriptorSet) H(VkCommandPool) H(VkSemaphore) H(VkAccelerationStructureKHR) H(VkSampler) H(VkBufferView) H(VkQueryPool)
#undef H
#define S VkEnum sType; const void* pNext;
struct VkApplicationInfo { S const char* pApplicationName; uint32_t applicationVersion; const char* pEngineName; uint32_t engineVersion; uint32_t apiVersion; };
struct VkInstanceCreateInfo { S VkFlags flags; const VkApplicationInfo* pApplicationInfo; uint32_t enabledLayerCount; const char* const* ppEnabledLayerNames; uint32_t enabledExtensionCount; const char* const* ppEnabledExtensionNames; };
struct VkDeviceQueueCreateInfo { S VkFlags flags; uint32_t queueFamilyIndex; uint32_t queueCount; const float* pQueuePriorities; };
struct VkDeviceCreateInfo { S VkFlags flags; uint32_t queueCreateInfoCount; const VkDeviceQueueCreateInfo* pQueueCreateInfos; uint32_t enabledLayerCount; const char* const* ppEnabledLayerNames; uint32_t enabledExtensionCount; const char* const* ppEnabledExtensionNames; const void* pEnabledFeatures; };
struct VkSubmitInfo { S uint32_t waitSemaphoreCount; const VkSemaphore* pWaitSemaphores; const VkFlags* pWaitDstStageMask; uint32_t commandBufferCount; const VkCommandBuffer* pCommandBuffers; uint32_t signalSemaphoreCount; const VkSemaphore* pSignalSemaphores; };
struct VkMemoryAllocateInfo { S VkDeviceSize allocationSize; uint32_t memoryTypeIndex; };
struct VkMemoryAllocateFlagsInfo { S VkFlags flags; uint32_t deviceMask; };
struct VkFenceCreateInfo { S VkFlags flags; };
struct VkBufferCreateInfo { S VkFlags flags; VkDeviceSize size; VkFlags usage; VkEnum sharingMode; uint32_t queueFamilyIndexCount; const uint32_t* pQueueFamilyIndices; };
struct VkMemoryRequirements { VkDeviceSize size, alignment; uint32_t memoryTypeBits; };
struct VkMemoryType { VkFlags propertyFlags; uint32_t heapIndex; };
struct VkMemoryHeap { VkDeviceSize size; VkFlags flags; };
struct VkPhysicalDeviceMemoryProperties { uint32_t memoryTypeCount; VkMemoryType memoryTypes[32]; uint32_t memoryHeapCount; VkMemoryHeap memoryHeaps[16]; };
struct VkBufferDeviceAddressInfo { S VkBuffer buffer; };
struct VkShaderModuleCreateInfo { S VkFlags flags; size_t codeSize; const uint32_t* pCode; };
struct VkPipelineShaderStageCreateInfo { S VkFlags flags; VkEnum stage; VkShaderModule module; const char* pName; const void* pSpecializationInfo; };
struct VkComputePipelineCreateInfo { S VkFlags flags; VkPipelineShaderStageCreateInfo stage; VkPipelineLayout layout; VkPipeline basePipelineHandle; int32_t basePipelineIndex; };
struct VkPushConstantRange { VkFlags stageFlags; uint32_t offset, size; };
struct VkPipelineLayoutCreateInfo { S VkFlags flags; uint32_t setLayoutCount; const VkDescriptorSetLayout* pSetLayouts; uint32_t pushConstantRangeCount; const VkPushConstantRange* pPushConstantRanges; };
struct VkDescriptorSetLayoutBinding { uint32_t binding; VkEnum descriptorType; uint32_t descriptorCount; VkFlags stageFlags; const VkSampler* pImmutableSamplers; };
struct VkDescriptorSetLayoutCreateInfo { S VkFlags flags; uint32_t bindingCount; const VkDescriptorSetLayoutBinding* pBindings; };
struct VkDescriptorPoolSize { VkEnum type; uint32_t descriptorCount; };
struct VkDescriptorPoolCreateInfo { S VkFlags flags; uint32_t maxSets; uint32_t poolSizeCount; const VkDescriptorPoolSize* pPoolSizes; };
struct VkDescriptorSetAllocateInfo { S VkDescriptorPool descriptorPool; uint32_t descriptorSetCount; const VkDescriptorSetLayout* pSetLayouts; };
struct VkDescriptorBufferInfo { VkBuffer buffer; VkDeviceSize offset, range; };
struct VkWriteDescriptorSet { S VkDescriptorSet dstSet; uint32_t dstBinding, dstArrayElement, descriptorCount; VkEnum descriptorType; const void* pImageInfo; const VkDescriptorBufferInfo* pBufferInfo; const VkBufferView* pTexelBufferView; };
struct VkWriteDescriptorSetAccelerationStructureKHR { S uint32_t accelerationStructureCount; const VkAccelerationStructureKHR* pAccelerationStructures; };
struct VkCommandPoolCreateInfo { S VkFlags flags; uint32_t queueFamilyIndex; };
struct VkCommandBufferAllocateInfo { S VkCommandPool commandPool; VkEnum level; uint32_t commandBufferCount; };
struct VkCommandBufferBeginInfo { S VkFlags flags; const void* pInheritanceInfo; };
struct VkMemoryBarrier { S VkFlags srcAccessMask, dstAccessMask; };
struct VkBufferCopy { VkDeviceSize srcOffset, dstOffset, size; };
struct VkPhysicalDeviceFeatures2 { S VkBool32 f[55]; };
struct VkPhysicalDeviceBufferDeviceAddressFeatures { S VkBool32 bufferDeviceAddress, captureReplay, multiDevice; };
struct VkPhysicalDeviceAccelerationStructureFeaturesKHR { S VkBool32 accelerationStructure, captureReplay, indirectBuild, hostCommands, updateAfterBind; };
struct VkPhysicalDeviceRayQueryFeaturesKHR { S VkBool32 rayQuery; };
union VkAddr { VkDeviceAddress deviceAddress; const void* hostAddress; };
struct VkAccelerationStructureGeometryTrianglesDataKHR { S VkEnum vertexFormat; VkAddr vertexData; VkDeviceSize vertexStride; uint32_t maxVertex; VkEnum indexType; VkAddr indexData; VkAddr transformData; };
struct VkAccelerationStructureGeometryAabbsDataKHR { S VkAddr data; VkDeviceSize stride; };
struct VkAccelerationStructureGeometryInstancesDataKHR { S VkBool32 arrayOfPointers; VkAddr data; };
union VkAccelerationStructureGeometryDataKHR { VkAccelerationStructureGeometryTrianglesDataKHR triangles; VkAccelerationStructureGeometryAabbsDataKHR aabbs; VkAccelerationStructureGeometryInstancesDataKHR instances; };
struct VkAccelerationStructureGeometryKHR { S VkEnum geometryType; VkAccelerationStructureGeometryDataKHR geometry; VkFlags flags; };
struct VkAccelerationStructureBuildGeometryInfoKHR { S VkEnum type; VkFlags flags; VkEnum mode; VkAccelerationStructureKHR srcAccelerationStructure, dstAccelerationStructure; uint32_t geometryCount; const VkAccelerationStructureGeometryKHR* pGeometries; const VkAccelerationStructureGeometryKHR* const* ppGeometries; VkAddr scratchData; };
struct VkAccelerationStructureBuildRangeInfoKHR { uint32_t primitiveCount, primitiveOffset, firstVertex, transformOffset; };
struct VkAccelerationStructureBuildSizesInfoKHR { S VkDeviceSize accelerationStructureSize, updateScratchSize, buildScratchSize; };
struct VkAccelerationStructureCreateInfoKHR { S VkFlags createFlags; VkBuffer buffer; VkDeviceSize offset, size; VkEnum type; VkDeviceAddress deviceAddress; };
struct VkAccelerationStructureDeviceAddressInfoKHR { S VkAccelerationStructureKHR accelerationStructure; };
struct VkAccelerationStructureInstanceKHR { float transform[3][4]; uint32_t instanceCustomIndex:24; uint32_t mask:8; uint32_t sbtOffset:24; uint32_t flags:8; uint64_t accelerationStructureReference; };
#undef S
#define F(r,n,...) r n(__VA_ARGS__);
F(VkResult,vkCreateInstance,const VkInstanceCreateInfo*,const void*,VkInstance*)
F(VkResult,vkEnumeratePhysicalDevices,VkInstance,uint32_t*,VkPhysicalDevice*)
F(void,vkGetPhysicalDeviceMemoryProperties,VkPhysicalDevice,VkPhysicalDeviceMemoryProperties*)
F(VkResult,vkCreateDevice,VkPhysicalDevice,const VkDeviceCreateInfo*,const void*,VkDevice*)
F(void,vkGetDeviceQueue,VkDevice,uint32_t,uint32_t,VkQueue*)
F(void*,vkGetDeviceProcAddr,VkDevice,const char*)
F(VkResult,vkCreateBuffer,VkDevice,const VkBufferCreateInfo*,const void*,VkBuffer*)
F(void,vkDestroyBuffer,VkDevice,VkBuffer,const void*)
F(void,vkGetBufferMemoryRequirements,VkDevice,VkBuffer,VkMemoryRequirements*)
F(VkResult,vkAllocateMemory,VkDevice,const VkMemoryAllocateInfo*,const void*,VkDeviceMemory*)
F(void,vkFreeMemory,VkDevice,VkDeviceMemory,const void*)
F(VkResult,vkBindBufferMemory,VkDevice,VkBuffer,VkDeviceMemory,VkDeviceSize)
F(VkResult,vkMapMemory,VkDevice,VkDeviceMemory,VkDeviceSize,VkDeviceSize,VkFlags,void**)
F(VkDeviceAddress,vkGetBufferDeviceAddress,VkDevice,const VkBufferDeviceAddressInfo*)
F(VkResult,vkCreateShaderModule,VkDevice,const VkShaderModuleCreateInfo*,const void*,VkShaderModule*)
F(VkResult,vkCreateDescriptorSetLayout,VkDevice,const VkDescriptorSetLayoutCreateInfo*,const void*,VkDescriptorSetLayout*)
F(VkResult,vkCreatePipelineLayout,VkDevice,const VkPipelineLayoutCreateInfo*,const void*,VkPipelineLayout*)
F(VkResult,vkCreateComputePipelines,VkDevice,VkPipelineCache,uint32_t,const VkComputePipelineCreateInfo*,const void*,VkPipeline*)
F(VkResult,vkCreateDescriptorPool,VkDevice,const VkDescriptorPoolCreateInfo*,const void*,VkDescriptorPool*)
F(VkResult,vkAllocateDescriptorSets,VkDevice,const VkDescriptorSetAllocateInfo*,VkDescriptorSet*)
F(void,vkUpdateDescriptorSets,VkDevice,uint32_t,const VkWriteDescriptorSet*,uint32_t,const void*)
F(VkResult,vkCreateCommandPool,VkDevice,const VkCommandPoolCreateInfo*,const void*,VkCommandPool*)
F(VkResult,vkAllocateCommandBuffers,VkDevice,const VkCommandBufferAllocateInfo*,VkCommandBuffer*)
F(VkResult,vkResetCommandBuffer,VkCommandBuffer,VkFlags)
F(VkResult,vkBeginCommandBuffer,VkCommandBuffer,const VkCommandBufferBeginInfo*)
F(VkResult,vkEndCommandBuffer,VkCommandBuffer)
F(void,vkCmdBindPipeline,VkCommandBuffer,VkEnum,VkPipeline)
F(void,vkCmdBindDescriptorSets,VkCommandBuffer,VkEnum,VkPipelineLayout,uint32_t,uint32_t,const VkDescriptorSet*,uint32_t,const uint32_t*)
F(void,vkCmdPushConstants,VkCommandBuffer,VkPipelineLayout,VkFlags,uint32_t,uint32_t,const void*)
F(void,vkCmdDispatch,VkCommandBuffer,uint32_t,uint32_t,uint32_t)
F(void,vkCmdPipelineBarrier,VkCommandBuffer,VkFlags,VkFlags,VkFlags,uint32_t,const VkMemoryBarrier*,uint32_t,const void*,uint32_t,const void*)
F(void,vkCmdFillBuffer,VkCommandBuffer,VkBuffer,VkDeviceSize,VkDeviceSize,uint32_t)
F(void,vkCmdCopyBuffer,VkCommandBuffer,VkBuffer,VkBuffer,uint32_t,const VkBufferCopy*)
F(VkResult,vkQueueSubmit,VkQueue,uint32_t,const VkSubmitInfo*,VkFence)
F(VkResult,vkCreateFence,VkDevice,const VkFenceCreateInfo*,const void*,VkFence*)
F(VkResult,vkResetFences,VkDevice,uint32_t,const VkFence*)
F(VkResult,vkWaitForFences,VkDevice,uint32_t,const VkFence*,VkBool32,uint64_t)
F(VkResult,vkDeviceWaitIdle,VkDevice)
#undef F
typedef VkResult (*PFN_CreateAS)(VkDevice,const VkAccelerationStructureCreateInfoKHR*,const void*,VkAccelerationStructureKHR*);
typedef void (*PFN_DestroyAS)(VkDevice,VkAccelerationStructureKHR,const void*);
typedef void (*PFN_ASSizes)(VkDevice,VkEnum,const VkAccelerationStructureBuildGeometryInfoKHR*,const uint32_t*,VkAccelerationStructureBuildSizesInfoKHR*);
typedef void (*PFN_CmdBuildAS)(VkCommandBuffer,uint32_t,const VkAccelerationStructureBuildGeometryInfoKHR*,const VkAccelerationStructureBuildRangeInfoKHR* const*);
typedef VkDeviceAddress (*PFN_ASAddr)(VkDevice,const VkAccelerationStructureDeviceAddressInfoKHR*);
}
