# src/util

Small helpers with no knowledge of the engine: logging, the profiler macros, resource paths, primitive meshes, noise, and a few templates.

## Files

| File | Content |
|---|---|
| [`log.h`](../../../../../src/util/log.h), [`log.cpp`](../../../../../src/util/log.cpp) | `dy::log(level)` stream (trace to critical); `setLogFile` tees everything to a file flushed at each line (`dynamical_train -logFile`) |
| [`profile.h`](../../../../../src/util/profile.h), [`profile.cpp`](../../../../../src/util/profile.cpp) | Tracy wrapper: `profile::start`, `stop`, `threadName`, `message`; `DY_ZONE`, `DY_ZONE_N`, `DY_ZONE_DYNAMIC`, `DY_FRAME`, `DY_FRAME_NAMED`, `DY_PLOT`; nothing recorded before `start()`, empty without `DYNAMICAL_PROFILE` |
| [`profile_workers.h`](../../../../../src/util/profile_workers.h) | `profile::namedWorkers()`: names taskflow workers in the profiler |
| [`paths.h`](../../../../../src/util/paths.h), [`paths.cpp`](../../../../../src/util/paths.cpp) | `executableDirectory`, `libraryResourceFile` (working directory, then the path, then next to the executable, then the source tree: for the generated libraries) |
| [`primitive_mesh.h`](../../../../../src/util/primitive_mesh.h), [`primitive_mesh.cpp`](../../../../../src/util/primitive_mesh.cpp) | `MeshData`, `capsuleMesh` (as Jolt's capsule), `sphereMesh` |
| [`util.h`](../../../../../src/util/util.h), [`util.cpp`](../../../../../src/util/util.cpp) | `readFile`, small vector templates, `sq`, `c_pow`, `ThreadSafe<T>` (mutex-guarded value with a `Locker`) |
| [`tiled_noise.h`](../../../../../src/util/tiled_noise.h) | `TiledNoise`: a seeded Perlin noise (used by `GrassPass`) |
| [`quad_tree.h`](../../../../../src/util/quad_tree.h) | `QuadTree<T>`: an eight-child sparse tree with Cereal serialisation, from the older engine; included nowhere |
| [`entt_util.h`](../../../../../src/util/entt_util.h) | `Alias` and `Entity` wrappers keyed by a hashed string (included by `src/view/game.cpp`) |

## Systems

None.

## Components and context variables defined here

None.

## How it fits

- Every folder logs through `log.h`; `SystemSet` ([src/logic/systems](../logic/systems/README.md)) and the GPU profile (`src/renderer/context/gpu_profile.*`) use `profile.h`.
- `WorldView` uses `capsuleMesh` for capsule bodies; the scene loader, the terrain pass, the animal agents and bodies and the sandbox find their files with `libraryResourceFile`.

## Design docs

- [docs/profiling.md](../../../../profiling.md) (profiler, `tools/profile_run.py`).
