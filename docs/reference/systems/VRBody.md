# VRBody

`VRBodySys` · [`src/logic/player/vr_player.cpp`](../../../src/logic/player/vr_player.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Unity's `VRPlayer`: the body of a VR player is at the head. The body follows the head's motion in the room, the view axis turns the play area around it, the legs hold the head at the height the player holds it, and the view follows the head. While the session is not focused, and for two frames after, poses are held, so a system menu never moves the body.

## Behaviour

**preinit.** Keeps a pointer to the `PhysicsWorld` (emplaced with the default config if missing).

**tick.** For each entity with `VRBody`, `VRTracking`, `PlayerView`, `PlayerLegs` and `Transform`:

1. **Focus (Unity's TrackFocus).** `focused = VRTracking::focused`. When the focus comes back after having been seen once, `refocus_frame` goes to 1, then counts up each frame and returns to 0 after 3. `pose_hold = !focused || refocus_frame is 1 or 2`. `was_focused` and `seen_focus` are kept for the next frame.
2. **Move**, when the head pose is valid:
   - holding: on `refocus_frame == 2` only, the stored head is re-based to the current head position (the body does not jump by what the head did during the menu);
   - first trusted pose (`tracked` false): stores the head, sets `tracked`; it places the play area, not the body;
   - otherwise: `delta = rotation(yaw) x (head - stored head)`, the stored head is updated, and `Transform::position`, the `PhysicsPose` (both `prev_position` and `position`, when present) and the Jolt body's position (`SetPosition`, activates) all move by `delta`.
3. **Turn.** When the input's view axis is not a delta (a stick), `yaw -= view.x x turn_speed x dt`. The play area turns around the head because `PlayerViewpoint` places the rig from the body and the stored head.
4. **Height.** `PlayerLegs::height = max(standing_height + head.y - 1.8, 0.3)`: crouching lowers the body.
5. **View.** `forward = rotation(yaw) x head rotation x (0, 0, -1)` (or `(0, 0, -1)` without a valid head). `PlayerView::yaw = atan2(-forward.x, -forward.z)` when the horizontal part is over 0.01; `pitch = asin(forward.y)`. The legs walk along this yaw.

Without a valid head pose only steps 3 to 5 run (the view uses the play area's yaw).

## Parameters

None. Per player: `VRBody::turn_speed` (pi rad/s), `standing_height` (1.8 m).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [VRBody](../components/VRBody.md) | readwrite | tick | focus bookkeeping, stored head, yaw |
| [VRTracking](../components/VRTracking.md) | read | tick | focus, head pose |
| [PlayerView](../components/PlayerView.md) | write | tick | yaw and pitch from the head |
| [PlayerLegs](../components/PlayerLegs.md) | write | tick | `height` |
| [Transform](../components/Transform.md) | readwrite | tick | moved with the head |
| [PhysicsPose](../components/PhysicsPose.md) | readwrite | tick | moved by the same delta, so interpolation does not pull it back |
| [RigidBody](../components/RigidBody.md) | read | tick | the Jolt body id |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | tick | view axis, through `playerInput()` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | body interface |

## Side effects

- Sets the player's Jolt body position directly (teleport by the head's room motion) and activates it.

## Order and dependencies

- After `VRPlayerInput` (fills `VRTracking` and `VRPlayerInput`).
- Before `PlayerLegs` (reads `height` and the view yaw in its physics step) and `VRHands` (reads `head`, `yaw`, `pose_hold`).
- `PlayerViewpoint`, after `Physics`, places the `VRRig` from `yaw` and `head`.
- Scenes: `player_vr`.

## Tests

`PLAYER.6` in `tests/unit/player.cpp`: the body follows the head in the room, the play area turns around it with the view axis, poses are held without focus and re-based after it.
