# Physics

`PhysicsSys` · [`src/physics/physics_sys.cpp`](../../../src/physics/physics_sys.cpp) · scope Host · renderer no · folder [src/physics](../folders/src/physics/README.md)

The host's Jolt step. It keeps a fixed 60 Hz accumulator, takes the steps due this frame (at most 4), moves kinematic bodies to their [Transform](../components/Transform.md) before each, runs the [FixedSteps](../components/FixedSteps.md) of other systems around each, and then writes every dynamic body's Transform interpolated between the last two steps. Bodies that fall under y = -1000 are destroyed.

## Behaviour

**preinit**: takes the registry's [PhysicsWorld](../components/PhysicsWorld.md) (emplaced with the default config when missing: a thread pool of `hardware_concurrency / 2 - 1` threads, gravity -9.81) and ensures [FixedStepClock](../components/FixedStepClock.md) and [PhysicsStats](../components/PhysicsStats.md) exist.

**tick(dt)**

1. `steps = clock.stepsFor(dt)` = `min(floor((accumulator + min(dt, 0.25)) x 60), 4)`; the accumulator grows by `min(dt, 0.25)`. `PhysicsStats::steps_last_frame = steps`.
2. For each step:
   1. Every created kinematic [RigidBody](../components/RigidBody.md) whose Transform has `scale.x > 0` is moved with `MoveKinematic` to the Transform's position and normalised rotation over 1/60 s (hidden ones, zero scale, stay put).
   2. The `before` callbacks of [FixedSteps](../components/FixedSteps.md), in order, with `h = 1/60` (a player's legs, the drives of its hands).
   3. `PhysicsWorld::step(1/60)`: one Jolt update with one collision step; `sim_time += 1/60`.
   4. For every created body with a [PhysicsPose](../components/PhysicsPose.md): the pose is shifted to `prev_*` and the new one read from Jolt.
   5. The `after` callbacks of `FixedSteps`.
3. `step_ms` is the wall time of the steps (0 in fixed-clock runs). The accumulator loses `steps / 60`; when more than one step is still left over (the frame was too slow), it is reset to 0: the simulation falls behind instead of spiralling.
4. Every frame, even without a step: `alpha = accumulator x 60`, and every entity with a Transform and a PhysicsPose gets `position = mix(prev, current, alpha)` and `rotation = slerp(prev, current, alpha)`. Entities whose interpolated y is under `kill_height` (-1000) are destroyed (which removes their body through [RigidBody](RigidBody.md)'s signal).
5. `PhysicsStats::bodies` and `active_bodies` are updated.

Kinematic bodies are driven from the Transform; dynamic ones drive the Transform. Static bodies are never touched. Kinematic Transforms are read at the start of each step, so a system writing them must run before Physics in the frame (or in a `FixedSteps` step).

## Parameters

None. Constants: `FixedStepClock::fixed_dt` 1/60, `max_steps` 4, frame time cap 0.25 s, `PhysicsSys::kill_height` -1000.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | read | tick | targets of kinematic bodies |
| [Transform](../components/Transform.md) | write | tick | interpolated pose of dynamic bodies |
| [Transform](../components/Transform.md) | destroy | tick | entities fallen under y = -1000 |
| [RigidBody](../components/RigidBody.md) | read | tick | motion, body id |
| [PhysicsPose](../components/PhysicsPose.md) | readwrite | tick | last two simulated poses |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | create, readwrite | preinit, tick | the Jolt system stepped |
| [FixedStepClock](../components/FixedStepClock.md) | create, readwrite | preinit, tick | accumulator, simulation time |
| [PhysicsStats](../components/PhysicsStats.md) | create, write | preinit, tick | counters for the debug menu |
| [FixedSteps](../components/FixedSteps.md) | read | tick | callbacks run around each step (optional) |
| [RunArgs](../components/RunArgs.md) | read | tick | fixed-clock runs report 0 ms (optional) |

## Side effects

- Steps Jolt on its job system (worker threads of the physics world).
- Runs other systems' `FixedSteps` callbacks, which apply forces, drive constraints and may change anything they own.
- Destroys fallen entities.
- Profiler: plots `Physics steps` and `Active bodies`; zones `Physics step`, `Fixed steps before`, `Jolt update`, `Fixed steps after`.

## Order and dependencies

- Last of the host's physics trio: after [RigidBody](RigidBody.md) (bodies exist) and [TerrainColliders](TerrainColliders.md) (cells for the steps it planned with the same `stepsFor(dt)`). Player systems that add `FixedSteps` come before it; `PlayerViewpoint` comes after it to read the interpolated pose.
- Simulation worlds use [PhysicsStep](PhysicsStep.md) instead.
- Scenes: `base`, `forest`, `forest_herds`, `player_deer`, `player_fps`, `player_horse`, `player_vr`, `vegetation_test`, `vr_roller`.

## Tests

- `T2.4 base system list after the PhysicsSys split` (`tests/unit/base_scene.cpp`).
- `PLAYER.*` (`tests/unit/player.cpp`) and `MOUNT.*` (`tests/unit/mount.cpp`) step the host physics with `PhysicsSys`.
- Captures `base_interactive` (thrown box), `player_fps`, `player_horse`, `player_vr`, `player_deer`.
