# ModelLineup

`ModelLineupSys` · [`src/view/systems/base_scene.cpp`](../../../src/view/systems/base_scene.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Part of the `base` scene: every glTF file dropped into `resources/models` is lined up behind the spawn point, scaled to about 4 m tall, with a dynamic box collider around its bounds.

## Behaviour

**init**: iterates `./resources/models` (not its subfolders; a missing folder is ignored). For each `.gltf` or `.glb` other than `box.gltf`, in directory order:
1. `ModelManager::load`; skipped if it fails.
2. Reads the model's `ModelC` bounds; scale = 4 / height (height at least 1 mm).
3. Creates an entity at (x, ground - min.y x scale + 2, 15) with `Transform` (scale), `ModelRenderable` and a dynamic `RigidBody` box with `half_extent` and `offset` from the scaled bounds.
4. x starts at -20 and grows by 8 m per model.

**preinit**, **tick**, **finish**: nothing.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | |
| [ModelRenderable](../components/ModelRenderable.md) | create | init | |
| [RigidBody](../components/RigidBody.md) | create | init | box around the bounds |
| [ModelC](../components/ModelC.md) | read | init | bounds of the loaded model |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [ModelManager](../components/ModelManager.md) | readwrite | init | loads each file |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | required (`get`), `std::shared_ptr`: surface height |

## Side effects

Reads the directory and every glTF in it (ModelManager uploads their buffers to the GPU). The lineup depends on what is in the folder, so it changes the base goldens when a model is added.

## Order and dependencies

After `ChunkGenerator` (TerrainGenerator), before `RigidBody`. Scene: base.

## Tests

`tests/unit/base_scene.cpp` (T2.4 order); base goldens and probe as for BoxRing.
