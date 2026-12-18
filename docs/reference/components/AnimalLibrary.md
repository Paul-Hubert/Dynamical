---
title: "AnimalLibrary"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/animal.h:119"
registered_as: ""
---
# AnimalLibrary

Context variable: the index of the generated animal library (`resources/animals/library.json`) and a cache of the species loaded from it.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/animal.h:119`](../../../src/logic/animals/animal.h#L119) |

## Description

Obtained through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154), which emplaces it and loads `animalsDirectory()` (`./resources/animals` when it has a `library.json`, else the source tree's `resources/animals`) on first use, logging the count or a warning. `species(index)` loads `species/<id>.json`, the skeleton from `<id>.bin` and the clips `<id>.anim` on the calling (main) thread on first use and caches the `AnimalSpecies`; a failure is logged once and returns null thereafter. `loadSpecies` and `loadGeometry` are static and thread-safe (no shared state): the renderer loads vertices on worker threads. Model space: metres, Y up, the animal looks down -Z with its feet around y = 0.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `directory` | `std::filesystem::path` |  | the library folder |
| `entries` | `std::vector<AnimalLibrary::Entry>` | empty | per species: `id`, `name`, `height`, `length`, `width` (m, standing), `joints`, `triangles` (most detailed lod), `lods`, `clips`, `walk` (name of the walk clip), `walk_speed` (m/s) |
| `loaded` | `std::vector<std::shared_ptr<const AnimalSpecies>> (private)` |  | species loaded so far |
| `failed` | `std::vector<bool> (private)` |  | species whose files could not be read |

## Lifecycle

Emplaced lazily by `animalLibrary(reg)` (AnimalAnimation preinit and every animal system); never removed. Entries may also be filled by hand (tests).

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalAnimation](../systems/AnimalAnimation.md), [AnimalBotSteer](../systems/AnimalBotSteer.md), [AnimalGait](../systems/AnimalGait.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [Herds](../systems/Herds.md), [MountSpawn](../systems/MountSpawn.md), [Mountables](../systems/Mountables.md), [SteeredWalk](../systems/SteeredWalk.md), [pass:animals](../systems/pass_animals.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **RW** | emplace, find | Via `animalLibrary(reg)`: emplaced and loaded once; species lookup and `skinMatrices`. |
| [AnimalAnimation](../systems/AnimalAnimation.md) | system | Host | **RW** | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **RW** | find, emplace | `animalLibrary(reg)` (find, else emplace and load): `find(species id)` for the index, `species(index)` loads and caches the species |
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **RW** | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **RW** | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **RW** | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [Herds](../systems/Herds.md) | system | Host | **RW** | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **RW** | find, emplace | `animalLibrary(reg)` (loads it from disk if missing): find, species (min, max, idle, walk) |
| [Mountables](../systems/Mountables.md) | system | Host | **RW** | find, emplace | `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from disk if missing; entries, `species()` (loaded on first use), directory |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **RW** | find | entries (length) and `species(index)`, which loads and caches a species on first use (only when the library already exists: `find`, never emplaced) |
| [pass:animals](../systems/pass_animals.md) | pass |  | **RW** | find, emplace, get | animalLibrary(reg) emplaces it; species(i) loads a species definition lazily; directory for the workers |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalAnimation](../systems/AnimalAnimation.md)

- Reads `resources/animals/library.json` (preinit) and each species' `species/<id>.json`, `.bin` (skeleton part) and `.anim` on first use, on the main thread
- Logs the library size, or a warning when there is no library; logs an error once per species that fails to load
- Runs a taskflow on the shared executor (waited for)

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [MountSpawn](../systems/MountSpawn.md)

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/animal_pass.cpp:155`](../../../src/renderer/passes/animal_pass.cpp#L155) | **RW** | species to draw and their geometry (`loadGeometry` on taskflow) |
| [`src/logic/player/mount.cpp:108`](../../../src/logic/player/mount.cpp#L108) | **R** | geometry of a mount to find its saddle |
| [`src/logic/animals/steer.cpp:82`](../../../src/logic/animals/steer.cpp#L82) | **RW** | species of steered animals |

