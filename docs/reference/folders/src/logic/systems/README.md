# src/logic/systems

The system machinery every scene runs on (the `System` base class and `SystemSet`, which ticks the pre, post and fixed lists), and the two core host systems that stream the marching cubes world, plus the box dropping world system of the test scenes.

## Files

| File | Content |
|---|---|
| [`system.h`](../../../../../../src/logic/systems/system.h) | `System`: `preinit`, `init`, `tick(dt)`, `finish`, `name()`, a reference to the registry; `Phase` (`Every`, `Act`, `Observe`) of the fixed lane |
| [`system_set.h`](../../../../../../src/logic/systems/system_set.h), [`.cpp`](../../../../../../src/logic/systems/system_set.cpp) | `SystemSet`: the Pre, Post and Fixed lists, registry names, a profiler zone around each call; `fixed_tick(h, act, observe)` runs `Act` systems on the first tick of a decision window and `Observe` systems on its last, only `Observe` while the world is `Parked`; `fixed_observe_only()` for a RESET; the `Parked` world flag |
| [`chunk_systems.h`](../../../../../../src/logic/systems/chunk_systems.h), [`.cpp`](../../../../../../src/logic/systems/chunk_systems.cpp) | [ChunkManager](../../../../systems/ChunkManager.md) and [ChunkGenerator](../../../../systems/ChunkGenerator.md) |
| [`box_drop.h`](../../../../../../src/logic/systems/box_drop.h), [`.cpp`](../../../../../../src/logic/systems/box_drop.cpp) | [BoxDrop](../../../../systems/BoxDrop.md) |

## Systems

| System | Scope | What it does |
|---|---|---|
| [ChunkManager](../../../../systems/ChunkManager.md) | Host | chunk entities within the view distance of the camera and the VR rig, far ones tagged `ChunkDestroying` |
| [ChunkGenerator](../../../../systems/ChunkGenerator.md) | Host | chunk densities on the taskflow executor, nearest first; owns the host's `TerrainGenerator` |
| [BoxDrop](../../../../systems/BoxDrop.md) | World | drops random boxes and capsules in `box_world` |

## Components and context variables defined here

- Context: [Parked](../../../../components/Parked.md) (world flag read by `SystemSet::fixed_tick`).
- The chunk components the chunk systems use are defined in [src/logic/terrain](../terrain/README.md).

## How it fits

- `SystemSet::preinit`, `init` and `finish` go through the pre, post and fixed lists in that order, each in scene order: a system's preinit sees what earlier systems emplaced (the generator of `ChunkGenerator` before `TerrainColliders`, `Forest`).
- Scenes name systems by their registry name (`registerSystem` in `src/scene/system_registry.cpp` and next to each class); the scene loader builds them and adds them to a `SystemSet` (`src/scene`). Game (`src/view/game.cpp`) calls `pre_tick`, the renderer, `post_tick`; worlds call `fixed_tick` at their physics rate.
- A system needs no profiler zone at the top of its `tick`: `SystemSet` opens one named after it (`preinit <name>`, `init <name>`, `finish <name>` too).

## Design docs

- [docs/physical-agents/simulation.md](../../../../../physical-agents/simulation.md) (lanes, phases, parking), [docs/physical-agents/scenes.md](../../../../../physical-agents/scenes.md) (scene files), [docs/profiling.md](../../../../../profiling.md) (system zones).
