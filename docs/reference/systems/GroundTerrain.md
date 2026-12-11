---
title: "GroundTerrain"
kind: system
generated: tools/gen_reference.py
class: "GroundTerrainSys"
scope: "World"
---
# GroundTerrain
Makes the marching cubes terrain the world's ground field: a TerrainField over the world's TerrainGenerator (created with `seed` if missing).
| | |
|---|---|
| Kind | system |
| Class | `GroundTerrainSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/ground_field.h:117`](../../../src/logic/agents/ground_field.h#L117), [`src/logic/agents/ground_field.cpp:129`](../../../src/logic/agents/ground_field.cpp#L129), [`src/logic/agents/ground_field.cpp:133`](../../../src/logic/agents/ground_field.cpp#L133), [`src/logic/agents/ground_field.cpp:39`](../../../src/logic/agents/ground_field.cpp#L39) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `seed` | int | 1337 | TerrainGenerator seed when the world has no generator yet (base's terrain is 1337) |

## Functionality

In `preinit`: reuses the world's `std::shared_ptr<TerrainGenerator>` context variable (e.g. made by `WorldTerrain` before it), or emplaces a new `TerrainGenerator(seed)`; then `insert_or_assign`s a `TerrainField(generator, MarchingCubes)` as `std::shared_ptr<GroundField>`.

`TerrainField` (ground_field.cpp:39) samples the generator's density on the cube grid in blocks of 4^3 cubes (5^3 samples, `[x][z][y]`), meshes each block with the same CPU marching cubes as the colliders and the renderer use (so a foot sits on the drawn ground), and caches the blocks (cleared beyond 4096). `density` is trilinear between samples; `below` walks the blocks down from the query and returns the highest triangle under (x, z) within the distance, with its upward normal; `top` looks down from `surfaceHeight + overhang_amplitude + 8`. The cache is `mutable`: queries mesh blocks lazily (not thread safe).

## Lifecycle

### `preinit`

Sets the ground field to the terrain (and maybe the TerrainGenerator).

### `tick`

Empty.

## Expected behaviour

- Heights match the marching cubes surface the colliders and renderer build from the same seed.
- The generator is shared with WorldTerrain when it came first.

## Ordering

Preinit; after `WorldTerrain` in the fixed list when both exist so they share one generator (`humanbot_terrain_world`). Used by: walker_terrain_train, walker_terrain_eval, walker_terrain_view (`humanbot_terrain_world`), walker_demo_terrain, walker_demo_terrain_view, ik_walk_terrain, ik_check_terrain (replacing GroundPlane), animal terrain worlds (`common/animal_terrain_world.json`, `common/animal_demo_terrain_world.json`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **RW** (readwrite) | find, emplace | `std::shared_ptr<TerrainGenerator>`: reused or created |
| [`GroundField`](../components/GroundField.md) | **W** (write) | insert_or_assign | `std::shared_ptr<GroundField>` = TerrainField |

## Side effects

- Lazily meshes and caches terrain blocks on the CPU when the field is queried.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_terrain` | world |
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |

## Tests

- TW.* tests/unit/terrain_walker.cpp
- GAIT.* tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/reports/terrain-walker.md](../../../docs/physical-agents/reports/terrain-walker.md)
- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

