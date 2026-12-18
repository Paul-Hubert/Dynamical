---
title: "WorldTerrain"
kind: system
generated: tools/gen_reference.py
class: "WorldTerrainSys"
scope: "World"
---
# WorldTerrain

Marching cubes ground of a world: TerrainColliders on the world's PhysicsWorld, built synchronously each tick around every dynamic body and ragdoll.

| | |
|---|---|
| Kind | system |
| Class | `WorldTerrainSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/physics/physics_sys.h:106`](../../../src/physics/physics_sys.h#L106), [`src/physics/physics_sys.cpp:377`](../../../src/physics/physics_sys.cpp#L377), [`src/physics/physics_sys.cpp:383`](../../../src/physics/physics_sys.cpp#L383), [`src/physics/physics_sys.cpp:389`](../../../src/physics/physics_sys.cpp#L389), [`src/physics/physics_sys.cpp:429`](../../../src/physics/physics_sys.cpp#L429) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `seed` | int | 1337 | seed of the world's `TerrainGenerator` (1337 is the seed of base's streamed terrain, so a world and the desktop see the same ground) |
| `margin` | float | 2.0 | metres added on every side of each body's bounds swept over the tick |
| `below` | float | 6.0 | metres added under the bounds, so the ground under a falling body is there |

## Functionality

The world-registry counterpart of `TerrainColliders`. In preinit it emplaces a `std::shared_ptr<TerrainGenerator>` with its `seed` (EnTT keeps an existing one) and a `std::shared_ptr<TerrainColliders>` built on the world's `PhysicsWorld`; agents check that variable to know the world has a terrain (`build.cast` in humanbot / animal agents, `SphereRoller` spawning with `TerrainColliders::require` / `surfaceHeight`).

Each tick (`h` = the world's fixed dt) it lists the required boxes:
- every created dynamic `RigidBody`: its Jolt world bounds swept by `velocity * h`, grown by `margin` on all sides and by `below` downward;
- the bodies listed in the `TerrainUsers` context variable (the segments of a ragdoll, which are not `RigidBody` components): one box around all of them, swept and grown the same way.
and calls `TerrainColliders::update(required, {}, tick * dt)` (time from `WorldClock`). Worlds have no `tf::Executor` context variable and no `ChunkMap`, so cells are generated from the generator and meshed inline in sorted order, nothing is prefetched, and cells idle for 5 s of world time are evicted. See the `TerrainColliders` system for the cell mechanics.

In finish all collider bodies are removed.

## Lifecycle

### `preinit`

Emplaces `std::shared_ptr<TerrainGenerator>` (seed) and `std::shared_ptr<TerrainColliders>` on the world's `PhysicsWorld`.

### `tick`

Builds the collider cells overlapping every dynamic body and the `TerrainUsers` ragdoll, swept over the tick, grown by margin/below; evicts idle cells.

### `finish`

Removes every collider body.

## Expected behaviour

- Before `PhysicsStep`, the terrain under and around every dynamic body and ragdoll is a static mesh collider in the world's Jolt system.
- The ground is identical to the desktop's streamed terrain for the same seed (1337 by default).
- Deterministic: cells are built inline in sorted order, no background work.

## Ordering

World fixed lane, after `RigidBody` (bodies created) and the systems that publish `TerrainUsers` (humanbot / animal factories), before `PhysicsStep`. Templates: `common/sphere_world.json`, `common/humanbot_terrain_world.json`, `common/animal_terrain_world.json` (used by `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, walker and animal terrain scenes).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view | created dynamic bodies whose bounds and velocity are read from Jolt |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **W** (write) | emplace, find | `std::shared_ptr<TerrainGenerator>(seed)` (an existing one is kept by EnTT); found again by the `TerrainColliders` constructor |
| [`TerrainColliders`](../components/TerrainColliders.md) | **W** (write) | emplace | `std::shared_ptr<TerrainColliders>` shared with the world's agents |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | body bounds read; static collider bodies added/removed |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `tick * dt`: the time used for eviction |
| [`TerrainUsers`](../components/TerrainUsers.md) | **R** (read) | find | ragdoll body ids that need the ground |
| [`ChunkMap`](../components/ChunkMap.md) | **R** (read) | find | looked up by `TerrainColliders::makeJob`; worlds have none, so cells are generated |
| [`Executor`](../components/Executor.md) | **R** (read) | find | `tf::Executor` looked up by `TerrainColliders::update`; worlds have none, so cells are meshed inline and nothing is prefetched |

## Side effects

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `sphere_roll` | world |
| `sphere_view` | world |
| `sphere_view_heuristic` | world |
| `vr_roller` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `wheel_roll` | world |
| `wheel_view` | world |

## Tests

- SR.11 tests/unit/sphere_roller.cpp
- TW.* tests/unit/terrain_walker.cpp
- tests/onnx/vr_roller.cpp

## See also

- [docs/physical-agents/sphere-roller.md](../../physical-agents/sphere-roller.md)
- [docs/physical-agents/reports/terrain-walker.md](../../physical-agents/reports/terrain-walker.md)

