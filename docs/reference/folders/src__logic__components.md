---
title: "src/logic/components"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/components/`

Plain-data components and context variable types shared across the engine: transforms, rigid bodies and grounds, the desktop camera, VR state, render settings, frame clock, point lights, model references, lighting statistics.

## How it fits together

Headers only. Entity components: `Transform`, `RigidBody` (and the static `Ground`, `HeightField`), `ModelRef`, `PointLight`. Context variables: `Camera` (desktop camera, written by camera systems, read by streaming and the renderer), `VRRig` / `VRInput` (play area and headset state, written by the VR renderer and VR systems), `RenderSettings` (pass toggles and quality, emplaced by the renderer, edited by the debug menu and the graphics level), `FrameClock` (frame time, written by the main loop), `LightingStats` and `PhysicsStats` (counters for the debug menu and captures).

`Transform`, `RigidBody`, `Ground`, `HeightField`, `PointLight` and `ModelRef` have a JSON form registered in `scene/system_registry.cpp` so scenes and prefabs can declare them. `RigidBody`/`Ground`/`HeightField` become Jolt bodies through the `RigidBody` system.

## Files

| File | Role |
|---|---|
| [`camera.h`](../../../src/logic/components/camera.h) | `Camera` context variable: desktop free camera, view/projection matrices (Vulkan clip space) |
| [`frame_clock.h`](../../../src/logic/components/frame_clock.h) | `FrameClock` context variable: dt, time, frame number of the main loop |
| [`lighting_stats.h`](../../../src/logic/components/lighting_stats.h) | `LightingStats` context variable: progress of the ray traced lighting, `settled()` for captures |
| [`model_ref.h`](../../../src/logic/components/model_ref.h) | `ModelRef` component: glTF path and colour for headless/world entities |
| [`point_light.h`](../../../src/logic/components/point_light.h) | `PointLight` component: torch light colour, intensity, radius |
| [`render_settings.h`](../../../src/logic/components/render_settings.h) | `RenderSettings` context variable: pass toggles, lighting tiers, textures, streaming budgets, soil, vegetation and grass parameters |
| [`rigid_body.h`](../../../src/logic/components/rigid_body.h) | `RigidBody`, `Ground`, `HeightField` components and the `PhysicsStats` context variable |
| [`transform.h`](../../../src/logic/components/transform.h) | `Transform` component: position, rotation, scale |
| [`vr.h`](../../../src/logic/components/vr.h) | `VRRig`, `VRPose`, `VRInput`: VR play area placement and headset/controller state |

## Components and context types defined here

- [`Camera`](../components/Camera.md) (context): The free flying camera of the desktop window.
- [`FrameClock`](../components/FrameClock.md) (context): Frame time of the main loop, written before the systems tick.
- [`Ground`](../components/Ground.md) (component): A flat static ground: a Jolt box whose top face is at top_y, on the STATIC layer.
- [`HeightField`](../components/HeightField.md) (component): Rolling hills: a static Jolt height field centred on the origin, sampled from a sum of plane waves.
- [`LightingStats`](../components/LightingStats.md) (context): What the ray traced lighting is doing, for the debug menu and for captures, which wait for settled().
- [`ModelRef`](../components/ModelRef.md) (component): A glTF model (path under resources/) and colour to draw at the entity's Transform, in a form headless code can carry.
- [`PhysicsStats`](../components/PhysicsStats.md) (context): Counters and timings of the host physics for the debug menu.
- [`PointLight`](../components/PointLight.md) (component): A torch or a fire next to a Transform; the few nearest to the viewers light the scene.
- [`RenderSettings`](../components/RenderSettings.md) (context): Runtime toggles and quality values of the scene passes, edited from the debug menu and set from the graphics level.
- [`RigidBody`](../components/RigidBody.md) (component): A Jolt body for the entity: shape, motion type and material; the Jolt body id once created.
- [`Transform`](../components/Transform.md) (component): Position, rotation and scale of an entity in the world.
- [`VRInput`](../components/VRInput.md) (context): Headset and controller state written by the VR renderer after xrWaitFrame, in stage space.
- [`VRRig`](../components/VRRig.md) (context): Where the VR play area (OpenXR stage space) sits in the world.

