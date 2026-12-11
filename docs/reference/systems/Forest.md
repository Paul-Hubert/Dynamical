---
title: "Forest"
kind: system
generated: tools/gen_reference.py
class: "ForestSys"
scope: "Host"
---
# Forest
Plants forests in patches on the gentle land of each generated chunk (Plant entities of the vegetation library), and publishes the ForestField and the species to preload.
| | |
|---|---|
| Kind | system |
| Class | `ForestSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/vegetation/forest.h:114`](../../../src/logic/vegetation/forest.h#L114), [`src/logic/vegetation/forest.cpp:339`](../../../src/logic/vegetation/forest.cpp#L339), [`src/logic/vegetation/forest.cpp:343`](../../../src/logic/vegetation/forest.cpp#L343), [`src/logic/vegetation/forest.cpp:349`](../../../src/logic/vegetation/forest.cpp#L349), [`src/logic/vegetation/forest.cpp:388`](../../../src/logic/vegetation/forest.cpp#L388), [`src/logic/vegetation/forest.cpp:438`](../../../src/logic/vegetation/forest.cpp#L438), [`src/logic/vegetation/forest.cpp:457`](../../../src/logic/vegetation/forest.cpp#L457), [`src/logic/vegetation/forest.cpp:159`](../../../src/logic/vegetation/forest.cpp#L159), [`src/logic/vegetation/forest.cpp:191`](../../../src/logic/vegetation/forest.cpp#L191), [`src/logic/vegetation/forest.cpp:283`](../../../src/logic/vegetation/forest.cpp#L283) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `definition` | string \| object | "forest/tautavel.forest.json" | path under `./resources/` of the forest definition (stands, layers, species), or the definition itself as an inline object |
| `seed` | int | definition's (1) | overrides the definition's `seed`: places the forests and their plants |
| `patch_size` | float | definition's (320) | metres: size of the forests and of the open land between them |
| `coverage` | float | definition's (0.5) | part of the gentle land under forest |
| `max_slope` | float | definition's (24) | degrees: slope of the land no forest grows on |

## Functionality

**preinit** creates the `Plant` and `ChunkForest` storages and connects `on_destroy<ChunkForest>` so that destroying a chunk destroys its plants.

**init** (`src/logic/vegetation/forest.cpp:349`): loads the `VegetationLibrary` (`vegetationLibrary(reg)`: emplaced and read from `resources/vegetation/library.json` on first use), needs the `std::shared_ptr<TerrainGenerator>` (logs an error and stays inert without `ChunkGenerator`), reads the definition (file or inline object), lets the params override `seed`, `patch_size`, `coverage`, `max_slope`, and parses it (`ForestDefinition::parse`: params, `stands[]` each with `layers[]`, and `everywhere` layers; species the library lacks are dropped with a warning; a malformed file logs an error and leaves the system inert). It then builds the `ForestField` and stores it as `std::shared_ptr<ForestField>`, stores `VegetationPreload{all species of the layers}` so that `VegetationPass` loads them before any plant is seen, and logs a summary.

**The field** (`ForestField`, `src/logic/vegetation/forest.cpp:159`): on a lattice of 8 m nodes anchored to the world, `cover` = smoothstep of a 4-octave simplex FBm (period `2 * patch_size`) between two quantiles measured at construction so that `coverage` of the land is forest with an `edge` band, times a fade from `max_slope - slope_fade` to `max_slope` of the heightfield's slope measured over `slope_reach` m on each side; `stand` = a 2-octave noise (period `2 * stand_size`) made uniform in [0, 1] by its measured distribution, which picks the kind of forest. Values are bilinear between nodes, so chunks and point queries agree.

**tick**: when the field exists and there are layers, it takes chunks with `ChunkC` + `ChunkVolume` but no `ChunkForest` and not `ChunkDestroying` — at most 2 per frame, or all of them in deterministic runs — and `scatter`s each (`src/logic/vegetation/forest.cpp:388`): emplaces `ChunkForest` (even when it ends up empty), finds the highest surface of every sample column of the chunk's densities, and for each layer asks `forestCandidates` for the cells of a world-anchored grid of `spacing` covering the chunk. A candidate (`src/logic/vegetation/forest.cpp:283`) draws, with a PCG hashed from the seed, the layer index and the cell, its jittered position, keep roll, species pick (by cumulative weight), yaw, size and stand jitter (all drawn whether kept or not); it is kept when the roll is under `fill` times a function of the cover (`forest`: cover², `edge`: 4c(1-c), `open`: (1-c)², `all`: 1), under the clump value noise when `clump > 0`, and when its stand (with jitter, so stands mix where they meet) is the layer's. Forest-layer plants are scaled by `0.75 + 0.25 * cover`. The chunk keeps a candidate only when it stands on cubes the chunk owns (x/z inside the chunk, surface height inside its own 64 cubes, so a plant belongs to exactly one chunk), the surface exists at the four neighbouring columns, and the ground gradient is under `tan(layer.max_slope)`. The plant entity gets a `Transform` (sunk by `min(0.02 * species height, 0.15) * scale * (1 + 4 * gradient)`, yaw about Y, uniform scale) and a `Plant{species}`, and is listed in the chunk's `ChunkForest`.

Plants do not depend on the order chunks load in. When `Terrain` destroys a chunk, the `ChunkForest` on_destroy hook destroys its plants. **finish** disconnects the hook.

## Lifecycle

### `preinit`

Creates `Plant` and `ChunkForest` storages, connects `on_destroy<ChunkForest>`.

### `init`

Loads the vegetation library and the forest definition, builds the `ForestField`, sets `std::shared_ptr<ForestField>` and `VegetationPreload`.

### `tick`

Plants up to 2 unplanted chunks with volumes per frame (all in deterministic runs).

### `finish`

Disconnects the `ChunkForest` destroy hook.

## Expected behaviour

- Each chunk with a `ChunkVolume` is planted exactly once (gets `ChunkForest`), and its plants are destroyed with it (FOREST.3).
- The plants of a layer depend only on the field, the layer and the cell, not on which chunk asks or in which order (FOREST.2).
- Forests cover about `coverage` of the gentle land, in patches, none on land steeper than `max_slope` (FOREST.1).
- Every plant stands on the terrain surface of its own chunk, on ground no steeper than its layer's `max_slope`.
- Without `ChunkGenerator` or with a broken definition the system logs an error and plants nothing.
- `ChunkEmpty` chunks are never planted (no `ChunkVolume`).

## Ordering

Host pre tick after `ChunkManager` and `ChunkGenerator` (it consumes `ChunkVolume`); its init needs the generator emplaced by `ChunkGenerator`'s preinit. `HerdSys`, `CameraWalk` read the `ForestField` it publishes; `CameraWalk` waits until every chunk is planted. Scenes: `forest`, `forest_walk`, `forest_torch`, `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view, get | chunk origin |
| [`ChunkVolume`](../components/ChunkVolume.md) | **R** (read) | view, get | densities: surface heights and slopes |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **R** (read) | view | excluded |
| [`ChunkForest`](../components/ChunkForest.md) | **RW** (readwrite) | view, emplace, get, on_destroy | marks a planted chunk and lists its plants; on_destroy destroys them |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace, destroy_entity | plant position, yaw and scale; plants of a destroyed chunk are destroyed |
| [`Plant`](../components/Plant.md) | **W** (write) | emplace, destroy_entity | species index in the library |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **RW** (readwrite) | find, emplace, get | loaded on first use; species ids, heights |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: heightfield for the slopes of the field |
| [`ForestField`](../components/ForestField.md) | **W** (write) | insert_or_assign | `std::shared_ptr<ForestField>` |
| [`VegetationPreload`](../components/VegetationPreload.md) | **W** (write) | insert_or_assign | every species of the layers, sorted |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`: plant every chunk the frame it is generated |

## Side effects

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

## Scenes

| Scene | Lane |
|---|---|
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `player_horse` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- FOREST.1-FOREST.3, FOREST.map tests/unit/forest.cpp

## See also

- [docs/forest.md](../../../docs/forest.md)
- [docs/vegetation.md](../../../docs/vegetation.md)
- [docs/tautavel-walk.md](../../../docs/tautavel-walk.md)

