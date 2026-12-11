---
title: "GaitModels"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/gait.h:123"
registered_as: ""
---
# GaitModels

Context variable: the gait models (`GaitModel`: legs, stance phases, speed, anchors) of the species' gait clips, analysed by `analyseGait` on first use.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/gait.h:123`](../../../src/logic/animals/gait.h#L123) |

## Description

`get(species, clip)` (src/logic/animals/gait.cpp:348) returns the cached model or analyses the clip and logs the result (legs and their stance, or why there is no procedural walk). Keys are `AnimalSpecies` pointers (stable: the library keeps species alive) and clip indices. A `GaitModel` (src/logic/animals/gait.h:41) holds `valid`, `problem`, `clip`, `period` (s), `speed` (m/s its planted feet cover), `ground` (model y), `legs` (`GaitLeg`: chain hip to foot, joints under each, attach joint, touch / lift phases, duty, sole, apex, reach, travel, stand point, 16-sample swing rise, front / left), `hind`/`fore` hip z, `height`, `anchor` (per joint the hip of its leg, or itself).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `models` | `std::unordered_map<const AnimalSpecies*, std::unordered_map<int, GaitModel>>` | empty | per species and clip index |

## Lifecycle

Emplaced by `AnimalGait` in preinit when missing; never cleared.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AnimalGait](../systems/AnimalGait.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **RW** | find, emplace, get | per species pointer and clip, analysed on first use |

## Side effects of those systems

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

