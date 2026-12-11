---
title: "pass:sky"
kind: pass
generated: tools/gen_reference.py
class: "SkyPass"
scope: ""
---
# pass:sky
Draws the sky (sky colour, sun and moon discs, stars) behind everything as one full-screen triangle; created by every renderer, scenes do not list it.
| | |
|---|---|
| Kind | pass |
| Class | `SkyPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/sky_pass.h:14`](../../../src/renderer/passes/sky_pass.h#L14), [`src/renderer/passes/sky_pass.cpp:8`](../../../src/renderer/passes/sky_pass.cpp#L8) |

## Functionality

`SkyPass` is always the first pass of `Renderer::passes` (src/renderer/renderer.cpp:79): the `Renderer` pushes it before the passes the scene's `renderer.passes` list names, so it exists in every rendered scene and cannot be listed in a scene file (`scene_passes` in src/scene/scene_def.h:67 does not contain it).

Its pipeline layout is only the view set (set 0, `Context::view_layout`); the pipeline draws three vertices without a vertex buffer (`sky.vert.glsl` places one triangle at the far plane and reconstructs the view direction from `inv_viewproj`), with no depth test or write and no culling (src/renderer/passes/sky_pass.cpp:12). The fragment shader is chosen by `sceneFragmentShader(ctx, "sky")`: `sky.frag.glsl.spv`, or `sky.frag.glsl.rt.spv` with ray tracing (two colour attachments: colour and sun, `Context::sceneAttachments()`).

`sky.frag.glsl` evaluates `skyColor` of include/view.glsl from the `Lights` UBO (set 0 binding 3, filled by `Lights::update` from the `Sky` context variable) and adds the discs of the sun and the moon and stars at night. The pass itself never touches the registry: everything it shows comes from the view set the targets write.

## Lifecycle

### `update`

Not overridden (no CPU work).

### `record`

Binds the target's pipeline and the view set, draws 3 vertices (src/renderer/passes/sky_pass.cpp:29). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Creates the pipeline layout (view set only) (src/renderer/passes/sky_pass.cpp:8).

### `createPipeline`

Once per target: `sky.vert.glsl` + `sceneFragmentShader("sky")`, `ctx.sceneAttachments()` colour attachments, no cull, no depth test or write (src/renderer/passes/sky_pass.cpp:12).

### `destroy`

Destroys both pipelines and the layout.

## Expected behaviour

- Always drawn first, on both targets, before the scene passes.
- Writes no depth: everything else covers it.
- Touches no component or context variable.

## Ordering

Drawn first in the scene render pass of each target (`Renderer` pushes it before the listed passes). The `Lights` UBO it reads is written by `Lights::update` at the start of `Renderer::render`, before recording.

## Components (read / write)

_None._

## Context variables (read / write)

_None._

## Side effects

- Creates Vulkan pipelines (shader files ./resources/shaders/sky.vert.glsl.spv, sky.frag.glsl[.rt].spv)
- Records one draw per target per frame

## Tests

- LIGHT.* tests/unit/lighting.cpp (sky colours mirrored on the CPU)
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../../docs/lighting.md)

