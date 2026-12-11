---
title: "src/logic/systems"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/systems/`

The System base class and SystemSet scheduler, plus the chunk streaming/generation systems and the BoxDrop world init system.

## How it fits together

`System` (`system.h`) has `preinit`, `init`, `tick(dt)`, `finish` and `name()`; it holds the registry it runs in. `SystemSet` (`system_set.h/.cpp`) keeps three lists: `Pre` and `Post` (host, ticked once per frame before and after the renderer prepares) and `Fixed` (a world's lane, ticked at its physics rate). In the fixed lane each system has a `Phase`: `Every` tick, `Act` on the first tick of a decision window, `Observe` on the last; when the world's `Parked` flag is set only Observe systems run, and `fixed_observe_only` runs them alone (trainer RESET). preinit/init/finish run over all lists in order; each call is wrapped in a Tracy zone named after the system's registry name.

The terrain pipeline starts here: `ChunkManager` creates `ChunkC` entities around the viewers and tags far ones `ChunkDestroying`; `ChunkGenerator` fills them with densities from the `TerrainGenerator` on the taskflow executor (`ChunkVolume` + `ChunkMeshPending` or `ChunkEmpty`); `Terrain` (renderer) then meshes and destroys them. `BoxDrop` is a world init system of the physics test scenes.

## Files

| File | Role |
|---|---|
| [`box_drop.cpp`](../../../src/logic/systems/box_drop.cpp) | `BoxDropSys` ("BoxDrop"): drops random boxes/capsules with the world RNG at init |
| [`box_drop.h`](../../../src/logic/systems/box_drop.h) | `BoxDropSys` declaration and params |
| [`chunk_systems.cpp`](../../../src/logic/systems/chunk_systems.cpp) | `ChunkManagerSys` (streaming around camera / VR rig) and `ChunkGeneratorSys` (taskflow density generation) |
| [`chunk_systems.h`](../../../src/logic/systems/chunk_systems.h) | declarations of the chunk systems |
| [`system.h`](../../../src/logic/systems/system.h) | `System` base class and `Phase` (Every / Act / Observe) |
| [`system_set.cpp`](../../../src/logic/systems/system_set.cpp) | `SystemSet`: lists, phases, parking, profiler zones |
| [`system_set.h`](../../../src/logic/systems/system_set.h) | `SystemSet` and the `Parked` world context flag |

## Systems implemented here

- [BoxDrop](../systems/BoxDrop.md): World init system of the test scenes: drops a grid of random boxes (and optionally capsules) above the ground with the world RNG.
- [ChunkGenerator](../systems/ChunkGenerator.md): Fills new chunks with marching cubes densities from the TerrainGenerator on the taskflow executor, nearest chunks first.
- [ChunkManager](../systems/ChunkManager.md): Streams marching cubes chunk entities in and out around the desktop camera and the VR rig.

## Components and context types defined here

- [`Parked`](../components/Parked.md) (context): World flag: a killed agent waits for the end of its decision window; only Observe systems run.

