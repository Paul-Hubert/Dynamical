# Hold

`HoldSys` · [`src/logic/player/grab.cpp`](../../../src/logic/player/grab.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

The FPS player's hold (Unity's FPS weapon hold): interact picks up the dynamic body the player looks at, which then follows a point in front of the eyes through a `BodyDrive` anchored on the player; it lags, collides and weighs on the player. Interact again drops it, primary throws it, the control axis (wheel, d-pad) brings it nearer or further.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`, adds its step to `FixedSteps::before`.

**tick (decisions, once a frame).** For each entity with `Holder` and `PlayerView`:

1. Reads interact and primary through `playerInput()`; a press is a change from `was_interact` / `was_primary`, which are then updated.
2. Forgets `held` when that entity is gone or lacks `RigidBody`, `BodyDrive` or `Held`.
3. `distance = clamp(distance + control axis x wheel_step, min_distance, max_distance)`.
4. Interact pressed: drop if holding, else pick. Otherwise primary pressed while holding: throw with velocity `view forward x throw_speed + player body velocity`.

**Pick.** Needs the player's body and `PlayerLegs::group`. Casts a ray of `reach` from the eyes (body position) along the view, ignoring the player's own bodies and sensors. The hit must be an entity with a dynamic body and none of `Ungrabbable`, `Held`, `Grabbed`, `BodyDrive`. It gets a `BodyDrive` (anchor = player, position = its centre of mass - eyes, its current rotation, `max_force` and `max_torque` of the `Holder`) and a `Held` (by = player); `held_rotation` = its rotation in the view's frame; its collision group becomes `held_body` of the player (it does not collide with the body). The drive's position is in the anchor's frame; the player body has `lock_rotation` and stays at identity, so it is in world axes.

**Drop.** Removes `BodyDrive` and `Held` (the motor goes with the component), clears its collision group, and on a throw sets its linear velocity.

**fixed step.** For each holding player: forgets an invalid held entity; drops it (no throw) when the drive exists and its `error` is longer than `break_distance` (stuck behind something); otherwise sets the drive's target to `view forward x distance` and `view rotation x held_rotation`. Unlike the hands it gets no share of the legs' forces: what is held must weigh on the drive.

**finish.** Removes its step. Held bodies keep their `BodyDrive` and `Held`.

## Parameters

None. Per player, on `Holder`: `reach` 3 m, `distance` 1.2 m (0.6 to 2.5), `wheel_step` 0.15 m, `max_force` 1500 N, `max_torque` 300 N m, `throw_speed` 8 m/s, `break_distance` 1.5 m.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Holder](../components/Holder.md) | readwrite | tick, fixed | settings and state |
| [PlayerView](../components/PlayerView.md) | read | tick, fixed | ray, target |
| [RigidBody](../components/RigidBody.md) | read | tick, fixed | body ids |
| [BodyDrive](../components/BodyDrive.md) | create, readwrite, remove | tick, fixed | on the held body |
| [Held](../components/Held.md) | create, remove | tick, fixed | marks the held body |
| [Ungrabbable](../components/Ungrabbable.md), [Grabbed](../components/Grabbed.md) | read | tick | not picked |
| [PlayerLegs](../components/PlayerLegs.md) | read | tick | the player's group |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | tick | interact, primary, control axis |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies, ray cast |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | its step |
| [PlayerCollision](../components/PlayerCollision.md) | read | tick | filter, groups |

## Side effects

- One ray cast per pick.
- Sets and clears the held body's collision group; sets its velocity on a throw.

## Order and dependencies

- Tick after the input systems and `LookTurn`. Fixed step before `BodyDrives`, which builds and drives the constraint.
- Needs `PlayerLegs` on the player (its group).
- Scenes: `player_fps`, `player_horse`, `player_deer`.

## Tests

`PLAYER.8` (picks up the box looked at, it follows the view, is thrown), `PLAYER.9` (too heavy stays on the ground) in `tests/unit/player.cpp`. Capture `tests/capture/player_fps.capture.json`.
