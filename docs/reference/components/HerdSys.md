---
title: "HerdSys"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/herd.h:97"
registered_as: ""
---
# HerdSys

Context variable `HerdSys*`: the scene's `Herds` system itself, so others can ask what herd a cell has without spawning it.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/herd.h:97`](../../../src/logic/animals/herd.h#L97) |

## Description

Published by `Herds` in preinit (`insert_or_assign<HerdSys*>(this)`). Public queries: `all()` (the live herds with their members), `def()` (the parsed `HerdDefinition`: `HerdParams` and `HerdKind`s), `describe(cell, herd)` (the deterministic herd of a cell, or false), `nearest(kind, from, reach, home)` (home of the nearest herd of a kind name). The pointer is valid as long as the system lives.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `(pointer)` | `HerdSys*` | this | the Herds system |

## Lifecycle

Set by `Herds` preinit; not removed when the system finishes.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [HerdWatch](../systems/HerdWatch.md) |
| **W** write | [Herds](../systems/Herds.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | `HerdSys*` context variable: `def()` (kinds, cell size) and `describe(cell)` for herd homes. |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | find | `HerdSys*`: `nearest()` for a kind not yet around (which in turn reads `AnimalLibrary` through `describe`) |
| [Herds](../systems/Herds.md) | system | Host | **W** | emplace_or_replace | `HerdSys*` = this, `insert_or_assign` in preinit |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/camera_walk.cpp:95`](../../../src/view/camera_walk.cpp#L95) | **R** | `CameraWalk::herdsBy` scores lines by the herds along them (`def`, `describe`) |

