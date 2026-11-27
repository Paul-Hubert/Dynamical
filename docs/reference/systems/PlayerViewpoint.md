# PlayerViewpoint

| | |
|---|---|
| Class | `dy::PlayerViewpointSys` (`src/logic/player/player_systems.h`, `src/logic/player/player_body.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `Physics` (the interpolated `Transform` of this frame) |

## Purpose

Puts the desktop `Camera` at the eyes of the player with `DesktopView`, and the play area (`VRRig`) where it puts the head on
the VR player's body.

## Behaviour

- **preinit**: emplaces a `Camera` context variable when there is none.
- **tick**:
  1. For each `DesktopView` + `Transform` + `PlayerView`: camera position = eyes, plus `(0, height, 0) - forward` times
     `distance` with a `ThirdPerson`; camera yaw and pitch = the view's.
  2. When a `VRRig` context variable exists, for each `Transform` + `VRBody` + `VRTracking`: `rig.yaw = vr.yaw`, `rig.position
     = eyes - rotation(yaw) * head`, `stick_locomotion = false` (the player moves itself, not the rig).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Camera` | context | W | ctx find / emplace |
| `DesktopView` | tag | R | view |
| `Transform` | component | R | view |
| `PlayerView` | component | R | view |
| `ThirdPerson` | component | R | try_get |
| `VRRig` | context | W | ctx find |
| `VRBody` | component | R | view |
| `VRTracking` | component | R | view (filter) |

## Side effects

None beyond the camera and rig.

## Interactions

After `Physics`; the renderer reads `Camera` and `VRRig`.

## Tests and scenes

`tests/unit/player.cpp`, `tests/unit/mount.cpp` (run in the fixture's system list). Scenes `player_*`; captures
`tests/capture/player_*.capture.json`.
