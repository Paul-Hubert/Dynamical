# src/renderer/util

Vulkan and OpenXR helpers shared by the renderer. Nothing here touches the registry.

## Files

| File | What |
|---|---|
| `vk.h` | includes Vulkan-Hpp with the dynamic dispatch loader |
| `vk_util.h`, `vk_util.cpp` | `checkLayers`, `checkExtensions`, the debug messenger callback, `vkCheckResult` |
| `vmapp.h`, `vmapp.cpp` | `VmaBuffer`, `VmaImage`: move-only RAII wrappers of VMA allocations; `make_buffer`, `make_image` |
| `vma.cpp` | the `VMA_IMPLEMENTATION` translation unit |
| `pipeline.h`, `pipeline.cpp` | `GraphicsPipelineDesc` (one subpass, dynamic viewport and scissor, blending, culling, depth, stencil, specialization), `createGraphicsPipeline`, `loadShader`, `sceneFragmentShader` (`<name>.frag.glsl.spv`, or `<name>.frag.glsl.rt.spv` with ray tracing) |
| `texture.h`, `texture.cpp` | `loadTextureArray`, `makeSolidTexture`, `TexturePixels`, `decodeTextureMips` (CPU mips, sRGB in linear space, alpha coverage kept; worker-safe), `uploadTexture`, `uploadTextureArray` |
| `xr.h`, `xr_util.cpp` | `xrCheckResult` (logs, returns success), `checkXrLayers`, `checkXrExtensions`, `splitExtensionString` |

## Main types and entry points

`createGraphicsPipeline`, `sceneFragmentShader`, `decodeTextureMips`, `VmaBuffer`, `VmaImage`.
