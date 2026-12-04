# PhysicsStep

`PhysicsStepSys` · [`src/physics/physics_sys.cpp`](../../../src/physics/physics_sys.cpp) · scope World · renderer no · folder [src/physics](../folders/src/physics/README.md)

One fixed tick of a simulation world's physics: kinematic bodies are moved to their [Transform](../components/Transform.md), Jolt is updated `PhysicsConfig::substeps` times by `h / substeps`, and every dynamic body's [PhysicsPose](../components/PhysicsPose.md) and Transform are set to the new pose. There is no accumulator and no interpolation: the world's clock decides when a tick happens.

## Behaviour

**preinit**: takes the world's [PhysicsWorld](../components/PhysicsWorld.md) (made by the world from its template's `physics` block: threads, limits, `substeps`, `allow_sleeping`, friction and restitution combine, solver overrides; `physicsWorld()` emplaces a default one if the template gave none).

**tick(h)** (`h` = 1 / `physics_hz` of the template's `clock`)

1. Every created kinematic [RigidBody](../components/RigidBody.md) is moved with `MoveKinematic` to its Transform over `h` (no hidden-scale test, unlike [Physics](Physics.md)).
2. `max(1, substeps)` Jolt updates of `h / substeps`, each with one collision step.
3. For every created body with a Transform and a PhysicsPose: `prev_*` takes the old pose, the new pose is read from Jolt, and the Transform is set to it.

Nothing here destroys fallen bodies; the agents' termination systems handle falls.

## Parameters

None (substeps come from the template's physics config).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | read | fixed | targets of kinematic bodies |
| [Transform](../components/Transform.md) | write | fixed | new pose of dynamic bodies |
| [RigidBody](../components/RigidBody.md) | read | fixed | motion, body id |
| [PhysicsPose](../components/PhysicsPose.md) | readwrite | fixed | last two poses |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | create, readwrite | preinit, fixed | the world's Jolt system |

## Side effects

- Steps the world's Jolt system (single threaded with `threads: 1`, the usual training setting).
- Profiler zone `Jolt update` per substep.
- Does not run [FixedSteps](../components/FixedSteps.md); systems of a world act in the fixed lane itself.

## Order and dependencies

- In a world's `fixed` lane after [RigidBody](RigidBody.md), [WorldTerrain](WorldTerrain.md) and the systems that set forces, drives and kinematic targets (`TrainerActions@act`, `SphereControl`, `AnimalDrive@act`, ...), before the systems that read the result (`SphereTask`, `AnimalSync`, observations).
- Templates: `animal_demo_terrain_world`, `animal_demo_world`, `animal_orders_world`, `animal_terrain_world`, `animal_world`, `box_world`, `humanbot_terrain_world`, `humanbot_world`, `ik_demo_world`, `ik_world`, `rig_world`, `sandbox_world`, `sphere_world`, `sphere_world_hills` (and the test scenes `worlds`, `incline`, `world_vars` under `tests/data/scene`).

## Tests

- `Worlds: clock and phases and physics and seeds from the template` (`tests/unit/world.cpp`).
- `S2.1` to `S2.3` (`tests/unit/test_boxes.cpp`), `S2.4` (`tests/unit/friction_combine.cpp`).
- Every world-based test: `SR.*`, `IK.*`, `GAIT.*`, `TW.*`, `AA.*`, `SANDBOX.*`, `MA.*`.
