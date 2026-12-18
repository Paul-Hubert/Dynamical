---
title: "PlayerViewpoint"
kind: system
generated: tools/gen_reference.py
class: "PlayerViewpointSys"
scope: "Host"
---
# PlayerViewpoint

After Physics, puts the desktop `Camera` at the eyes of the `DesktopView` player (or behind it with `ThirdPerson`) and the `VRRig` so that the tracked head sits on the `VRBody`.

| | |
|---|---|
| Kind | system |
| Class | `PlayerViewpointSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:193`](../../../src/logic/player/player_systems.h#L193), [`src/logic/player/player_body.cpp:294`](../../../src/logic/player/player_body.cpp#L294), [`src/logic/player/player_body.cpp:298`](../../../src/logic/player/player_body.cpp#L298) |

## Functionality

`preinit` emplaces the `Camera` context variable when missing (src/logic/player/player_body.cpp:294).

Each frame (src/logic/player/player_body.cpp:298), for every entity with `DesktopView`, `Transform` and `PlayerView`: `Camera::position` = the interpolated `Transform` position (the eyes), moved by `(0, height, 0) - forward` x `distance` when it has a `ThirdPerson`; `Camera::yaw`/`pitch` = the view's. (With several, the last one wins.)

If the `VRRig` context variable exists, for every entity with `Transform`, `VRBody` and `VRTracking`: `VRRig::yaw` = `VRBody::yaw`, `VRRig::position` = body position - rotation x `VRBody::head` (the stage origin that puts the tracked head at the body), and `stick_locomotion` = false so `VRControl` does not move it too.

## Lifecycle

### `preinit`

Emplaces Camera if missing.

### `tick`

Camera from the DesktopView player; VRRig from the VRBody player.

## Expected behaviour

- With a DesktopView player the camera position equals its Transform position (first person).
- VRRig.stick_locomotion is false whenever a VR player exists.

## Ordering

Last of `pre`, after `Physics` (which interpolates the Transforms), before rendering. Its presence also makes `PlayerControl` idle (it does nothing while a `DesktopView` exists). Used by `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`DesktopView`](../components/DesktopView.md) | **R** (read) | view | filter |
| [`Transform`](../components/Transform.md) | **R** (read) | view | eyes |
| [`PlayerView`](../components/PlayerView.md) | **R** (read) | view | yaw, pitch, forward() |
| [`ThirdPerson`](../components/ThirdPerson.md) | **R** (read) | try_get | distance, height |
| [`VRBody`](../components/VRBody.md) | **R** (read) | view | yaw, head |
| [`VRTracking`](../components/VRTracking.md) | **R** (read) | view | filter |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Camera`](../components/Camera.md) | **W** (write) | find, emplace, get | position, yaw, pitch |
| [`VRRig`](../components/VRRig.md) | **W** (write) | find | yaw, position, stick_locomotion = false |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |

## Tests

- PLAYER.* tests/unit/player.cpp

## See also

- [docs/players.md](../../players.md)

