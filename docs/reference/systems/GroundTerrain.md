# GroundTerrain

| | |
|---|---|
| Class | `dy::GroundTerrainSys` (`src/logic/agents/ground_field.h`, `src/logic/agents/ground_field.cpp`) |
| Registered | `src/logic/agents/ground_field.cpp` — scope World, needs renderer no; made with its params |
| Params | `seed` (int, 1337): the TerrainGenerator's seed when the world has none (base's terrain is 1337) |
| Runs | world fixed lane; only preinit does anything. Before `AgentFactory` (which copies the field) |

## Purpose

Makes the marching cubes terrain the world's ground field, so the walker's heights, spawn points and routes, and the
kinematic walk's feet, are on the same surface the renderer and the colliders mesh.

## Behaviour

preinit: takes the world's `std::shared_ptr<TerrainGenerator>` or emplaces one with `seed`, then
`insert_or_assign<std::shared_ptr<GroundField>>(TerrainField(generator, MarchingCubes))`.

`TerrainField`: density = trilinear interpolation of the generator's samples on the 4 m cube grid; the surface is meshed in
blocks of 4^3 cubes with the same marching cubes code as the colliders, on first use, and cached (cleared beyond 4096
blocks). `below` scans the blocks downward for the highest triangle under the point; `top` starts from the generator's
heightfield height plus the overhang amplitude.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `TerrainGenerator` | context | RW | find, else emplace (`std::shared_ptr<TerrainGenerator>`) |
| `GroundField` | context | W | insert_or_assign |

## Side effects

Later queries sample FastNoise2 and mesh on the calling thread (cache not thread safe; worlds use it from their own lane).

## Interactions

`WorldTerrain` builds the Jolt colliders from the same generator; the colliders and the field give the same surface.

## Tests and scenes

`tests/unit/ik_gait.cpp` (IK.8 the terrain field's surface is the colliders' mesh, GAIT.6, GAIT.14),
`tests/unit/terrain_walker.cpp` (TW.3, TW.5, TW.6, TW.8, TW.10); scenes `ik_walk_terrain`, `walker_terrain_train`,
`walker_demo_terrain`.
