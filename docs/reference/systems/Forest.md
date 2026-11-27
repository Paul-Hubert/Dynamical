# Forest

| | |
|---|---|
| Class | `dy::ForestSys` (`src/logic/vegetation/forest.h`, `src/logic/vegetation/forest.cpp`) |
| Registered | `src/logic/vegetation/forest.cpp` (`registerForest`) — scope Host, needs renderer no |
| Params | `definition` (string, `"forest/tautavel.forest.json"`: a path under `./resources/`, or an object holding the definition itself); `seed`, `patch_size`, `coverage`, `max_slope`: override the definition's values of the same name (defaults of `ForestParams`: 1, 320 m, 0.5, 24°) |
| Runs | host pre, after `ChunkGenerator` (it needs its `TerrainGenerator` in init and plants the chunks it generated) |

## Purpose

Forests in patches on the gentle land and open grass elsewhere (docs/forest.md). It makes the world's `ForestField`
(where the forests and their stands are) and puts each generated chunk's plants on its ground. Plants depend only on
the field, the layer and the world position, never on the order in which chunks load.

## Behaviour

**preinit**: creates the `Plant` and `ChunkForest` storages and connects `onChunkForestDestroyed` to
`on_destroy<ChunkForest>`.

**init**:

1. `vegetationLibrary(reg)`: the `VegetationLibrary` context variable, loaded from `resources/vegetation` on first use.
2. Without `std::shared_ptr<TerrainGenerator>` in the context: logs `Forest : no terrain generator, the scene needs the
   ChunkGenerator` and stays inactive.
3. The definition: the `definition` object, or the JSON file `./resources/<definition>`; the override keys are copied
   over it; `ForestDefinition::parse` reads the field parameters (`seed`, `patch_size`, `coverage`, `edge`,
   `max_slope`, `slope_fade`, `slope_reach`, `stand_size`), the `stands` (each with `name` and `layers`) and the
   `everywhere` layers. A layer has `where` (forest, edge, open, all), `spacing` (>= 0.25 m), `fill`, `clump`,
   `max_slope`, `scale`, and `species` (an object of weights or an array of ids). Species missing from the library are
   left out with a warning. Any error (file, JSON, value) logs `Forest : ...` and leaves the system inactive.
4. `ForestField(generator, params)`: patch noise (FastNoise2 FBm, 4 octaves) whose quantiles give the cover thresholds
   for `coverage` and `edge`, stand noise ranked to be uniform, both times a fade on the slope of the heightfield. It
   is defined on an 8 m lattice anchored to the world.
5. `insert_or_assign` of `std::shared_ptr<ForestField>` and of `VegetationPreload { every species of the layers }`;
   an info log with the stands, layers, species, patch size and maximum slope.

**tick**:

1. Inactive (no field or no layer): returns.
2. Budget: 2 chunks a frame, unlimited when `RunArgs::deterministic()` (a frame never depends on timing).
3. Chunks with `ChunkC` + `ChunkVolume` and neither `ChunkForest` nor `ChunkDestroying`, up to the budget, are planted
   (`scatter`):
   - `ChunkForest` is emplaced first (empty), so a chunk is planted once even when nothing grows on it; a volume of the
     wrong size stops there.
   - The highest surface of every column of samples is found once (`ChunkHeights`).
   - For each layer: `forestCandidates` over the layer's grid cells covering the chunk. Per cell, a PCG stream seeded
     by the field seed, the layer index and the cell draws position (inside the cell's middle 80 %), keep roll, species
     pick, yaw, size and stand jitter, all drawn whether the plant is kept or not. The density is `fill` times
     `cover²` (forest), `4 cover (1 - cover)` (edge), `(1 - cover)²` (open) or 1 (all), further cut by a value noise of
     `clump` metres; a stand layer keeps only candidates whose jittered stand falls in its index. Forest trees are
     scaled by `0.75 + 0.25 cover`.
   - A candidate is kept when it lies on the chunk's own cubes in x and z, its interpolated surface height is on the
     chunk's own cubes in y (the chunk above or below has the others), the heights one sample away exist, and the
     gradient is under `tan(layer.max_slope)`.
   - A plant entity: `Transform` (on the surface, sunk by `min(0.02 height, 0.15) × scale × (1 + 4 gradient)` so the
     downhill side of the trunk is not in the air; yaw; uniform scale) and `Plant { species }`, recorded in the chunk's
     `ChunkForest`.

**on_destroy<ChunkForest>** (the chunk entity is destroyed by `TerrainSys`): destroys every plant of the list still valid.

**finish**: disconnects the hook (plants of chunks still loaded are left to the registry).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VegetationLibrary` | context | RW | `vegetationLibrary()` (emplace and load on first use), get |
| `TerrainGenerator` | context | R | find |
| `ForestField` | context | W | insert_or_assign `std::shared_ptr<ForestField>` |
| `VegetationPreload` | context | W | insert_or_assign |
| `RunArgs` | context | R | find |
| `ChunkC` | component | R | view, get |
| `ChunkVolume` | component | R | view, get |
| `ChunkDestroying` | tag | R | view exclude |
| `ChunkForest` | component | RW | view exclude, emplace, on_destroy hook (get) |
| `Plant` | component | W | storage, emplace |
| `Transform` | component | W | create_entity, emplace, destroy_entity (hook) |

## Side effects

- Reads the forest definition file and, on first use, the vegetation library index.
- Creates plant entities; destroys them when their chunk goes.
- Logs: info at init, warnings for missing species, errors for a missing generator or a bad definition.

## Interactions

- `VegetationPass` (renderer) draws the `Plant`s and preloads `VegetationPreload`; `TreeShade` splats their crowns.
- `CameraWalk` reads the `ForestField` and waits until no chunk lacks `ChunkForest`; `HerdSys` reads the field.

## Tests and scenes

`FOREST.1`, `FOREST.2`, `FOREST.3` (`tests/unit/forest.cpp`; `FOREST.3` drives `ForestSys` on chunks with a test library
and definition and checks each chunk is planted once and its plants go with it).
