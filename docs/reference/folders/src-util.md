# src/util

Small helpers shared by the simulation, the renderer and the tools: logging, paths, the profiler macros, generated
meshes, and a few templates. No systems, no components.

## Files

| File | What it holds |
|---|---|
| `log.h`, `log.cpp` | `dy::log(Level)`: `trace` / `debug` / `info` to stdout, `warning` / `error` / `critical` to stderr; `setLogFile(path)` tees both to a file (appended, flushed at every line; `dynamical_train`'s `-logFile`) |
| `paths.h`, `paths.cpp` | `executableDirectory()` (`/proc/self/exe` or `GetModuleFileNameW`); `libraryResourceFile(relative)`: `resources/<relative>` from the working directory, else the path itself if it is a file, else next to the executable, else the source tree (`DY_SOURCE_RESOURCES`) — for the generated libraries that are not copied to every build folder |
| `profile.h`, `profile.cpp` | Tracy wrapper (docs/profiling.md): `profile::start()`, `stop()`, `threadName()`, `message()`, `active()`; macros `DY_ZONE`, `DY_ZONE_N`, `DY_ZONE_DYNAMIC`, `DY_FRAME`, `DY_FRAME_NAMED`, `DY_PLOT`, empty without `TRACY_ENABLE`, one branch until `start()` |
| `profile_workers.h` | `profile::namedWorkers(prefix)`: a taskflow `WorkerInterface` that names executor threads "Worker n" in Tracy |
| `primitive_mesh.h`, `primitive_mesh.cpp` | `MeshData` (positions, normals, uvs, CCW indices); `capsuleMesh(radius, half_height)` (along Y, as Jolt's `CapsuleShape`), `sphereMesh(radius)`; used by `WorldView` through `ModelManager::add` |
| `util.h`, `util.cpp` | `readFile()` (binary, logs and returns empty on failure), `ThreadSafe<T>` (value + mutex, `*ts` gives a locking proxy), `sq`, `s_sq`, `c_sq`, `c_pow`, `lerp`, `nTimes`; `makeSet` / `removeElement` take their vector by value (legacy, their effect on the caller is only the returned count) |
| `entt_util.h` | `Alias<hash, T>` and `Entity<hash>`: wrappers that make distinct types of a value or an `entt::entity` (legacy) |
| `quad_tree.h` | `QuadTree<T>`: a sparse octree (8 children despite the name) of values with cereal serialisation (legacy from the tile map) |
| `tiled_noise.h` | `TiledNoise`: a seeded improved Perlin noise (permutation table of 512) with tiling (legacy) |

## Main types and entry points

- `dy::log`, `dy::setLogFile` — used everywhere.
- `dy::libraryResourceFile` — the animal and vegetation libraries, the animal bodies (`tests/unit/animal_debug.cpp`,
  `tests/protocol/multi_env.cpp`).
- `dy::profile::*` and the `DY_*` macros; `SystemSet` opens a zone per system call.
- `dy::capsuleMesh` (test T2.5 in `tests/unit/primitive_mesh.cpp`).
- `dy::ThreadSafe<T>`.

No systems are defined here.
