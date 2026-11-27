# pass.ui

| | |
|---|---|
| Class | `dy::UIPass` (`src/renderer/passes/ui_pass.h`, `src/renderer/passes/ui_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"ui"`; pass name `UI` — scope Pass |
| Params | none |
| Runs | `update()` on the main thread in `Renderer::render()` (after every system: the ImGui frame was built by the `UI` / `DebugMenu` systems); `record()` on the desktop only, as an overlay in the final render pass after the composite |

## Purpose

Renders Dear ImGui's draw data of the frame (debug menu, plots) over the finished desktop image.

## Behaviour

- Constructor: creates the ImGui context if none exists (dark style), adds the default font, disables the ini file,
  uploads the RGBA8 font atlas, one descriptor set with it, per frame a vertex and an index buffer.
- `supports(VR)` is false; `overlay()` is true: the Renderer creates its desktop pipeline in the final render pass
  (`ClassicRender::getFinalRenderpass`), and the desktop records it after the scene (or the composite).
- `createPipeline`: `uirender.vert.glsl.spv` / `uirender.frag.glsl.spv`, ImGui vertex layout, alpha blending.
- `update`: `ImGui::Render()`; with draw data, grows the frame's host-visible buffers and copies every command list's
  vertices and indices in.
- `record`: sets the projection from the display size, for each draw command sets the scissor from its clip rectangle
  and draws indexed; restores the full scissor at the end.

## Components and context variables

None: the pass reads ImGui's global state only.

## Side effects

- Creates the global ImGui context when missing; GPU buffers grown on demand.

## Interactions

- After `UI` (`ImGui::NewFrame`) and the systems that build windows (`DebugMenu`); `ImGui::Render()` ends the frame here.
- Captures with `"hide_ui": true` hide it.

## Tests and scenes

`base_interactive.capture.json`, `worlds_stepper.capture.json`, `player_fps.capture.json` (clicks on the UI).
