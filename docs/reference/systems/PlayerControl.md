# PlayerControl

`PlayerControlSys` · [`src/view/systems/player_control.cpp`](../../../src/view/systems/player_control.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Owns the desktop [Camera](../components/Camera.md) and flies it freely: WASD, Space and Ctrl up and down, right mouse button to look, wheel for speed, Shift to sprint. R puts the VR play area under the camera. It steps aside when a physical player has a `DesktopView` (docs/players.md); other camera systems (CameraWalk, SandboxWatch, GaitView...) run after it and override what it wrote.

## Behaviour

**preinit**: emplaces `Camera` (the other camera systems `get` it, so `PlayerControl` is in every desktop scene through `common/desktop.json`).

**init**: camera at (0, 0, 60), pitch -0.3 (yaw unchanged, 0 by default: looking toward -z, at the origin). With a `TerrainGenerator` its height is the surface height at (0, 60) + 20 m.

**tick**:
1. If any entity has a `DesktopView`, returns at once (the physical player's `PlayerViewpoint` writes the camera; `MouseKeyboardInput` owns the mouse).
2. Relative mouse mode is on exactly while `Input::rightDown` (right button, not over ImGui). While it is on, `yaw -= mouseDelta.x * 0.0025`, `pitch -= mouseDelta.y * 0.0025` clamped to ±1.55 rad.
3. Returns if ImGui wants the keyboard.
4. Wheel (not over ImGui) multiplies a function-static base speed by 1.25 or 0.8, kept within 1 to 2000 m/s (30 to start).
5. Moves along `forward()`, `right()` and world up from the held keys, normalised, at base speed x8 with Shift, times dt. `camera.sprinting` = Shift.
6. `Input::VR_RIG` (R, or DebugMenu's button): cleared; `VRRig::position` = camera position with y on the terrain surface (when there is a generator), `VRRig::yaw` = camera yaw.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [DesktopView](../components/DesktopView.md) | read | tick | any: do nothing |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Camera](../components/Camera.md) | create | preinit | the desktop camera |
| [Camera](../components/Camera.md) | write | init | spawn camera |
| [Camera](../components/Camera.md) | readwrite | tick | look and fly |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init, tick | optional, `std::shared_ptr`: surface height |
| [Input](../components/Input.md) | readwrite | tick | keys, mouse; consumes `VR_RIG` |
| [VRRig](../components/VRRig.md) | write | tick | play area under the camera on R |

## Side effects

`SDL_SetRelativeMouseMode` every tick (hides and captures the cursor while looking). The fly speed is a function-static shared by every instance.

## Order and dependencies

After `Input` and `UI`. The camera systems that follow it in a scene override the camera: FixedCamera (init), CameraWalk, SandboxWatch, SphereView, WalkerView, GaitView, AnimalAgentView, DesktopRoller (which uses the yaw this system turned). Physical players' `PlayerViewpoint` replaces it. Scenes: every scene that includes `common/desktop.json`.

## Tests

`tests/unit/base_scene.cpp` (T2.4: place in the base list), `tests/onnx/vr_roller.cpp` (SR.18: PlayerControl before DesktopRoller). Capture `tests/capture/base_interactive.capture.json` flies the camera with W.
