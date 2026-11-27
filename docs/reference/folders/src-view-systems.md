# src/view/systems

The original desktop systems of the viewer (from master's view systems and the `base` scene): window input, the ImGui
frame, the legacy calendar, the free camera, VR locomotion, the debug menu, and the demo content of `base`. Registered
by `registerViewSystems()` (`src/view/register_view.cpp`).

## Files

| File | What it holds |
|---|---|
| `system_list.h` | `DEFINE_SYSTEM` macro (a `System` with `preinit`, `init`, `tick`, `finish`, no params) and the declarations of `TimeSys`, `PlayerControlSys`, `VRControlSys`, `BoxRingSys`, `ModelLineupSys`, `BoxThrowerSys`, `DebugMenuSys` |
| `input.h`, `input.cpp` | `InputSys`: SDL events into the `Input` context variable; the scancode → action map |
| `ui.h`, `ui.cpp` | `UISys`: ImGui IO from `Input`, `ImGui::NewFrame()` |
| `time.cpp` | `TimeSys`: the `Time` calendar, pause and speed panel, frame time window |
| `player_control.cpp` | `PlayerControlSys`: owns and flies the desktop `Camera` |
| `vr_control.cpp` | `VRControlSys` and its file-local `VRHands` context variable: VR stick locomotion, turn, box throws, hand boxes |
| `debug_menu.cpp` | `DebugMenuSys`: the "Dynamical" window over `RenderSettings`, `Settings`, `Sky`, stats |
| `base_scene.cpp` | `BoxRingSys`, `ModelLineupSys`, `BoxThrowerSys`: the boxes and models of the `base` scene |

## Main types and entry points

- `InputSys`, `UISys` and the `DEFINE_SYSTEM` classes above. The usual order at the top of a scene's host `pre` list
  (`resources/scenes/common/desktop.json`): `Input`, `UI`, `PlayerControl`, `DebugMenu`.
- `VRHands` (context variable, anonymous namespace in `vr_control.cpp`).
- They use `spawnBox` from `src/view/spawn.cpp`.

## Systems

[Input](../systems/Input.md), [UI](../systems/UI.md), [Time](../systems/Time.md), [PlayerControl](../systems/PlayerControl.md),
[VRControl](../systems/VRControl.md), [DebugMenu](../systems/DebugMenu.md), [BoxRing](../systems/BoxRing.md),
[ModelLineup](../systems/ModelLineup.md), [BoxThrower](../systems/BoxThrower.md).
