---
title: "VegetationPreload"
kind: context
generated: tools/gen_reference.py
header: "src/logic/vegetation/vegetation.h:102"
registered_as: ""
---
# VegetationPreload

Species the vegetation pass loads before any plant uses them.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/vegetation/vegetation.h:102`](../../../src/logic/vegetation/vegetation.h#L102) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `species` | `std::vector<uint32_t>` | empty | library indices, sorted |

## Lifecycle

Set by `Forest` init.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:vegetation](../systems/pass_vegetation.md) |
| **W** write | [Forest](../systems/Forest.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Forest](../systems/Forest.md) | system | Host | **W** | insert_or_assign | every species of the layers, sorted |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | species to load ahead of the plants (ForestSys) |

## Side effects of those systems

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/vegetation_pass.cpp:352`](../../../src/renderer/passes/vegetation_pass.cpp#L352) | **R** |  |

