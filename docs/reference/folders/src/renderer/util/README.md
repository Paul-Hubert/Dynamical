# src/renderer/util

Helpers shared by the renderer. No ECS access.

## Files

| File | What it is |
|---|---|
| [`vk.h`](../../../../../../src/renderer/util/vk.h) | includes Vulkan-Hpp with the dynamic dispatch loader (`VULKAN_HPP_DISPATCH_LOADER_DYNAMIC`) |
| [`vk_util.h`](../../../../../../src/renderer/util/vk_util.h), [`vk_util.cpp`](../../../../../../src/renderer/util/vk_util.cpp) | `checkLayers`, `checkExtensions`, the debug messenger callback, `vkCheckResult` |
| [`vma.cpp`](../../../../../../src/renderer/util/vma.cpp) | the VulkanMemoryAllocator implementation unit |
| [`vmapp.h`](../../../../../../src/renderer/util/vmapp.h), [`vmapp.cpp`](../../../../../../src/renderer/util/vmapp.cpp) | `VmaBuffer`, `VmaImage`: RAII wrappers of VMA allocations (`ready` set once their upload completed) |
| [`pipeline.h`](../../../../../../src/renderer/util/pipeline.h), [`pipeline.cpp`](../../../../../../src/renderer/util/pipeline.cpp) | `GraphicsPipelineDesc` (one subpass, dynamic viewport and scissor, cull, depth, blend, colour attachment count, stencil test), `createGraphicsPipeline`, `loadShader`, `sceneFragmentShader(ctx, name)` (`<name>.frag.glsl.spv`, or `.rt.spv` with ray tracing) |
| [`texture.h`](../../../../../../src/renderer/util/texture.h), [`texture.cpp`](../../../../../../src/renderer/util/texture.cpp) | `loadTextureArray`, `makeSolidTexture`, `TexturePixels`, `decodeTextureMips` (CPU, worker-safe: linear-space mips, alpha-coverage preserving), `uploadTexture`, `uploadTextureArray` |
| [`xr.h`](../../../../../../src/renderer/util/xr.h), [`xr_util.cpp`](../../../../../../src/renderer/util/xr_util.cpp) | OpenXR includes, `xrCheckResult`, `checkXrLayers`, `checkXrExtensions`, `splitExtensionString` |

## Around it

Parent: [src/renderer](../README.md). Uploads go through `Transfer` in [context](../context/README.md).
