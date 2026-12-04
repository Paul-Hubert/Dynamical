# Forest

`ForestSys` · [`src/logic/vegetation/forest.cpp`](../../../src/logic/vegetation/forest.cpp) · scope Host · renderer no · folder [src/logic/vegetation](../folders/src/logic/vegetation/README.md)

Forests in patches on the gentle parts of the terrain, open grass elsewhere ([docs/forest.md](../../forest.md)). It reads a forest definition (stands and layers of species), makes the [ForestField](../components/ForestField.md) (where the forests are), and puts each loaded chunk's plants on its ground as [Plant](../components/Plant.md) entities, which go away with the chunk. The plants depend only on the world position, never on the order chunks load in.

## Behaviour

**preinit**: creates the `Plant` and `ChunkForest` storages and connects to `on_destroy<ChunkForest>`.

**init**

1. Loads the [VegetationLibrary](../components/VegetationLibrary.md) (`vegetationLibrary()`: `resources/vegetation`, else the source tree's; empty with a warning when there is none).
2. Requires the context's `std::shared_ptr<TerrainGenerator>` ([ChunkGenerator](ChunkGenerator.md)); without it logs an error and the system stays idle.
3. The definition: the `definition` param when it is an inline object, else the file `./resources/<definition>` (default `forest/tautavel.forest.json`). The params `seed`, `patch_size`, `coverage`, `max_slope` override the file's. `ForestDefinition::parse` reads the field parameters, the `stands` (each with `name` and `layers`) and the `everywhere` layers; a layer has `where` (`forest`, `edge`, `open`, `all`), `spacing` (at least 0.25 m), `fill`, `clump`, `max_slope`, `scale`, and `species` (an object of id to weight, or a list). Unknown species are left out with a warning. A malformed file logs an error and leaves the system idle.
4. Makes the `ForestField` and stores it as `std::shared_ptr<ForestField>` (`insert_or_assign`), and sets [VegetationPreload](../components/VegetationPreload.md) to every species of the definition so the vegetation pass loads them before any plant appears. Logs the stands, layers and species.

**The field** (`ForestField`): on a lattice of 8 m nodes anchored to the world, `cover = smoothstep(low, high, patchNoise) x (1 - smoothstep(max_slope - slope_fade, max_slope, landSlope))`. The patch noise is 4 octaves of simplex FBm with one period per `2 x patch_size`; `low` and `high` are its measured quantiles at `1 - coverage ∓ edge / 2`, so `coverage` of the gentle land is under forest. The land slope is taken on the generator's heightfield `slope_reach` metres on each side. The stand is a second noise of period `2 x stand_size`, made uniform in [0, 1] by its measured distribution, then split into as many stands as the definition has.

**tick**

1. Does nothing without a field or layers.
2. Takes chunks with a [ChunkC](../components/ChunkC.md) and a [ChunkVolume](../components/ChunkVolume.md) and no [ChunkForest](../components/ChunkForest.md) or [ChunkDestroying](../components/ChunkDestroying.md): at most 2 a tick, or all of them in fixed-clock runs (`RunArgs::deterministic`), so a frame never depends on timing there.
3. For each chunk: emplaces an empty `ChunkForest`, finds the highest surface of each column of samples, then for every layer gets the candidates of the cells covering the chunk (`forestCandidates`):
   - one candidate per cell of `spacing` metres of the world grid, from a PCG stream seeded by the field seed, the layer index and the cell: position jittered within the cell, a roll, a species pick by weight, yaw, size, stand jitter (every draw is made whether the plant is kept or not);
   - kept when `roll < fill x density(cover)`: `cover²` for `forest`, `4 cover (1 - cover)` for `edge`, `(1 - cover)²` for `open`, 1 for `all`; clumped layers also need value noise of cell size `clump` over 0.4 to 0.7; a stand's layer only where the jittered stand falls in its slice;
   - scale from the layer's range, times `0.75 + 0.25 x cover` for `forest` layers.
4. A candidate is planted only if it lies in the chunk's own cubes (x, z, and the surface height within the chunk's y range: the chunk above or below has the others) and the ground gradient from the heights one sample away is under `tan(layer max_slope)`. The position is on the surface, sunk by `min(0.02 x species height, 0.15) x scale x (1 + 4 x gradient)` so the downhill foot of the trunk is not in the air. A new entity gets a [Transform](../components/Transform.md) (yaw about Y, uniform scale) and a `Plant` (species index), and is listed in the chunk's `ChunkForest`.

**on_destroy of ChunkForest** (signal): destroys every listed plant still valid. The renderer's `Terrain` system destroys the chunk entity, which removes its `ChunkForest`.

**finish**: disconnects the signal. Plants of chunks still loaded stay in the registry.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `definition` | `forest/tautavel.forest.json` | path under `./resources/`, or an inline definition object |
| `seed` | from the file (1) | places the forests and their plants |
| `patch_size` | from the file (320) | metres: size of the forests and of the open land between them |
| `coverage` | from the file (0.5) | part of the gentle land under forest |
| `max_slope` | from the file (24) | degrees of land slope no forest grows on |

The file can also set `edge` (0.1), `slope_fade` (9), `slope_reach` (48), `stand_size` (130).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | read | tick | chunk origin |
| [ChunkVolume](../components/ChunkVolume.md) | read | tick | surface heights and slope |
| [ChunkDestroying](../components/ChunkDestroying.md) | read | tick | excluded |
| [ChunkForest](../components/ChunkForest.md) | create | tick | marks the chunk done, lists its plants |
| [ChunkForest](../components/ChunkForest.md) | observe | signal | destroys the plants with the chunk |
| [Transform](../components/Transform.md) | create | tick | plant pose |
| [Plant](../components/Plant.md) | create, destroy | tick, signal | plant species; destroyed with the chunk |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VegetationLibrary](../components/VegetationLibrary.md) | create, read | init, tick | species ids, heights |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | land slope for the field (required) |
| [ForestField](../components/ForestField.md) | create | init | `std::shared_ptr<ForestField>` for CameraWalk and the herds |
| [VegetationPreload](../components/VegetationPreload.md) | create | init | species the vegetation pass preloads |
| [RunArgs](../components/RunArgs.md) | read | tick | no per-tick budget in fixed-clock runs (optional) |

## Side effects

- Reads the forest definition file in init.
- Creates one entity per plant (`FOREST.3` expects more than 500 over the 16 chunks around the origin with its test definition), destroys them when their chunk goes.
- Log lines: the summary in init; warnings for unknown species; errors for a missing generator or a bad file.

## Order and dependencies

- After [ChunkGenerator](ChunkGenerator.md) (its generator must exist at init). Before `Herds`, which takes the `ForestField` in its init when there is one. `CameraWalk` plans its line on the field and waits until every loaded chunk has its `ChunkForest` before it starts.
- The renderer's `VegetationPass` draws the plants; `TreeShade`, the ray scene and the plant volumes read them.
- Scenes: `forest`, `forest_herds`, `forest_herds_watch`, `forest_torch`, `forest_walk`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Tests

- `FOREST.1` (cover in patches on gentle land), `FOREST.2` (layers follow the cover and stands, independent of who asks), `FOREST.3` (each chunk planted once on its ground, plants destroyed with it, same plants in any order, another seed other forests) in `tests/unit/forest.cpp`.
- Captures `lighting` (scene `forest`) and `lighting_torch`.
