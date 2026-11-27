# VRBody

| | |
|---|---|
| Class | `dy::VRBodySys` (`src/logic/player/player_systems.h`, `src/logic/player/vr_player.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `VRPlayerInput` (tracking), before `PlayerLegs` (height) and `VRHands` (`pose_hold`, `head`) |

## Purpose

Unity's VRPlayer: the player's body is under the head. It follows the head's motion in the play area, the right stick turns
the play area, the legs hold the head's height, and poses are held while the session has no focus (a system menu never moves
the body).

## Behaviour

- **preinit**: `world = physicsWorld(reg)` (find or emplace `PhysicsWorld`).
- **tick(dt)**, for every entity with `VRBody`, `VRTracking`, `PlayerView`, `PlayerLegs`, `Transform`:
  1. Focus state (Unity's TrackFocus): when focus returns after having been seen, `refocus_frame = 1`, then it counts up each
     frame and resets after 3. `pose_hold = !focused || refocus_frame in {1, 2}`. Frame 1 is skipped, frame 2 only re-bases
     the head, frame 3 moves by what the head did since frame 2.
  2. With a valid head pose: while holding, only `refocus_frame == 2` copies the head position. The first trusted pose only
     places the play area (`head = pose`, `tracked = true`). Afterwards `delta = rotation(yaw) * (pose - head)`; `head = pose`;
     `Transform::position += delta`; the `PhysicsPose` (if any) is shifted by delta (no interpolation jump); the Jolt body is
     moved with `SetPosition(... + delta, Activate)`.
  3. Turn: if the input's view axis is not a delta, `yaw -= view.x * turn_speed * dt`.
  4. `legs.height = max(standing_height + head.y - 1.8, 0.3)`.
  5. `PlayerView` from the head's forward turned by the play area: yaw = atan2(-x, -z) when the horizontal part is over 0.01,
     pitch = asin(y).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx (body SetPosition) |
| `VRBody` | component | RW | view |
| `VRTracking` | component | R | view |
| `PlayerView` | component | W | view |
| `PlayerLegs` | component | W | view (`height`) |
| `Transform` | component | RW | view |
| `PhysicsPose` | component | RW | try_get |
| `RigidBody` | component | R | try_get (`playerBodyId`) |
| input components | component | R | try_get (`playerInput`) |

## Side effects

Teleports the player's Jolt body by the head's motion each frame (not a force: the room-scale move is exact).

## Interactions

`VRPlayerInput` before; `PlayerLegs`, `VRHands` after; `PlayerViewpoint` puts the `VRRig` from `yaw` and `head`.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.6 (body follows the head, play area turns, poses held without focus), PLAYER.4, PLAYER.5,
PLAYER.7. Scene `player_vr`.
