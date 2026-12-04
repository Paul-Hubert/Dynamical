# src/view/systems

The desktop systems every windowed scene shares (input, ImGui, free camera, debug menu) and the three systems of the `base` scene. All are Host systems that need the renderer, registered in [`register_view.cpp`](../../../../../../src/view/register_view.cpp). `common/desktop.json` puts `Input`, `UI`, `PlayerControl` and `DebugMenu` at the head of every desktop scene's pre list.

## Files

| File | What it holds |
|---|---|
| [`input.h`](../../../../../../src/view/systems/input.h), [`input.cpp`](../../../../../../src/view/systems/input.cpp) | [Input](../../../../systems/Input.md): SDL events to the `Input` context variable |
| [`ui.h`](../../../../../../src/view/systems/ui.h), [`ui.cpp`](../../../../../../src/view/systems/ui.cpp) | [UI](../../../../systems/UI.md): ImGui input and `NewFrame` |
| [`system_list.h`](../../../../../../src/view/systems/system_list.h) | `DEFINE_SYSTEM` declarations of the classes below (preinit, init, tick, finish) |
| [`time.cpp`](../../../../../../src/view/systems/time.cpp) | [Time](../../../../systems/Time.md): calendar clock and frame time windows |
| [`player_control.cpp`](../../../../../../src/view/systems/player_control.cpp) | [PlayerControl](../../../../systems/PlayerControl.md): owns and flies the desktop `Camera` |
| [`vr_control.cpp`](../../../../../../src/view/systems/vr_control.cpp) | [VRControl](../../../../systems/VRControl.md): stick locomotion, box hands, thrown boxes; the private [VRHands](../../../../components/VRHands.md) context variable |
| [`debug_menu.cpp`](../../../../../../src/view/systems/debug_menu.cpp) | [DebugMenu](../../../../systems/DebugMenu.md): the "Dynamical" window |
| [`base_scene.cpp`](../../../../../../src/view/systems/base_scene.cpp) | [BoxRing](../../../../systems/BoxRing.md), [ModelLineup](../../../../systems/ModelLineup.md), [BoxThrower](../../../../systems/BoxThrower.md) |

## How it fits

`Input` is the only reader of SDL events; `UI` must come right after it (ImGui frame, clicks over windows removed), then the systems that draw ImGui windows or read the mouse. `PlayerControl` creates the `Camera` the other camera systems of [src/view](../README.md) override; physical players ([src/logic/player](../../logic/player/README.md)) replace both PlayerControl and VRControl with their own systems. Components: [src/view/components](../components/README.md).
