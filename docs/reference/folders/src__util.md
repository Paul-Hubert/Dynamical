---
title: "src/util"
kind: folder
generated: tools/gen_reference.py
---
# `src/util/`

Small shared utilities: logging, profiling macros (Tracy), resource paths, primitive meshes, noise, a quad tree, EnTT helpers and ThreadSafe.

## How it fits together

No ECS components or systems live here. `log.*`: `dy::log(level)` streams with an optional mirror file (`setLogFile`, used by dynamical_train). `profile.*` / `profile_workers.h`: the `DY_ZONE*`, `DY_FRAME*`, `DY_PLOT` macros, `profile::start/stop/message`, and named taskflow workers; nothing is recorded until `profile::start()`. `paths.*`: executable directory and resource lookup (working directory, executable, source tree). `util.*`: `readFile`, small math helpers and `ThreadSafe<T>` (mutex-guarded value). `primitive_mesh.*`: capsule and sphere meshes matching Jolt shapes. `tiled_noise.h` (Perlin noise), `quad_tree.h`, `entt_util.h` (typed `Alias` / `Entity` wrappers) are older helpers.

## Files

| File | Role |
|---|---|
| [`entt_util.h`](../../../src/util/entt_util.h) | `Alias` and `Entity` typed wrappers for EnTT values |
| [`log.cpp`](../../../src/util/log.cpp) | log streams and the mirror log file |
| [`log.h`](../../../src/util/log.h) | `dy::log`, levels, `setLogFile` |
| [`paths.cpp`](../../../src/util/paths.cpp) | executable directory, resource path resolution |
| [`paths.h`](../../../src/util/paths.h) | `executableDirectory`, `libraryResourceFile` |
| [`primitive_mesh.cpp`](../../../src/util/primitive_mesh.cpp) | capsule and sphere mesh generation |
| [`primitive_mesh.h`](../../../src/util/primitive_mesh.h) | `MeshData`, primitive mesh functions |
| [`profile.cpp`](../../../src/util/profile.cpp) | Tracy start/stop, thread names, messages |
| [`profile.h`](../../../src/util/profile.h) | profiler macros and `profile::` functions |
| [`profile_workers.h`](../../../src/util/profile_workers.h) | `NamedWorkers`: names taskflow workers in the profiler |
| [`quad_tree.h`](../../../src/util/quad_tree.h) | generic `QuadTree<T>` (cereal serialisable) |
| [`tiled_noise.h`](../../../src/util/tiled_noise.h) | `TiledNoise`: tileable Perlin noise |
| [`util.cpp`](../../../src/util/util.cpp) | `readFile` and helpers |
| [`util.h`](../../../src/util/util.h) | file reading, math helpers, `ThreadSafe<T>`, `lerp` |

