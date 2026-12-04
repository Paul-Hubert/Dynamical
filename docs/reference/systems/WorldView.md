# WorldView

`WorldViewSys` · [`src/view/world_view.cpp`](../../../src/view/world_view.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

Draws the bodies of the scene's worlds (docs/physical-agents/scenes.md): one host entity with `Transform`, [ModelRenderable](../components/ModelRenderable.md) and [WorldViewLink](../components/WorldViewLink.md) per shape of a world, so the renderer keeps reading the host registry only. World i sits at `gridOffset(i)` on the XZ plane. Dynamic bodies are drawn between their last two ticks with WorldStepper's alpha.

## Behaviour

**Constructor**: `spacing`; `worlds` only when it is an array of indices (the string "all", used by every scene, means every world); `colors` as [r, g, b(, a)] arrays.

**tick** (nothing without `Worlds` or `ModelManager`):
1. alpha = `WorldStepperState::alpha` (1 without it).
2. For each shown world, offset = `gridOffset(i, count, spacing)`: worlds on a centred, row-major grid of ceil(sqrt(count)) columns.
3. Each created `Ground` of the world: a box of `size`, its top at `top_y`, grey-green.
4. Each `Transform` + created `RigidBody`: pose interpolated from `PhysicsPose` when present, moved by the body's `offset`; colour from `ModelRef::color`, else a hash of the entity id, else overridden by `colors[i % n]`. Box: the unit box primitive scaled by 2 x `half_extent`; sphere: the sphere primitive scaled by the diameter; anything else: a capsule mesh made once per (radius, half height) with `ModelManager::add("capsule:r:h", capsuleMesh(...))`.
5. Each `Transform` + `WorldShape` (shapes drawn without a body): same, pose interpolated and normalised.
6. A host entity is created the first time a (world, entity) pair is seen (with the model and colour of that moment: they are not updated later); its `Transform` is written every frame (offset + position, rotation, scale).
7. Pairs not seen this frame: their host entity is destroyed.

**finish**: destroys every host entity it made.

`gridOffset` is public and static: AnimalAgentView places its skins with it.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `worlds` | every world | array of world indices to draw; a string ("all") means every world |
| `spacing` | 6 | metres between worlds on the grid; 0 puts them all at the origin |
| `colors` | none | per world (cyclic) colour overriding the bodies' own |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, write | tick | host: one per drawn shape |
| [ModelRenderable](../components/ModelRenderable.md) | create | tick | host: model and colour |
| [WorldViewLink](../components/WorldViewLink.md) | create, destroy | tick, finish | host: which body it draws |
| [Ground](../components/Ground.md) | read | tick | world: ground boxes |
| [Transform](../components/Transform.md) | read | tick | world: poses |
| [RigidBody](../components/RigidBody.md) | read | tick | world: shape, size, offset |
| [PhysicsPose](../components/PhysicsPose.md) | read | tick | world, optional: interpolation |
| [ModelRef](../components/ModelRef.md) | read | tick | world, optional: colour |
| [WorldShape](../components/WorldShape.md) | read | tick | world: shapes without a body |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | |
| [ModelManager](../components/ModelManager.md) | readwrite | tick | primitives, capsule meshes |
| [WorldStepperState](../components/WorldStepperState.md) | read | tick | optional: alpha |

## Side effects

Creates and destroys host entities as world bodies appear and go away; capsule meshes uploaded to the GPU once per size.

## Order and dependencies

In the post list, after the pre list's `WorldStepper` has stepped the worlds this frame; the `model` pass draws its entities. Scenes: every scene with worlds and a renderer (sphere_view, sphere_view_heuristic, wheel_view, vr_roller, walker_view, walker_terrain_view, walker_demo_terrain_view, animal_view, animal_demo_view, animal_terrain_view, ik_walk_slope, ik_walk_terrain, rig_anim, devita_view, sandbox_view, player_deer, test_boxes_view).

## Tests

GPU: "V2.1 test_boxes_view at frame 300 matches its golden" (`tests/capture/worlds_boxes.capture.json`) and the WorldStepper pause / step check (`worlds_stepper.capture.json`). Stubbed in `tests/support/test_systems.cpp`.
