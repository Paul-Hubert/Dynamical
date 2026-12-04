# src/physics

Jolt Physics in the engine: the physics world as a registry context variable, the systems that turn components into bodies and step them (on the host at a fixed 60 Hz with interpolation, in simulation worlds one fixed tick at a time), and the colliders of the marching cubes terrain, built on the CPU only where bodies are.

## Files

| File | Content |
|---|---|
| [`physics_world.h`](../../../../../src/physics/physics_world.h), [`.cpp`](../../../../../src/physics/physics_world.cpp) | `PhysicsWorld` (Jolt system, job system, temp allocator) and `PhysicsConfig`; object layers (`PhysicsLayers`: STATIC, MOVING, AGENT, SENSOR, ANIMAL) and their filters; friction / restitution combine rules; static queries `groundBelow`, `castStatic`, `sphereContact`; `physicsWorld(reg)`; glm / Jolt conversions |
| [`physics_sys.h`](../../../../../src/physics/physics_sys.h), [`.cpp`](../../../../../src/physics/physics_sys.cpp) | the systems below, `PhysicsPose`, `FixedStepClock`, `FixedSteps` (+ `fixedSteps(reg)`), `TerrainNeeds` |
| [`terrain_colliders.h`](../../../../../src/physics/terrain_colliders.h), [`.cpp`](../../../../../src/physics/terrain_colliders.cpp) | `TerrainColliders`: 16³-cube cells meshed on the CPU, built synchronously when required, prefetched on taskflow, evicted after 5 s; `TerrainUsers`; `Bounds` |
| [`height_field.h`](../../../../../src/physics/height_field.h), [`.cpp`](../../../../../src/physics/height_field.cpp) | `drawWaves` and `sampleHeights` for the `HeightField` component, `HeightField::height` |
| [`jolt_runtime.h`](../../../../../src/physics/jolt_runtime.h), [`.cpp`](../../../../../src/physics/jolt_runtime.cpp) | `JoltRuntime`: Jolt's process-wide allocator, trace and assert hooks, factory and type registration; one per main, outliving every world; allocation counter for leak checks |

## Systems

| System | Scope | What it does |
|---|---|---|
| [RigidBody](../../../systems/RigidBody.md) | Both | creates and removes the Jolt bodies of `RigidBody`, `Ground`, `HeightField` |
| [TerrainColliders](../../../systems/TerrainColliders.md) | Host | terrain collider cells around the host's moving bodies, before the step |
| [Physics](../../../systems/Physics.md) | Host | fixed 60 Hz steps, `FixedSteps`, interpolated Transforms, fallen bodies destroyed |
| [PhysicsStep](../../../systems/PhysicsStep.md) | World | one fixed tick of a world, with sub-steps |
| [WorldTerrain](../../../systems/WorldTerrain.md) | World | terrain collider cells of a world, inline |

## Components and context variables defined here

- Components: [PhysicsPose](../../../components/PhysicsPose.md).
- Context: [PhysicsWorld](../../../components/PhysicsWorld.md), [FixedStepClock](../../../components/FixedStepClock.md), [FixedSteps](../../../components/FixedSteps.md), [TerrainNeeds](../../../components/TerrainNeeds.md), [TerrainUsers](../../../components/TerrainUsers.md), [TerrainColliders](../../../components/TerrainColliders.md) (worlds, as `std::shared_ptr`).
- The body components themselves ([RigidBody](../../../components/RigidBody.md), [Ground](../../../components/Ground.md), [HeightField](../../../components/HeightField.md), [PhysicsStats](../../../components/PhysicsStats.md)) live in [src/logic/components](../logic/components/README.md).

## How it fits

- The terrain colliders mesh with the CPU marching cubes of [src/logic/terrain](../logic/terrain/README.md) (`MarchingCubes`, shared vertices) on densities from `TerrainGenerator` or the loaded `ChunkVolume`s that [ChunkGenerator](../../../systems/ChunkGenerator.md) fills.
- Scenes create `PhysicsWorld`s: the host's by the first physics system, a world's from its template's `physics` block (`src/scene/world.cpp`). The world's fixed lane (`SystemSet::fixed_tick`) calls [PhysicsStep](../../../systems/PhysicsStep.md).
- Players (`src/logic/player`) act at the physics rate through `FixedSteps`, ask for ground with `TerrainNeeds`, and find entities from bodies through the Jolt user data (`entity + 1`). Agents (`src/logic/agents`, `src/logic/animals`) build ragdolls on the AGENT and ANIMAL layers and post `TerrainUsers`.

## Design docs

- [docs/physical-agents/physics.md](../../../../physical-agents/physics.md) (layers, worlds, determinism), [docs/physical-agents/simulation.md](../../../../physical-agents/simulation.md) (fixed lane, decision windows), [docs/players.md](../../../../players.md) (`FixedSteps`, `TerrainNeeds`).
