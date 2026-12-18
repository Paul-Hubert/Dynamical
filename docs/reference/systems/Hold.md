---
title: "Hold"
kind: system
generated: tools/gen_reference.py
class: "HoldSys"
scope: "Host"
---
# Hold

The FPS hold: interact picks up the dynamic body looked at (a BodyDrive anchored on the player brings it in front of the eyes), interact again drops it, primary throws it, the control axis changes the distance.

| | |
|---|---|
| Kind | system |
| Class | `HoldSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:151`](../../../src/logic/player/player_systems.h#L151), [`src/logic/player/grab.cpp:245`](../../../src/logic/player/grab.cpp#L245), [`src/logic/player/grab.cpp:250`](../../../src/logic/player/grab.cpp#L250), [`src/logic/player/grab.cpp:278`](../../../src/logic/player/grab.cpp#L278), [`src/logic/player/grab.cpp:310`](../../../src/logic/player/grab.cpp#L310), [`src/logic/player/grab.cpp:325`](../../../src/logic/player/grab.cpp#L325), [`src/logic/player/grab.cpp:353`](../../../src/logic/player/grab.cpp#L353) |

## Functionality

**Frame tick** (src/logic/player/grab.cpp:250), for every `Holder` + `PlayerView`: reads interact, primary and the control axis from `playerInput()`; a press is the button down while the stored `was_interact` / `was_primary` was up. A `held` entity that lost its `RigidBody`, `BodyDrive` or `Held` is forgotten. `distance += control axis x wheel_step`, clamped to [`min_distance`, `max_distance`].

- Interact pressed: drop what is held, or `pick()`.
- Primary pressed with something held: drop it with velocity = view forward x `throw_speed` (8 m/s) + the player body's velocity.

**pick** (src/logic/player/grab.cpp:278): a ray from the eyes along the view, `reach` (3 m) long, ignoring the player's own group. A dynamic body that is an entity, without `Ungrabbable`, `Held`, `Grabbed` or an existing `BodyDrive`, gets a `BodyDrive` (anchor = the player, target = where it is now relative to the eyes, `max_force`/`max_torque` = the holder's 1500 N / 300 N m) and `Held{by = player}`; `held_rotation` stores its rotation in the view's frame; its body joins the player's group as `held_body` (no collision with the player's body).

**drop** (src/logic/player/grab.cpp:310): removes `BodyDrive` and `Held`, clears the body's group, optionally sets its velocity.

**Physics step** (src/logic/player/grab.cpp:325): for each holder with something held, if the drive exists and its error exceeds `break_distance` (1.5 m: stuck behind something) it is dropped; otherwise the drive target is `view.forward() x distance` and `view.rotation() x held_rotation`. The held body deliberately does not receive the legs' forces, so it weighs on the drive.

## Lifecycle

### `preinit`

Caches PhysicsWorld; adds its step to FixedSteps::before.

### `tick`

Button presses: pick, drop, throw; wheel distance.

### `finish`

Removes its step from FixedSteps.

## Expected behaviour

- At most one held body per Holder; the held body carries BodyDrive and Held{by} exactly while held.
- A body more than break_distance from its target is dropped.
- A body too heavy for max_force stays on the ground (PLAYER.9).
- Bodies already driven, grabbed, held or Ungrabbable are never picked.

## Ordering

After `LookTurn` (view) and the input systems; its step comes before `BodyDrives` so the target is used in the same step. Used by `player_fps`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Holder`](../components/Holder.md) | **RW** (readwrite) | view | parameters read; held, held_rotation, distance, was_interact, was_primary written |
| [`PlayerView`](../components/PlayerView.md) | **R** (read) | view, get | forward() and rotation() |
| [`BodyDrive`](../components/BodyDrive.md) | **RW** (readwrite) | emplace, get, remove, all_of | made on pick; driven/error read; position/rotation written every step |
| [`Held`](../components/Held.md) | **RW** (readwrite) | emplace, remove, all_of | on the held body |
| [`Grabbed`](../components/Grabbed.md) | **R** (read) | all_of | any_of filter in pick |
| [`Ungrabbable`](../components/Ungrabbable.md) | **R** (read) | all_of | any_of filter in pick |
| [`PlayerLegs`](../components/PlayerLegs.md) | **R** (read) | try_get | the player's collision group (groupOf) |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get, all_of | body ids, bodyEntity of the ray hit |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | interact, primary, control axis; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | interact, primary, control axis (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | interact, primary, control axis (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | interact, primary, control axis (via `playerInput`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions and velocities, the narrow phase ray cast |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [`PlayerCollision`](../components/PlayerCollision.md) | **RW** (readwrite) | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |

## Side effects

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |

## Tests

- PLAYER.8, PLAYER.9 tests/unit/player.cpp

## See also

- [docs/players.md](../../players.md)

