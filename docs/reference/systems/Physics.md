---
title: "Physics"
kind: system
generated: tools/gen_reference.py
class: "PhysicsSys"
scope: "Host"
---
# Physics
Steps the host's Jolt world at a fixed 60 Hz, runs the FixedSteps hooks around each step, and interpolates the Transforms of dynamic bodies between the last two steps.
| | |
|---|---|
| Kind | system |
| Class | `PhysicsSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/physics/physics_sys.h:123`](../../../src/physics/physics_sys.h#L123), [`src/physics/physics_sys.cpp:437`](../../../src/physics/physics_sys.cpp#L437), [`src/physics/physics_sys.cpp:443`](../../../src/physics/physics_sys.cpp#L443), [`src/physics/physics_sys.cpp:76`](../../../src/physics/physics_sys.cpp#L76) |

## Functionality

The frame-rate-independent physics step of the host registry (`dynamical`).

A `FixedStepClock` context variable holds the accumulator: `stepsFor(dt)` = `min((accumulator + min(dt, 0.25)) / (1/60), 4)`. The frame time (capped at 0.25 s) is added to the accumulator and `steps` Jolt steps of 1/60 s are taken. For each step:
1. every created *kinematic* `RigidBody` whose `Transform::scale.x > 0` is moved to its `Transform` with `MoveKinematic` over 1/60 s (VR hands, carried bodies; a zero scale hides and freezes it);
2. the `before` hooks of the `FixedSteps` context variable run, in registration order (player legs, grabbers, holders, riders' seats, body drives: what Unity did in FixedUpdate);
3. `PhysicsWorld::step(1/60)` (one Jolt update, one collision step);
4. `FixedStepClock::sim_time` advances;
5. every `RigidBody` + `PhysicsPose` with a body shifts `position/rotation` into `prev_*` and reads the new pose from Jolt;
6. the `after` hooks of `FixedSteps` run.
Then the accumulator loses `steps / 60`; if more than one step remains (more than 4 steps were due) it is reset to 0 so that a slow machine lets the simulation fall behind instead of spiralling. `PhysicsStats::step_ms` is the wall time of the steps (0 in deterministic runs).

**Every frame**, stepped or not, every `Transform` + `PhysicsPose` is set to the interpolation between the last two poses with `alpha = accumulator / (1/60)` (`mix` for position, `slerp` for rotation). Entities whose interpolated position is below `kill_height` (-1000 m) are destroyed (their body goes with the `RigidBody` on_destroy hook). Finally `PhysicsStats::bodies`, `active_bodies` and `steps_last_frame` are written.

## Lifecycle

### `preinit`

Gets or creates the host `PhysicsWorld`, `FixedStepClock` and `PhysicsStats`.

### `tick`

0 to 4 fixed steps of 1/60 s (kinematic follow, FixedSteps before, Jolt update, poses, FixedSteps after), then interpolated Transforms, removal of fallen entities, stats.

## Expected behaviour

- The simulation advances in multiples of 1/60 s, at most 4 steps a frame; frame times above 0.25 s are clamped.
- Dynamic bodies' Transforms lag the simulation by up to one step and are smooth between steps.
- Kinematic bodies with zero scale are not moved.
- Any entity with a `PhysicsPose` that falls below y = -1000 is destroyed.
- `FixedSteps` hooks run exactly once per Jolt step, `before` then `after`, in registration order.
- With a fixed frame clock (captures, probes) the number of steps per frame is deterministic and timings report 0.

## Ordering

Host pre tick, last of the physics trio `RigidBody` -> `TerrainColliders` -> `Physics` (colliders must be built for the steps it takes; both read the same `FixedStepClock`). Gameplay systems that write kinematic Transforms or register `FixedSteps` come before; `PlayerViewpoint`/`DesktopView` come after (they read the interpolated bodies). Scenes: `base`, `forest`, `forest_herds`, `vegetation_test`, `vr_roller`, `player_fps`, `player_vr`, `player_horse`, `player_deer` (without TerrainColliders).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, destroy_entity | read for kinematic bodies (`position`, `rotation`, `scale.x`); written (interpolated) for entities with a `PhysicsPose`; entities whose interpolated position is below -1000 m are destroyed with every component they hold |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view | `motion`, `body`: which bodies to move kinematically and read back (the body of a fallen entity goes with RigidBodySys's on_destroy hook) |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | view, destroy_entity | previous/current poses shifted and refreshed after each step, read for interpolation |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `step()`, `MoveKinematic`, pose reads, body counts |
| [`FixedStepClock`](../components/FixedStepClock.md) | **RW** (readwrite) | find, emplace | accumulator and `sim_time` |
| [`FixedSteps`](../components/FixedSteps.md) | **R** (read) | find | hooks run around each step (the hooks themselves write components) |
| [`PhysicsStats`](../components/PhysicsStats.md) | **W** (write) | find, emplace | `steps_last_frame`, `step_ms`, `bodies`, `active_bodies` |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`: timings reported as 0 |

## Side effects

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

## Scenes

| Scene | Lane |
|---|---|
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |

## Tests

- PLAYER.* tests/unit/player.cpp
- MOUNT.* tests/unit/mount.cpp
- tests/golden/base_probe.csv
- tests/unit/base_scene.cpp

## See also

- [CLAUDE.md (Physics, Physical players: FixedSteps)](../../../CLAUDE.md (Physics, Physical players: FixedSteps))
- [docs/players.md](../../../docs/players.md)
- [docs/physical-agents/physics.md](../../../docs/physical-agents/physics.md)

