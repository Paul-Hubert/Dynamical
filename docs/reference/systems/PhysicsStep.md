# PhysicsStep

| | |
|---|---|
| Class | `dy::PhysicsStepSys` (`src/physics/physics_sys.h`, `src/physics/physics_sys.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope World, needs renderer no |
| Params | none (sub-stepping comes from the template's `physics.substeps`) |
| Runs | world fixed lane, Every phase: after `RigidBody`, `WorldTerrain` and the systems that set forces, kinematic targets and drives (`TrainerActions@act`, controls); before the task and `@observe` systems that read the new poses |

## Purpose

Advances a world's Jolt simulation by one fixed tick and writes the result back to the components, without any
interpolation: a world's `Transform` is always its last simulated pose.

## Behaviour

**preinit**: keeps the world's `PhysicsWorld` (`physicsWorld()`; the `World` constructor emplaced it from the
template).

**tick(h)** (h = `WorldClock::dt`):

1. Every created kinematic `RigidBody` is moved with `MoveKinematic` to its `Transform` (normalised rotation) over h.
   Unlike `Physics`, a zero scale does not hold the body.
2. `substeps = max(1, PhysicsConfig::substeps)`; `PhysicsWorld::step(h / substeps)` that many times (each with one Jolt
   collision step).
3. Every `Transform` + `RigidBody` + `PhysicsPose` with a created body: the previous pose takes the current one, the
   current one is read from Jolt, and the `Transform` is set to it.

Invariants: deterministic for a seed when the world's physics uses one thread (`threads: 1`, the training worlds) —
`S2.2` checks 1 and 8 threads give the same hashes.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | find, step, MoveKinematic, poses |
| `Transform` | component | RW | view |
| `RigidBody` | component | R | view |
| `PhysicsPose` | component | RW | view |

## Side effects

- `PhysicsSystem::Update` on the world's job system (`JobSystemSingleThreaded` with `threads: 1`). Fallen bodies are
  not removed (the agents' tasks end their episodes).

## Interactions

- Runs on the world's thread in `Worlds::step` (one taskflow task per world in parallel when an executor is given).
- Ragdoll segments that are not `RigidBody` components are stepped too, but their poses are synced by their own
  systems (`AnimalSync`, ...).

## Tests and scenes

`S2.1`, `S2.2`, `S2.3` (`tests/unit/test_boxes.cpp`), `S2.4` (`tests/unit/friction_combine.cpp`), the world tests of
`tests/unit/world.cpp`, and every world scene test (`SR.*`, `PURSUIT.*`, `TW.*`, `AA.*`, `SANDBOX.*`).
