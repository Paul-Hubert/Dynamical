---
title: "Animal"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/animal.h:162"
registered_as: ""
---
# Animal

An animal of the library, next to a `Transform`: which species, which clip it plays and where in it, with a cross fade from the previous clip.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/animal.h:162`](../../../src/logic/animals/animal.h#L162) |

## Description

The kinematic animal. `AnimalAnimation` advances `time` (and the fade) by `dt * rate` and writes the entity's `AnimalPose`; `AnimalPass` draws `Transform` + `Animal` + `AnimalPose` (the `Transform` carries a uniform scale). `play(next, seconds = 0.3)` (src/logic/animals/animal.cpp:390) does nothing when `next` is already the clip; otherwise it moves the current clip, time and rate to `previous*`, restarts `fade` at 0 with `fade_duration = seconds`, sets `clip = next`, `time = 0`. Clip indices are into `AnimalSpecies::clips` (role clips: `idle`, `walk`, `trot`, `run`, `eat`, `rest_clip`). With `in_place` the root motion of the clip is removed: whoever moves the `Transform` moves the animal. The physical animals of the worlds are drawn through an `Animal` marked `AnimalSkin`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `species` | `uint32_t` | 0 | index in `AnimalLibrary::entries` |
| `clip` | `int` | -1 | index in the species' clips; -1: the bind pose (also set when out of range) |
| `time` | `float` | 0 | seconds into the clip (wrapped by sampling when it loops, clamped otherwise) |
| `rate` | `float` | 1 | playback speed; `AnimalGait`, `Herds`, `SteeredWalk` set it to match the ground speed |
| `in_place` | `bool` | true | the clip's motion joint travel is removed |
| `previous` | `int` | -1 | clip blended from during a fade |
| `previous_time` | `float` | 0 | seconds into the previous clip, still advancing |
| `previous_rate` | `float` | 1 | its playback speed |
| `fade` | `float` | 0 | seconds since the change |
| `fade_duration` | `float` | 0 | seconds of the cross fade (smoothstep weight) |

## Lifecycle

Emplaced by the systems that place animals (`AnimalLineup`, `AnimalWalkers`, `Herds` at spawn, `MountSpawn`, the ragdoll skin of `AnimalAgentView`); destroyed with the entity (herds despawn their members, `Herds::finish`). Never removed on its own.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Mountables](../systems/Mountables.md), [pass:animals](../systems/pass_animals.md) |
| **W** write | [AnimalAgentView](../systems/AnimalAgentView.md), [MountSpawn](../systems/MountSpawn.md) |
| **RW** readwrite | [AnimalAnimation](../systems/AnimalAnimation.md), [AnimalGait](../systems/AnimalGait.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [Herds](../systems/Herds.md), [SteeredWalk](../systems/SteeredWalk.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **W** | emplace | Host skin entity: species index. |
| [AnimalAnimation](../systems/AnimalAnimation.md) | system | Host | **RW** | view | reads `species`, `clip`, `rate`, `previous_rate`, `fade_duration`; writes `time`, `fade`, `previous_time`, and `clip = -1` when out of range |
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **RW** | view | reads `species`, `clip`, `time`; writes `rate` so the steps match the ground speed |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **RW** | emplace, view | emplaced with `species`; each tick reads `clip`, `species` and calls `play()`, sets `rate` |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **RW** | emplace, view, get | emplaced at init (`species`, `clip`, `rate` without procedural); read (`species`) each tick |
| [Herds](../systems/Herds.md) | system | Host | **RW** | emplace, get, destroy_entity | emplaced at spawn (species, idle/walk clip, time); `play()` and `rate` while grazing and walking; `clip` read |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **W** | emplace | species, clip, time |
| [Mountables](../systems/Mountables.md) | system | Host | **R** | view | species |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **RW** | try_get | species read; `play` and `rate` written |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | view | species index |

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
| [`src/renderer/passes/animal_pass.cpp:390`](../../../src/renderer/passes/animal_pass.cpp#L390) | **R** | `AnimalPass` draws `Transform` + `Animal` + `AnimalPose` (species, lod by screen height) |
| [`src/view/animal_view.cpp:71`](../../../src/view/animal_view.cpp#L71) | **W** | the viewer of the physical animals emplaces an `Animal` as the skin of a world's ragdoll |

