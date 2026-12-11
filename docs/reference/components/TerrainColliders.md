---
title: "TerrainColliders"
kind: context
generated: tools/gen_reference.py
header: "src/physics/terrain_colliders.h:42"
registered_as: ""
---
# TerrainColliders

Static Jolt mesh colliders of the marching cubes terrain, built on the CPU in 64 m cells where bodies are or are heading.

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/terrain_colliders.h:42`](../../../src/physics/terrain_colliders.h#L42) |

## Description

Held as `std::shared_ptr<TerrainColliders>` in a world's context (WorldTerrain); the host's instance is private to `TerrainCollidersSys`. Cells of 16^3 cubes; densities from loaded chunks (`ChunkMap` / `ChunkVolume`) or `TerrainGenerator::sample`; required cells built in sorted order (taskflow or inline), prefetched cells in the background when a `tf::Executor` exists; idle cells evicted after 5 s. API: `update(required, prefetch, time)`, `require(bounds, time)`, `surfaceHeight(x, z)`, `overhangAmplitude()`, `clear()`, `activeCells()`, `triangles()`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `cell_cubes` | `static constexpr int` | 16 | marching cubes per cell side |
| `cell_size` | `static constexpr float` | 64 | metres per cell side |
| `eviction_delay` | `static constexpr double` | 5.0 | seconds of simulation without a body nearby |

## Lifecycle

Created by `WorldTerrain` preinit (world context) or `TerrainColliders` system (host, private); cleared at their finish.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [Sandbox](../systems/Sandbox.md) |
| **W** write | [WorldTerrain](../systems/WorldTerrain.md) |
| **RW** readwrite | [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | contains | `std::shared_ptr<TerrainColliders>`: switches the ragdoll to LinearCast and enables TerrainUsers |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **R** | find | `contains<std::shared_ptr<TerrainColliders>>`: LinearCast bodies and TerrainUsers |
| [Sandbox](../systems/Sandbox.md) | system | World | **R** | contains | through `buildAnimalRagdoll` (linear cast motion when present) |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | find | `std::shared_ptr<TerrainColliders>`: surface height, `require` of the spawn column |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | find | through `resetSphereEpisode` |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **W** | emplace | `std::shared_ptr<TerrainColliders>` shared with the world's agents |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/agents/sphere_roller.cpp:129`](../../../src/logic/agents/sphere_roller.cpp#L129) | **R** | spawns on the terrain (`require`, `surfaceHeight`) |
| [`src/logic/agents/humanbot.cpp:53`](../../../src/logic/agents/humanbot.cpp#L53) | **R** | presence: build casts against the terrain |
| [`src/logic/animals/animal_agent.cpp:333`](../../../src/logic/animals/animal_agent.cpp#L333) | **R** | presence |

