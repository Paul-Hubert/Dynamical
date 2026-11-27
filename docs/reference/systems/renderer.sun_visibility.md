# renderer.sun_visibility

| | |
|---|---|
| Class | `dy::SunVisibility` (`src/renderer/lighting/sun_visibility.h`, `src/renderer/lighting/sun_visibility.cpp`) |
| Registered | not a system: one per render target, owned by `ClassicRender` and `VRRender`, only with ray tracing — scope Pass |
| Params | `RenderSettings::lighting[target]` (`traced_range`, `sun_rays`) through `ViewUBO::lighting` |
| Runs | `beginFrame()` in the target's `updateView`; `beginScene`, `endScene`, `trace`, `composite` while the target records (worker thread) |

## Purpose

With ray tracing, what a target draws its scene in and how the sun's light reaches the image it shows
(docs/lighting.md, "The sun's visibility"): the scene passes draw `colour` (everything but the directional light;
alpha how far over its surface the ray to the sun starts) and `sun` (what that light adds unshadowed) apart; rays to
points of the sun's disc within the traced range give the visibility per pixel; it is blended over time with what the
same point of the world saw before; the composite brings colour + sun x visibility into the target's image.

## Behaviour

- Constructor (per eye extent): scene render pass with RGBA16F colour, B10G11R11 sun, `ctx.sceneDepthFormat()` depth
  (with a stencil where available), all stored and then read; a visibility render pass (RGBA16F); nearest and linear
  samplers; set 1 of four images; pipelines `fullscreen.vert` + `sun_visibility.rt.frag` (trace),
  `sun_resolve.frag` (resolve), `composite.frag` (in the target's final pass). Per eye: colour, sun, depth (and a
  depth-only view to read), rays, two visibility images, framebuffers and sets.
- `beginFrame`: swaps which visibility image this frame writes, counts history frames.
- `beginScene`: begins the scene pass (colour cleared to (0,0,0,1): alpha 1 is "the ray starts on the surface"; sun
  cleared to 0; depth 1, stencil 0), sets viewport and scissor. `endScene` ends it.
- `trace`: fullscreen draw of the rays into `rays`, then the resolve into `visibility[current]` reading
  `visibility[1 - current]`, with the history length pushed (0 on the first frame).
- `composite`: fullscreen draw inside the target's final pass reading colour, sun and `visibility[current]`.

## Components and context variables

None: it only uses the view set the target gives it (the registry reference is unused).

## Side effects

- GPU images per eye (window size), fullscreen draws in the target's command buffer; GPU zones `Sun rays (...)`,
  `Composite (...)` are opened by the targets.

## Interactions

- Scene passes draw into its scene pass (`ScenePass::overlay()` false); overlays draw after the composite.
- Needs the top level structure of `renderer.ray_scene` (binding 4) and the probes for beyond the traced range.

## Tests and scenes

Captures `lighting*.capture.json` with ray tracing (goldens are without).
