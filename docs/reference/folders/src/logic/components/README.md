# src/logic/components

The core plain-data components and context variables shared by the simulation, the viewer and the renderer: the transform, the physics body descriptions, lights and models, the camera and the VR state, the frame clock, and the render settings and lighting counters.

## Files

| File | Content |
|---|---|
| [`transform.h`](../../../../../../src/logic/components/transform.h) | [Transform](../../../../components/Transform.md): position, rotation, scale, `matrix()` |
| [`rigid_body.h`](../../../../../../src/logic/components/rigid_body.h) | [RigidBody](../../../../components/RigidBody.md), [Ground](../../../../components/Ground.md), [HeightField](../../../../components/HeightField.md), [PhysicsStats](../../../../components/PhysicsStats.md) |
| [`point_light.h`](../../../../../../src/logic/components/point_light.h) | [PointLight](../../../../components/PointLight.md) |
| [`model_ref.h`](../../../../../../src/logic/components/model_ref.h) | [ModelRef](../../../../components/ModelRef.md): a model path and colour that scenes can declare (the viewer's `ModelRenderable` is in `src/renderer`) |
| [`camera.h`](../../../../../../src/logic/components/camera.h) | [Camera](../../../../components/Camera.md): the desktop camera, view and Vulkan projection |
| [`vr.h`](../../../../../../src/logic/components/vr.h) | [VRRig](../../../../components/VRRig.md), `VRPose`, [VRInput](../../../../components/VRInput.md) |
| [`frame_clock.h`](../../../../../../src/logic/components/frame_clock.h) | [FrameClock](../../../../components/FrameClock.md) |
| [`render_settings.h`](../../../../../../src/logic/components/render_settings.h) | [RenderSettings](../../../../components/RenderSettings.md) with its nested `Lighting`, `Textures`, `Streaming`, `Vegetation`, `Grass` |
| [`lighting_stats.h`](../../../../../../src/logic/components/lighting_stats.h) | [LightingStats](../../../../components/LightingStats.md) |

## Systems

None defined here. The scene-declarable components are registered with `registerComponent` in `src/scene/system_registry.cpp`: `Transform`, `RigidBody`, `Ground`, `HeightField`, `PointLight`, `ModelRef`.

## Who uses them

- [RigidBody](../../../../systems/RigidBody.md), [Physics](../../../../systems/Physics.md), [PhysicsStep](../../../../systems/PhysicsStep.md) and [TerrainColliders](../../../../systems/TerrainColliders.md) ([src/physics](../../physics/README.md)) own the body components.
- [Torch](../../../../systems/Torch.md) creates a `PointLight`; [BoxDrop](../../../../systems/BoxDrop.md) a `ModelRef`.
- The camera is written by `PlayerControl`, `CameraWalk`, `PlayerViewpoint` (`src/view`, `src/logic/player`) and read by [ChunkManager](../../../../systems/ChunkManager.md), [ChunkGenerator](../../../../systems/ChunkGenerator.md), [Torch](../../../../systems/Torch.md) and the renderer. `VRRig` and `VRInput` are made by the VR renderer.
- `RenderSettings`, `LightingStats` and `FrameClock` are emplaced by the renderer and `Game`; headless runs have none of them, so systems use `find`.

## Design docs

- [CLAUDE.md](../../../../../../CLAUDE.md) (architecture, conventions), [docs/lighting.md](../../../../../lighting.md), [docs/graphics.md](../../../../../graphics.md), [docs/physical-agents/physics.md](../../../../../physical-agents/physics.md).
