# GroundTerrain

`GroundTerrainSys` · [`src/logic/agents/ground_field.cpp`](../../../src/logic/agents/ground_field.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Makes the marching cubes terrain the world's ground field. The surface is made of the same triangles the renderer and the Jolt terrain colliders mesh from the same density samples, so a foot planted on the field sits on the drawn and simulated ground.

## Behaviour

- **Constructor**: reads `seed` from the system parameters.
- **preinit**: uses the world's `std::shared_ptr<TerrainGenerator>` context variable if there is one (`WorldTerrain` emplaces it when it comes first, so both share it), else emplaces a new `TerrainGenerator(seed)`. Then `insert_or_assign`s a new `TerrainField(generator, MarchingCubes)` as the `std::shared_ptr<GroundField>`, replacing any field there.
- **tick**: nothing.

`TerrainField`:
- The world is cut into blocks of 4³ cubes (`block_cubes`). A block is built on first use: the generator samples (4+1)³ densities, `MarchingCubes::mesh` meshes them at `chunk::cube_size`, and the triangles are stored in world space. The cache holds up to 4096 blocks and is cleared when full. It is `mutable` and not locked: one world, one thread.
- `density(p)`: trilinear interpolation between the grid samples.
- `below(from, distance)`: walks the column of blocks from `from` down to `from − distance`; in each block, every triangle that covers (x, z) seen from above gives a height; the highest one under `from` (and within `distance`) wins, with the triangle's upward normal. The first block with a hit returns.
- `top(x, z)`: looks down from the generator's heightfield height + overhang amplitude + 8 m, over twice that.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `seed` | 1337 | seed of the `TerrainGenerator` it makes when the world has none (base's terrain is 1337) |

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [TerrainGenerator](../components/TerrainGenerator.md) | create, read | preinit | shared if present, else emplaced with `seed` |
| [GroundField](../components/GroundField.md) | create, write | preinit | the world's ground: a new `TerrainField` |

## Side effects

- Lazily samples the terrain generator and meshes blocks on queries (CPU), caching up to 4096 blocks.

## Order and dependencies

After `WorldTerrain` when the world has colliders (so that one generator serves both), before anything that reads the ground field (gait systems, `AgentFactory`, `AnimalFactory`, `GaitRoutes`, `WalkRoutes` spawns).

Scenes: templates `humanbot_terrain_world` (`walker_terrain_train`, `walker_terrain_eval`, `walker_terrain_view`), `animal_terrain_world` (`animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view`), `animal_demo_terrain_world` (`animal_demo_terrain`); and in place of [GroundPlane](GroundPlane.md) in `ik_check_terrain`, `ik_walk_terrain`, `walker_demo_terrain`, `walker_demo_terrain_view` (scene variable `terrain_seed`).

## Tests

`tests/unit/ik_gait.cpp`: IK.8 (the terrain field's surface is the colliders' mesh), GAIT.6, GAIT.7, GAIT.11, GAIT.14 (walks on `ik_check_terrain`). `tests/unit/terrain_walker.cpp`: TW.3 (spawn points on a `TerrainField`, cache bound), TW.5, TW.6, TW.10.
