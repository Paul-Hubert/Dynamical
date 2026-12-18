---
title: "HerdAnimal"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/herd.h:61"
registered_as: ""
---
# HerdAnimal

On each animal of a herd: which herd kind and cell it belongs to, whether it is walking and how fast.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/herd.h:61`](../../../src/logic/animals/herd.h#L61) |

## Description

Written by `Herds` for whoever looks at the animals. While a member is steered (`AnimalSteer` / `SteeredWalk`), `moving` is false and `speed` 0.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `herd` | `uint32_t` | 0 | index of its herd's kind in `HerdDefinition::kinds` |
| `cell` | `glm::ivec2` | 0 | the world cell its herd is anchored to |
| `moving` | `bool` | false | walking toward its place in the herd |
| `speed` | `float` | 0 | m/s over the ground |

## Lifecycle

Emplaced by `Herds` when a herd spawns; destroyed with the entity when the herd despawns, or removed alone when the member is steered at that time (it outlives its herd).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SteeredWalk](../systems/SteeredWalk.md) |
| **RW** readwrite | [Herds](../systems/Herds.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Herds](../systems/Herds.md) | system | Host | **RW** | emplace, get, remove, destroy_entity | emplaced at spawn (herd kind, cell); `moving`, `speed` written each tick; removed from a steered member when its herd despawns |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | try_get | the starting speed |

## Side effects of those systems

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/animals/steer.cpp:75`](../../../src/logic/animals/steer.cpp#L75) | **R** | `SteeredWalk` checks whether a steered animal belongs to a herd |

