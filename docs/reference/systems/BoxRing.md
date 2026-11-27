# BoxRing

| | |
|---|---|
| Class | `dy::BoxRingSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/base_scene.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre in `base`, after `ChunkGenerator` (whose preinit creates the `TerrainGenerator` it reads in init) |

## Purpose

Demo content of the `base` scene: a ring of twelve dynamic boxes dropped on the terrain around the spawn.

## Behaviour

- **init**: for `i` in 0..11, angle `i * 30°`, size `1 + i % 4` m, position on a 25 m circle, y =
  `surfaceHeight(x, z) + size + 4`; `spawnBox` with a colour from the angle, then the box `Transform::rotation` is set
  to `angleAxis(angle, normalize(1, 1, 0))`. A missing box model (`spawnBox` returns null) skips that box.
- **preinit**, **tick**, **finish**: empty.

Failure mode: `ctx().get<std::shared_ptr<TerrainGenerator>>()` throws/asserts if no `ChunkGenerator` is in the scene.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `TerrainGenerator` | context | R | `ctx().get<std::shared_ptr<TerrainGenerator>>()` |
| `ModelManager` | context | RW | through `spawnBox`: `load("./resources/models/box.gltf")` |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `Transform` | component | RW | emplaced by `spawnBox`, then `get` to set the rotation |
| `ModelRenderable` | component | W | emplaced by `spawnBox` |
| `RigidBody` | component | W | emplaced by `spawnBox` (dynamic box, half extent size/2) |

## Side effects

- Creates 12 entities at init; their Jolt bodies are made by `RigidBody` on its next tick.

## Interactions

- `RigidBody`, `TerrainColliders`, `Physics` drop the boxes on the ground.

## Tests and scenes

The base captures and probe ("V0.1", "V0.2", "V1.1", "V2.2" captures, "S0.1" / "S1.1" probes of `RigidBody`
entities against `tests/golden/base_probe.csv`), T2.4 in `tests/unit/base_scene.cpp`.
