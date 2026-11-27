# Physics

| | |
|---|---|
| Class | `dy::PhysicsSys` (`src/physics/physics_sys.h`, `src/physics/physics_sys.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope Host, needs renderer no |
| Params | none (`kill_height` = -1000, `FixedStepClock::fixed_dt` = 1/60 s, `max_steps` = 4: constants) |
| Runs | host pre, last of the physics systems: after the gameplay systems that write kinematic `Transform`s or forces, after `RigidBody` and `TerrainColliders` |

## Purpose

The host world's Jolt step: a fixed 60 Hz accumulator over the variable frame time, kinematic bodies following their
`Transform`, the host systems' physics-rate hooks (`FixedSteps`) around every step, and the `Transform` of every
dynamic body interpolated between the last two steps for drawing.

## Behaviour

**preinit**: gets the `PhysicsWorld` (`physicsWorld()`: emplaced with the default `PhysicsConfig` when the host has
none, whose job system is a thread pool of `cores / 2 - 1` threads), and ensures `FixedStepClock` and `PhysicsStats`
exist.

**tick(dt)**:

1. `steps = clock.stepsFor(dt)` = `min((accumulator + min(dt, 0.25)) / (1/60), 4)`; then the accumulator grows by
   `min(dt, 0.25)`. `PhysicsStats::steps_last_frame` = steps (Tracy plot `Physics steps`).
2. For each step:
   - every created kinematic `RigidBody` whose `Transform::scale.x > 0` is moved with `MoveKinematic` to its
     `Transform` over 1/60 s (zero scale hides a body and keeps it in place);
   - every `FixedSteps::before` hook runs with h = 1/60 (when the context has `FixedSteps`);
   - `PhysicsWorld::step(1/60)` (one Jolt collision step); `sim_time += 1/60`;
   - every `RigidBody` + `PhysicsPose`: the previous pose takes the current one, the current one is read from Jolt;
   - every `FixedSteps::after` hook runs.
3. After the steps: `step_ms` (0 in fixed-clock runs), accumulator -= steps / 60; if more than one step is still owed
   the accumulator is reset to 0 (the simulation falls behind instead of spiralling).
4. Interpolation: `alpha = accumulator × 60`; every `Transform` + `PhysicsPose` gets `mix(prev, current, alpha)` for its
   position and `slerp` for its rotation. Entities whose interpolated y is under -1000 are destroyed (their RigidBody
   hook removes the Jolt body, other hooks run as well).
5. `PhysicsStats::bodies` and `active_bodies` (plot `Active bodies`).

Invariants: the simulation advances in exact multiples of 1/60 s; the drawn pose of a dynamic body lags its simulated
pose by less than a step. Gameplay must not write the `Transform` of a dynamic body (it is overwritten); kinematic
bodies are the reverse.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | `physicsWorld()`, step, MoveKinematic, poses, counts |
| `FixedStepClock` | context | RW | find or emplace, accumulator and sim_time |
| `PhysicsStats` | context | RW | steps, timings, body counts |
| `FixedSteps` | context | R | find, hooks called |
| `RunArgs` | context | R | find, `deterministic()` |
| `Transform` | component | RW | view: read for kinematic bodies, written for dynamic ones |
| `RigidBody` | component | R | view |
| `PhysicsPose` | component | RW | view |

## Side effects

- Jolt updates on the `PhysicsWorld`'s thread pool.
- Runs the host systems' `FixedSteps` hooks (player legs, body drives, rider seat), which apply forces and motor
  targets.
- Destroys entities that fell under y = -1000.

## Interactions

- `TerrainColliders` must run just before it: it predicts the same number of steps from the same accumulator.
- `RigidBody` must have created the bodies this frame for them to be stepped.
- Systems after it in the frame (`DesktopView`, ...) see the interpolated `Transform`s.

## Tests and scenes

`T2.4` (`tests/unit/base_scene.cpp`) for its place in the base list; `PLAYER.*` (`tests/unit/player.cpp`) and
`MOUNT.*` (`tests/unit/mount.cpp`) step a host registry through `RigidBodySys` and `PhysicsSys`.
