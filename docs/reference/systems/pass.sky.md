# pass.sky

| | |
|---|---|
| Class | `dy::SkyPass` (`src/renderer/passes/sky_pass.h`, `src/renderer/passes/sky_pass.cpp`) |
| Registered | not a system: created first by the `Renderer` constructor for every scene (scenes do not list it); pass name `Sky` — scope Pass |
| Params | none |
| Runs | recorded first in every target, desktop and headset (each eye), in the scene render pass |

## Purpose

Draws the sky behind everything: the sky colour (`skyColor` of `include/view.glsl`, which the fog and the rays that
miss also read), the discs of the sun and of the moon, and stars at night.

## Behaviour

- Constructor: a pipeline layout with only the view set layout (`ctx.view_layout`).
- `createPipeline`: one triangle over the screen without a vertex buffer (`sky.vert.glsl.spv`, at the far plane),
  fragment shader from `sceneFragmentShader(ctx, "sky")` (the `.rt` variant with ray tracing), as many colour
  attachments as `ctx.sceneAttachments()` (2 with ray tracing: colour and sun), no culling, no depth test or write.
- `update`: none.
- `record`: binds the target's pipeline and the view set, draws 3 vertices.

The sky's colours, sun and moon directions come from the `LightsUBO` (binding 3) that `Lights` fills.

## Components and context variables

None: the pass touches no registry state.

## Side effects

- GPU: one fullscreen draw per view. Shaders `resources/shaders/sky.vert.glsl.spv`, `sky.frag.glsl.spv` /
  `sky.frag.glsl.rt.spv`.

## Interactions

- Reads what `renderer.lights` wrote into the lights buffer of the frame.
- Every other scene pass draws over it.

## Tests and scenes

Every capture (`tests/capture/*.capture.json`); `LIGHT.1` to `LIGHT.4` (`tests/unit/lighting.cpp`) cover the sky model
it mirrors (`logic/sky/sky.h`).
