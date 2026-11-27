# PlayerLegs

| | |
|---|---|
| Class | `dy::PlayerLegsSys` (`src/logic/player/player_systems.h`, `src/logic/player/player_body.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `LookTurn` / `VRBody` / `Mounting` (view, height, `limp`), before `RigidBody`, `TerrainColliders`, `Physics`. Its force step is a `FixedSteps::before` step, run by `Physics` before each 60 Hz Jolt step, in registration order with the other player steps |

## Purpose

Unity's GenericPlayer legs: there are no leg bodies. A force holds the capsule's eyes at `height` over what is under it,
another walks it toward a speed along the view's heading, a third jumps.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; pushes `step(h)` into `FixedSteps::before`.
- **tick**: finds or emplaces the `TerrainNeeds` context variable and pushes, for each `PlayerLegs` + `Transform`, the box
  from `eyes - (1.5, height + reach + 1.5, 1.5)` to `eyes + (1.5, 0, 1.5)`, so the terrain colliders under the feet exist
  before the step even though the capsule does not reach the ground.
- **step(h)**, for each `PlayerLegs` + `PlayerView` + `RigidBody`:
  1. Input from `playerInput`; a released jump button clears `jump_locked`.
  2. Skips bodies not created yet. On the first step gives the body a new player collision group
     (`PlayerCollision::next_group++`, sub group `body`).
  3. Resets `applied_force`, `standing`, `walking`, `ground`, `ground_velocity`; a `limp` body (riding) stops here.
  4. Stand: ray cast down `height + reach` from the eyes, ignoring sensors and the player's own group (`NotOfPlayer`). On a
     hit: `standing`, `ground_distance`, `ground = bodyEntity(hit)`, the point velocity of a non-static ground. Force
     `stand_force * (stand_speed * 2 * min(0.5, height - distance) + ground_vy - vy)`, capped at `leg_force`, applied upward
     as `force * mass / 10` when finite and positive.
  5. Walk: axis `move.x * right + move.y * forward` of the view yaw, normalised if longer than 1. The relative velocity to
     the ground loses its component against the axis (no braking from moving faster the other way). Force `walk_force *
     (axis * (run ? sprint_speed : walk_speed) - relative)`, times `air_walk` off the ground, horizontal, `* mass / 10`.
     `walking` = axis non-zero and standing.
  6. Jump: standing, button held and not locked: `min(jump_force * (jump_speed + ground_vy - vy), leg_force) * mass / 10` up.
     The button is a state: held, it pushes every step while standing.
  7. Every force is summed into `applied_force` (VRHands passes the hands their share).
- **finish**: removes its fixed step.

Expected: PLAYER.1 stands a little under `height` (where the stand force meets the weight), walk holds `walk_speed`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx (ray casts, forces) |
| `FixedSteps` | context | RW | ctx (step registered / removed) |
| `TerrainNeeds` | context | RW | ctx find / emplace, push |
| `PlayerLegs` | component | RW | view |
| `Transform` | component | R | view (tick) |
| `PlayerView` | component | R | view |
| `RigidBody` | component | R | view, try_get |
| `PlayerCollision` | context | RW | ctx (group allocation, filter) |
| input components | component | R | try_get (`playerInput`) |

## Side effects

Jolt forces and body activation at the physics rate; a ray cast per player per step; the player body's collision group.

## Interactions

`Mounting` sets `limp` / `jump_locked`; `VRBody` sets `height`; `TerrainColliders` consumes `TerrainNeeds`; `VRHands`,
`Grab`, `Hold`, `Mounting` read `group`.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.1, PLAYER.2, PLAYER.3; `tests/unit/mount.cpp` MOUNT.2, MOUNT.4, MOUNT.5. Scenes `player_*`.
