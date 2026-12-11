---
title: "src/renderer/util"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/util/`

Vulkan/OpenXR helpers with no registry access: graphics pipeline creation, shader loading, texture decoding and upload, VMA buffer/image RAII wrappers, error checks.

## How it fits together

`createGraphicsPipeline(GraphicsPipelineDesc)` is used by every pass; `sceneFragmentShader(ctx, name)` picks the plain or ray-traced SPIR-V of a scene fragment shader; `loadShader` reads `./resources/shaders/*.spv`. Textures: `decodeTextureMips` (stb, mips, alpha-coverage preserving), `uploadTexture`, `uploadTextureArray`, `loadTextureArray`, `makeSolidTexture`.

## Files

| File | Role |
|---|---|
| [`pipeline.cpp`](../../../src/renderer/util/pipeline.cpp) | loadShader, createGraphicsPipeline, sceneFragmentShader |
| [`pipeline.h`](../../../src/renderer/util/pipeline.h) | GraphicsPipelineDesc (shaders, specialization, vertex input, cull, depth, stencil, blending, attachments) |
| [`texture.cpp`](../../../src/renderer/util/texture.cpp) | image decoding with mip chains, texture and texture-array upload, solid textures |
| [`texture.h`](../../../src/renderer/util/texture.h) | TexturePixels and texture helper declarations |
| [`vk.h`](../../../src/renderer/util/vk.h) | Vulkan-Hpp include with the dynamic dispatch loader (VULKAN_HPP_DISPATCH_LOADER_DYNAMIC) |
| [`vk_util.cpp`](../../../src/renderer/util/vk_util.cpp) | layer/extension checks, debug messenger callback, vkCheckResult |
| [`vk_util.h`](../../../src/renderer/util/vk_util.h) | declarations of vk_util.cpp |
| [`vma.cpp`](../../../src/renderer/util/vma.cpp) | VulkanMemoryAllocator implementation unit (VMA_IMPLEMENTATION) |
| [`vmapp.cpp`](../../../src/renderer/util/vmapp.cpp) | VmaBuffer / VmaImage implementation |
| [`vmapp.h`](../../../src/renderer/util/vmapp.h) | VmaBuffer and VmaImage RAII wrappers |
| [`xr.h`](../../../src/renderer/util/xr.h) | OpenXR includes and helpers (xrCheckResult, layer/extension checks, splitExtensionString) |
| [`xr_util.cpp`](../../../src/renderer/util/xr_util.cpp) | implementation of xr.h helpers |

