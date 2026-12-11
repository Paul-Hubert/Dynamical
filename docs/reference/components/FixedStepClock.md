---
title: "FixedStepClock"
kind: context
generated: tools/gen_reference.py
header: "src/physics/physics_sys.h:31"
registered_as: ""
---
# FixedStepClock

The host's fixed 60 Hz step accumulator, shared by TerrainColliders (look-ahead) and Physics (steps).

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/physics_sys.h:31`](../../../src/physics/physics_sys.h#L31) |

## Description

`stepsFor(dt)` = `min((accumulator + min(dt, 0.25)) / fixed_dt, max_steps)`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `fixed_dt` | `static constexpr float` | 1/60 | seconds per step |
| `max_steps` | `static constexpr int` | 4 | per frame; slower frames drop simulation time |
| `accumulator` | `double` | 0 | seconds not simulated yet |
| `sim_time` | `double` | 0 | seconds simulated (collider eviction clock) |

## Lifecycle

Created on demand by `Physics` and `TerrainColliders` (`fixedStepClock`, `src/physics/physics_sys.cpp:53`).

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [Physics](../systems/Physics.md), [TerrainColliders](../systems/TerrainColliders.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Physics](../systems/Physics.md) | system | Host | **RW** | find, emplace | accumulator and `sim_time` |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **RW** | find, emplace | `stepsFor(dt)` and `sim_time`; created if missing |

## Side effects of those systems

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

