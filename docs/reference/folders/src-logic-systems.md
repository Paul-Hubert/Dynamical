# src/logic/systems

The system base class and the set that runs systems, plus the chunk streaming systems and the box drop of the physics
test scenes.

## Files

| File | What |
|---|---|
| `system.h` | `Phase` (Every, Act, Observe) and `System`: `preinit`, `init`, `tick(dt)` (pure), `finish`, `name()`, the registry reference |
| `system_set.h`, `system_set.cpp` | `Parked` (world flag) and `SystemSet`: Pre, Post and Fixed lists with registry names and profiler zones; `preinit`, `init`, `pre_tick`, `post_tick`, `fixed_tick(h, act, observe)`, `fixed_observe_only`, `finish`, `names` |
| `chunk_systems.h`, `chunk_systems.cpp` | `ChunkManagerSys` (chunk entities around the cameras) and `ChunkGeneratorSys` (densities on the taskflow executor) |
| `box_drop.h`, `box_drop.cpp` | `BoxDropSys`: boxes and capsules dropped from the world RNG at init |

## Main types and entry points

- `System`: a system is built with the registry (and params, through its registry factory); `SystemSet` calls its
  methods. `SystemSet` opens a Tracy zone named after the registry name around every call, so a system needs no zone
  at the top of its tick.
- Order within a list is the order of `add` (the scene's order). `fixed_tick` runs Every systems each tick, Act ones on
  the first tick of the decision window, Observe ones on its last; with `Parked` set only Observe systems run. See
  [src-scene](src-scene.md) for how scenes fill the lists and worlds step them.

## Systems defined here

[ChunkManager](../systems/ChunkManager.md), [ChunkGenerator](../systems/ChunkGenerator.md),
[BoxDrop](../systems/BoxDrop.md) (registered in `src/scene/system_registry.cpp`).

Tests: `T1.6` and the name test (`tests/unit/system_set.cpp`), `S2.*` (`tests/unit/test_boxes.cpp`).
