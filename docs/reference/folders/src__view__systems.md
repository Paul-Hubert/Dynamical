---
title: "src/view/systems"
kind: folder
generated: tools/gen_reference.py
---
# `src/view/systems/`

The original desktop systems of `dynamical`: input and ImGui, the in-game clock, the free-fly camera, VR locomotion, the debug menu and the base demo scene's systems.

## How it fits together

`system_list.h` declares the simple systems with the `DEFINE_SYSTEM` macro (constructor taking the registry, the four stages, `name()`): `TimeSys`, `PlayerControlSys`, `VRControlSys`, `BoxRingSys`, `ModelLineupSys`, `BoxThrowerSys`, `DebugMenuSys`. `InputSys` and `UISys` have their own headers.

Every desktop scene starts its `host.pre` with `Input`, `UI`, `PlayerControl`, `DebugMenu` (`resources/scenes/common/desktop.json`): Input fills the `Input` context variable from SDL, UI starts the ImGui frame and filters mouse state, PlayerControl creates and flies the `Camera`, DebugMenu shows and edits the settings. `base` adds `Time`, `VRControl`, `BoxRing`, `ModelLineup`, `BoxThrower` around the terrain and physics systems (test `T2.4`, `tests/unit/base_scene.cpp`).

## Files

| File | Role |
|---|---|
| [`base_scene.cpp`](../../../src/view/systems/base_scene.cpp) | `BoxRingSys`, `ModelLineupSys`, `BoxThrowerSys` of the base scene. |
| [`debug_menu.cpp`](../../../src/view/systems/debug_menu.cpp) | `DebugMenuSys`: the `Dynamical` ImGui window. |
| [`input.cpp`](../../../src/view/systems/input.cpp) | SDL event pump into `Input`; scancode to action table. |
| [`input.h`](../../../src/view/systems/input.h) | `InputSys` declaration. |
| [`player_control.cpp`](../../../src/view/systems/player_control.cpp) | `PlayerControlSys`: spawn and free-fly desktop camera, VR rig placement. |
| [`system_list.h`](../../../src/view/systems/system_list.h) | `DEFINE_SYSTEM` declarations of Time, PlayerControl, VRControl, BoxRing, ModelLineup, BoxThrower, DebugMenu. |
| [`time.cpp`](../../../src/view/systems/time.cpp) | `TimeSys`: in-game clock, pause, speed and frame time windows. |
| [`ui.cpp`](../../../src/view/systems/ui.cpp) | ImGui platform backend: input forwarding, NewFrame, click filtering. |
| [`ui.h`](../../../src/view/systems/ui.h) | `UISys` declaration (SDL cursors, timer). |
| [`vr_control.cpp`](../../../src/view/systems/vr_control.cpp) | `VRControlSys` and its file-local `VRHands`: stick locomotion, turning, box throwing, hand boxes. |

## Systems implemented here

- [BoxRing](../systems/BoxRing.md): At init, drops a ring of 12 coloured dynamic boxes on the terrain around the spawn.
- [BoxThrower](../systems/BoxThrower.md): Left click (not over ImGui) throws a 1 m box from the desktop camera at 25 m/s.
- [DebugMenu](../systems/DebugMenu.md): The `Dynamical` ImGui window: frame time, camera, graphics level, terrain/soil/sky/lighting/physics/grass/vegetation/animal statistics and live settings, VR state.
- [Input](../systems/Input.md): Pumps the SDL event queue once a frame into the `Input` context variable (keys as action bits, mouse buttons, motion, wheel, text, window state).
- [ModelLineup](../systems/ModelLineup.md): At init, lines up every glTF file of `resources/models/` (except `box.gltf`) behind the spawn, scaled to 4 m tall, each with a box collider.
- [PlayerControl](../systems/PlayerControl.md): Owns the desktop `Camera` context variable: places it at the spawn and flies it with WASD/Space/Ctrl and right-mouse look; R moves the VR play area under it.
- [Time](../systems/Time.md): Keeps an in-game calendar clock (`Time` context variable) advanced by a speed factor, with a pause key and a speed panel, and shows the frame time window.
- [UI](../systems/UI.md): Starts the ImGui frame from `Input` (mouse, text, Backspace/Tab, display size, delta time) and hides clicks that ImGui wants from the game.
- [VRControl](../systems/VRControl.md): VR locomotion of the play area (left stick move, right stick turn), right-trigger box throwing, and kinematic box hands that follow the controllers.

## Components and context types defined here

- [`VRHands`](../components/VRHands.md) (context): File-local (anonymous namespace) context variable of VRControl: the two hand entities that follow the controllers.

