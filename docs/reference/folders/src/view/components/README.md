# src/view/components

Data types of the viewer: two context variables written from the window, and the component that makes an entity drawn by a glTF model.

## Files

| File | What it holds |
|---|---|
| [`input.h`](../../../../../../src/view/components/input.h) | [Input](../../../../components/Input.md) (context): the window's keys as actions, mouse, text, focus, size of this frame; written by the [Input](../../../../systems/Input.md) and [UI](../../../../systems/UI.md) systems |
| [`model_renderable.h`](../../../../../../src/view/components/model_renderable.h) | [ModelRenderable](../../../../components/ModelRenderable.md) (component): draw another entity's `ModelC` at this `Transform`, with a tint; scenes declare it as `{ "path", "tint" }` (registered in `register_view.cpp`, needs the renderer's `ModelManager`) |
| [`time.h`](../../../../../../src/view/components/time.h) | [Time](../../../../components/Time.md) (context) and `Date`: the calendar clock of the [Time](../../../../systems/Time.md) system |

## How it fits

`ModelRenderable` is drawn by `ModelPass` and put in the rays by `RayScene` ([src/renderer](../../renderer/README.md)); WorldView, SphereView, GaitView, VRControl, spawnBox and the players' `PlayerModels` make them. The camera, VR state and render settings the viewer systems use are defined in [src/logic/components](../../logic/components/README.md).
