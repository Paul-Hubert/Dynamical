# PlayerViewpoint

`PlayerViewpointSys` · [`src/logic/player/player_body.cpp`](../../../src/logic/player/player_body.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Puts the viewpoints where the players are, after the physics has moved them: the desktop `Camera` at the eyes of the `DesktopView` player (or behind it with `ThirdPerson`), and the play area (`VRRig`) under the head of the `VRBody` player.

## Behaviour

**preinit.** Emplaces a `Camera` context variable when there is none.

**tick.**
1. For each entity with `DesktopView`, `Transform` and `PlayerView`: `Camera::position` = the Transform's position (the interpolated eyes); with a `ThirdPerson`, plus `((0, height, 0) - view forward) x distance`; `Camera::yaw` and `pitch` = the view's. With several `DesktopView` players the last one wins.
2. When a `VRRig` context variable exists, for each entity with `Transform`, `VRBody` and `VRTracking`: `VRRig::yaw = VRBody::yaw`, `VRRig::position = body position - rotation(yaw) x VRBody::head` (the play area is placed so the tracked head lands on the body), `stick_locomotion = false` (`VRControl` stops moving the rig).

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [DesktopView](../components/DesktopView.md) | read | tick | the desktop player |
| [Transform](../components/Transform.md) | read | tick | eyes / body position |
| [PlayerView](../components/PlayerView.md) | read | tick | yaw, pitch, forward |
| [ThirdPerson](../components/ThirdPerson.md) | read | tick | camera behind |
| [VRBody](../components/VRBody.md) | read | tick | yaw, head |
| [VRTracking](../components/VRTracking.md) | read | tick | view filter only |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Camera](../components/Camera.md) | create, write | preinit, tick | desktop camera |
| [VRRig](../components/VRRig.md) | write | tick | play area, when present |

## Side effects

None.

## Order and dependencies

- After `Physics` (reads the interpolated `Transform`), last of the player systems.
- `PlayerControl` stays in rendered scenes but does nothing while an entity has a `DesktopView`.
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Tests

Runs in the fixtures of `tests/unit/player.cpp` and `tests/unit/mount.cpp`.
