---
title: "SoilLayers"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/terrain/soil_maps.h:19"
registered_as: ""
---
# SoilLayers

Where the passes find the soil map of a chunk (layer of a 2D array image) while they record.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/terrain/soil_maps.h:19`](../../../src/renderer/terrain/soil_maps.h#L19) |

## Description

`layer(slot, chunk)` is -1 when disabled or not baked. Wraps a `ChunkLayers` (layers recycled NUM_FRAMES + 1 frames after release).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `chunks` | `ChunkLayers` |  | slot -> layer map |
| `enabled` | `bool` | true | RenderSettings::soil |

## Lifecycle

Emplaced by `SoilMaps` (renderer), updated each frame, erased in its destructor.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md) |
| **RW** readwrite | [renderer:SoilMaps](../systems/renderer_SoilMaps.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | find | soil map layer of each chunk, pushed per draw |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | find | layer of each chunk's soil map (layer(slot, entity)) |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **RW** | emplace, get, erase | chunk->layer table and the enabled flag |

## Side effects of those systems

### [pass:grass](../systems/pass_grass.md)

- Reads or writes ./resources/grass_raycast_<kind>.bin for the ten kinds (bakes on all cores when stale; logs times and the megabytes of the textures)
- GPU uploads: ~252 MB of ray textures at construction, one height-map layer per new chunk
- Logs an error when the ray layers exceed maxImageArrayLayers, a warning for an unknown grass_kind or an unwritable file
- Records one to three `drawIndirect` per chunk with a height layer into each target's command buffer

### [pass:terrain](../systems/pass_terrain.md)

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

### [renderer:SoilMaps](../systems/renderer_SoilMaps.md)

- GPU uploads of one 67² layer per baked chunk

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/terrain/soil_maps.cpp:37`](../../../src/renderer/terrain/soil_maps.cpp#L37) | **RW** | emplaced and updated |
| [`src/renderer/passes/terrain_pass.cpp:326`](../../../src/renderer/passes/terrain_pass.cpp#L326) | **R** |  |
| [`src/renderer/passes/grass_pass.cpp:430`](../../../src/renderer/passes/grass_pass.cpp#L430) | **R** |  |

