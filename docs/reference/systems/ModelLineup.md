# ModelLineup

| | |
|---|---|
| Class | `dy::ModelLineupSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/base_scene.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre in `base`, after `ChunkGenerator` |

## Purpose

Demo content of the `base` scene: every glTF file put in `resources/models/` (not its subfolders, not `box.gltf`) is
lined up behind the spawn point, scaled to 4 units tall, with a dynamic box collider around its bounds.

## Behaviour

- **init**: iterates `std::filesystem::directory_iterator("./resources/models")` (errors ignored), keeps `.gltf` and
  `.glb` except `box.gltf`. For each file that `ModelManager::load` loads: reads `ModelC::min/max`, `scale = 4 /
  height`, position (x, y, 15) with x from -20 in steps of 8 and y = `surfaceHeight - min.y * scale + 2`; creates an
  entity with `Transform` (uniform scale), `ModelRenderable` (no tint) and a dynamic `RigidBody` box whose
  `half_extent` and `offset` come from the scaled bounds.
- **preinit**, **tick**, **finish**: empty.

The order follows the directory iteration (file system dependent). A file that fails to load is logged by
`ModelManager` and skipped.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `ModelManager` | context | RW | `ctx().get`: `load` |
| `TerrainGenerator` | context | R | `ctx().get<std::shared_ptr<TerrainGenerator>>()` |
| `ModelC` | component | RW | emplaced by `ModelManager::load`; `get` for its bounds |
| `Transform` | component | W | `emplace` |
| `ModelRenderable` | component | W | `emplace` |
| `RigidBody` | component | W | `emplace` (dynamic box) |

## Side effects

- Reads the directory `resources/models` and the glTF files (tinygltf, GPU buffers through `ModelManager`).
- One entity per model.

## Interactions

- `RigidBody` / `Physics` make and simulate the bodies.

## Tests and scenes

The base captures and probes (see `BoxRing`), T2.4 in `tests/unit/base_scene.cpp`.
