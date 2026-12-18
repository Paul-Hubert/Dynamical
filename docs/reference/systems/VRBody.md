---
title: "VRBody"
kind: system
generated: tools/gen_reference.py
class: "VRBodySys"
scope: "Host"
---
# VRBody

Unity's VRPlayer: moves the player's body with the head's motion in the room, turns the play area with the view axis, sets the legs' height from the head and the view from the head's gaze, and holds poses while the session is not focused.

| | |
|---|---|
| Kind | system |
| Class | `VRBodySys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:76`](../../../src/logic/player/player_systems.h#L76), [`src/logic/player/vr_player.cpp:53`](../../../src/logic/player/vr_player.cpp#L53), [`src/logic/player/vr_player.cpp:57`](../../../src/logic/player/vr_player.cpp#L57) |

## Functionality

For every entity with `VRBody`, `VRTracking`, `PlayerView`, `PlayerLegs` and `Transform` (src/logic/player/vr_player.cpp:57):

**Pose hold** (Unity's TrackFocus). `refocus_frame` starts at 1 on the frame the focus comes back (after it had been seen once), then counts up and is reset after 3. `pose_hold` is true while not focused and on refocus frames 1 and 2. `seen_focus`, `was_focused` are bookkeeping.

**Move**. When the head pose is valid: on hold, frame 2 re-bases `VRBody::head` to the tracked head (so the body does not jump by what the head did during a menu); the first trusted pose only sets `head` (it places the play area, not the body) and sets `tracked`; afterwards the delta of the head in stage space, turned by the play-area yaw, is added to the `Transform`, to the `PhysicsPose` (both `prev_position` and `position`, so interpolation does not smear it) and to the Jolt body (`SetPosition`, activating it).

**Turn**. If the view axis is not a delta (a stick), `VRBody::yaw -= axis.x x turn_speed x dt` (pi rad/s).

**Legs**. `PlayerLegs::height = max(standing_height + head.y - 1.8, 0.3)`: crouching crouches.

**View**. The head's forward (-Z of its rotation, or -Z when not valid) turned by the play area gives `PlayerView::yaw` (only when it has a horizontal component over 0.01) and `pitch` (asin of its y), so the walk follows the head.

## Lifecycle

### `preinit`

Caches the PhysicsWorld.

### `tick`

Focus bookkeeping, body follows the head, play-area turn, legs height, view from the head.

## Expected behaviour

- While VRTracking.focused is false, and for two frames after it returns, the body is not moved by the head.
- The first valid head pose never moves the body.
- PlayerLegs.height is never under 0.3 m.
- The body, its PhysicsPose and its Transform move by the same delta, so there is no interpolation streak.

## Ordering

After `VRPlayerInput` (fresh VRTracking), before `PlayerLegs` (height), `VRHands` (pose_hold, yaw, head) and `PlayerViewpoint` (VRRig). Used by `player_vr`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRBody`](../components/VRBody.md) | **RW** (readwrite) | view | yaw, turn_speed, standing_height, head, tracked, pose_hold, was_focused, seen_focus, refocus_frame |
| [`VRTracking`](../components/VRTracking.md) | **R** (read) | view | focused, head pose |
| [`PlayerView`](../components/PlayerView.md) | **W** (write) | view | yaw and pitch from the head's gaze |
| [`PlayerLegs`](../components/PlayerLegs.md) | **W** (write) | view | height |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view | position += head delta |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | try_get | prev_position and position += head delta |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | view axis (turn); through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | view axis (turn) (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | view axis (turn) (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | view axis (turn) (via `playerInput`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; the player's body is moved through its body interface |

## Side effects

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

## Scenes

| Scene | Lane |
|---|---|
| `player_vr` | host.pre |

## Tests

- PLAYER.6 tests/unit/player.cpp

## See also

- [docs/players.md](../../players.md)

