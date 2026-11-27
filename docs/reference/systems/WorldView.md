# WorldView

| | |
|---|---|
| Class | `dy::WorldViewSys` (`src/view/world_view.h`, `src/view/world_view.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `worlds` ("all" or [indices], default all: anything not an array means all); `spacing` (float, 6 m: world i is drawn at `gridOffset(i)`); `colors` ([[r, g, b(, a)], ...], optional: world i's bodies take `colors[i % n]` instead of their own) |
| Runs | host **post**, after everything that moves the worlds (`WorldStepper` in pre) so it draws this frame's ticks; every scene with worlds and a renderer (`*_view`, `vr_roller`, `player_deer`...) |

## Purpose

Draws the bodies of the simulation worlds (scenes.md): one host entity with `Transform` + `ModelRenderable` per shape,
so the renderer only reads the host registry. Worlds are laid on a centred row-major XZ grid (`gridOffset`).

## Behaviour

- **gridOffset(index, count, spacing)** (static, also used by `AnimalAgentView`): `cols = ceil(sqrt(count))`,
  `rows = ceil(count / cols)`, offset `((x - (cols-1)/2) * spacing, 0, (z - (rows-1)/2) * spacing)`.
- **tick** (returns without `Worlds` or `ModelManager`); `alpha` = `WorldStepperState::alpha` or 1. For each kept world:
  1. Each `Ground` with a created body: a grey box primitive of `Ground::size` with its top at `top_y`.
  2. Each `Transform` + created `RigidBody`: pose from `PhysicsPose` mixed by `alpha` (else the `Transform`), plus the
     body's `offset`; colour = `ModelRef::color` if any, else a hash of the entity, overridden by `colors`; model = box
     primitive scaled by `2 * half_extent`, sphere primitive by `2 * half_extent.x`, or a capsule mesh generated per
     (radius, half height) with `capsuleMesh` and registered as `ModelManager::add("capsule:<r>:<h>")`.
  3. Each `Transform` + `WorldShape` (shapes drawn without a body of their own, e.g. the humanbot's segments): same
     with `WorldShape::type` and its `half_extent` (rotation re-normalised).
  4. A host entity per (world, source entity) is created on first sight with `Transform`, `ModelRenderable` (model,
     colour fixed at creation) and `WorldViewLink`, then its `Transform` set to grid offset + pose, scale.
  5. Links whose source was not seen this frame are destroyed.
- **finish**: destroys every link entity.

Edge cases: the model and colour of a host entity are not updated after creation (a body that changes shape keeps its
first model); worlds missing from `worlds` are not drawn but keep their place in the grid.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `ModelManager` | context | RW | `ctx().find`: `load`, `add` |
| `ModelC` | component | W | made by `ModelManager::load` / `add` |
| `WorldStepperState` | context | R | `ctx().find`: alpha |
| `Ground` | component | R | world `view` |
| `RigidBody` | component | R | world `view` |
| `WorldShape` | component | R | world `view` |
| `PhysicsPose` | component | R | world `try_get` |
| `ModelRef` | component | R | world `try_get`: colour |
| `Transform` | component | RW | world `view` (read); host `emplace`, `get`, written |
| `ModelRenderable` | component | W | host `emplace` |
| `WorldViewLink` | component | W | host `emplace` |

## Side effects

- Creates and destroys host entities as world bodies appear and go away.
- Uploads a capsule mesh to the GPU per new (radius, half height) through `ModelManager::add`.

## Interactions

- After `WorldStepper` and before `renderer->render()`; `ModelPass` draws the entities. `SphereView`,
  `AnimalAgentView` place their markers and skins on the same grid.

## Tests and scenes

"V2.1 test_boxes_view at frame 300 matches its golden" (`tests/capture/worlds_boxes.capture.json`), "P2 check: scripted
clicks pause and single-step WorldStepper"; `T2.5` (`tests/unit/primitive_mesh.cpp`) tests `capsuleMesh`.
