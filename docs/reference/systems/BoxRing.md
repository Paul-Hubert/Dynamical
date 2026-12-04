# BoxRing

`BoxRingSys` · [`src/view/systems/base_scene.cpp`](../../../src/view/systems/base_scene.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Part of the `base` scene (the old `SceneSys`, split in three with ModelLineup and BoxThrower): a ring of twelve dynamic boxes dropped on the marching cubes terrain around the spawn point.

## Behaviour

**init**: for i in 0..11, angle = i x 30°, size = 1 + (i mod 4) metres, at (25 cos, 25 sin) on XZ, y = surface height + size + 4 m. Each box comes from `spawnBox` (a `Transform`, a `ModelRenderable` of `box.gltf` tinted by the angle, a dynamic box `RigidBody`), then its rotation is set to `angle` about the (1, 1, 0) axis. A missing `box.gltf` skips the box.

**preinit**, **tick**, **finish**: nothing.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, readwrite | init | box pose, rotation set after spawn |
| [ModelRenderable](../components/ModelRenderable.md) | create | init | box model |
| [RigidBody](../components/RigidBody.md) | create | init | dynamic box |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | required (`get`), `std::shared_ptr`: surface height |
| [ModelManager](../components/ModelManager.md) | readwrite | init | loads `box.gltf` |

## Side effects

Twelve entities with physics bodies (made by the `RigidBody` system on its next tick).

## Order and dependencies

After `ChunkGenerator`, which creates the `TerrainGenerator` in its preinit; before `RigidBody` and `Physics`. Scene: base.

## Tests

`tests/unit/base_scene.cpp` (T2.4 order). The base goldens (`tests/capture/base.capture.json`, V0.x, V1.1, V2.2) and the base probe (S0.1, S1.1: `probe_entities=RigidBody`, `tests/golden/base_probe.csv`) record where these boxes fall.
