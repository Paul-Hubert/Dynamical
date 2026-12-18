---
title: "PlayerLegs"
kind: system
generated: tools/gen_reference.py
class: "PlayerLegsSys"
scope: "Host"
---
# PlayerLegs

Unity's GenericPlayer legs: at the physics rate, stands the body over the ground with a capped upward force, walks it along the view's yaw and jumps, all as forces on its dynamic body; asks for terrain colliders under the legs.

| | |
|---|---|
| Kind | system |
| Class | `PlayerLegsSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:88`](../../../src/logic/player/player_systems.h#L88), [`src/logic/player/player_body.cpp:184`](../../../src/logic/player/player_body.cpp#L184), [`src/logic/player/player_body.cpp:189`](../../../src/logic/player/player_body.cpp#L189), [`src/logic/player/player_body.cpp:199`](../../../src/logic/player/player_body.cpp#L199), [`src/logic/player/player_body.cpp:286`](../../../src/logic/player/player_body.cpp#L286) |

## Functionality

**Frame tick** (src/logic/player/player_body.cpp:189). The capsule only covers the upper body, so the ground under the legs may have no terrain colliders yet. For every `PlayerLegs` + `Transform`, a box from 1.5 m around the eyes down to `height + reach + 1.5` m below them is pushed onto the `TerrainNeeds` context variable (emplaced if missing), which `TerrainColliders` meshes before the step.

**Physics step** (registered in `FixedSteps::before` in preinit, src/logic/player/player_body.cpp:199), for every `PlayerLegs` + `PlayerView` + `RigidBody`:

1. Reads the movement axis, jump and run buttons from `playerInput()`. Releasing jump clears `jump_locked`.
2. Skips entities whose body is not created. The first time, gives the player a new collision group (`PlayerCollision::next_group++`) and puts its body in sub group `body` (`setPlayerGroup`).
3. Resets `applied_force`, `standing`, `walking`, `ground`, `ground_velocity`. With `limp` (a rider on an animal) nothing else happens; otherwise the body is activated and the leg height is at least 0.3 m.
4. **Stand**: a ray from the eyes down `height + reach`, ignoring sensors and every body of the same player group. On a hit: `standing`, `ground_distance`, `ground` (the entity, via `bodyEntity`), and for non-static bodies the point velocity as `ground_velocity`. Force = `stand_force x (stand_speed x 2 x min(0.5, height - distance) + ground_velocity.y - velocity.y)`, capped at `leg_force`, applied (x mass / 10) only if positive: it never pulls down. The body settles where this equals its weight (about 9.8 cm low).
5. **Walk**: the axis is turned by the view's yaw into a horizontal direction (length <= 1); the speed error against the velocity relative to the ground (not braking speed along the other way) times `walk_force`, the speed being `sprint_speed` with run else `walk_speed`; multiplied by `air_walk` when not standing; horizontal only, x mass / 10. `walking` = axis non-zero and standing.
6. **Jump**: standing, jump held and not `jump_locked`: `min(jump_force x (jump_speed + ground_velocity.y - velocity.y), leg_force)` x mass / 10 upward.

All forces are summed into `applied_force`, which `VRHands` passes on to the hands.

## Lifecycle

### `preinit`

Caches PhysicsWorld; adds its step to FixedSteps::before.

### `tick`

Pushes the ground boxes under each player into TerrainNeeds.

### `finish`

Removes its step from FixedSteps.

## Expected behaviour

- A standing player's eyes settle slightly under PlayerLegs::height above the ground (PLAYER.1).
- Walk speeds converge to walk_speed (2 m/s) or sprint_speed (4 m/s) along the view's yaw (PLAYER.2).
- The stand force never pushes down and never exceeds leg_force x mass / 10.
- No jump while jump_locked; it is cleared only once the jump button is released.
- A limp player gets no leg forces and applied_force is zero.
- Each player gets a unique non-zero PlayerLegs::group on its first step with a created body.

## Ordering

After the input systems, `LookTurn`/`VRBody` and `Mounting` (limp, jump_locked), before `VRHands` (reads applied_force in the same physics step, after this step in FixedSteps order), `RigidBody`, `TerrainColliders` (consumes TerrainNeeds) and `Physics` (runs the step). Used by `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PlayerLegs`](../components/PlayerLegs.md) | **RW** (readwrite) | view | parameters read; standing, walking, ground_distance, ground, ground_velocity, applied_force, group, jump_locked written |
| [`Transform`](../components/Transform.md) | **R** (read) | view | eyes position for the TerrainNeeds box |
| [`PlayerView`](../components/PlayerView.md) | **R** (read) | view | yaw: direction of the walk |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, try_get | view filter; body id via playerBodyId; `bodyEntity` reads the ground entity's RigidBody to validate it |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | movement axis, jump, run; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | movement axis, jump, run (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | movement axis, jump, run (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | movement axis, jump, run (via `playerInput`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions, velocities and mass, forces, the narrow phase ray cast |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [`PlayerCollision`](../components/PlayerCollision.md) | **RW** (readwrite) | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; `next_group` taken for a new player, the filter goes into the body's CollisionGroup and the ray's body filter |
| [`TerrainNeeds`](../components/TerrainNeeds.md) | **RW** (readwrite) | find, emplace | boxes under each player's legs pushed every frame |

## Side effects

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |

## Tests

- PLAYER.1, PLAYER.2, PLAYER.3 tests/unit/player.cpp
- MOUNT.* tests/unit/mount.cpp

## See also

- [docs/players.md](../../players.md)

