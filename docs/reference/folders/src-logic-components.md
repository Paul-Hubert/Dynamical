# src/logic/components

Plain data structs shared by the simulation, the view and the renderer: entity components and context variables. No
logic beyond small helpers (matrices, directions).

## Files

| File | What |
|---|---|
| `transform.h` | `Transform` (component): position, rotation, scale, `matrix()` |
| `rigid_body.h` | `RigidBody`, `Ground`, `HeightField` (components, made into Jolt bodies by the `RigidBody` system) and `PhysicsStats` (context) |
| `camera.h` | `Camera` (context): the desktop free camera, `forward()`, `right()`, view and Vulkan projection matrices |
| `vr.h` | `VRRig` (context: the play area in the world), `VRPose`, `VRInput` (context: head and controllers in stage space) |
| `render_settings.h` | `RenderSettings` (context): pass toggles, lighting tiers, textures, streaming, soil, relief, vegetation and grass parameters |
| `frame_clock.h` | `FrameClock` (context): dt, time and frame number of the frame |
| `lighting_stats.h` | `LightingStats` (context): state of the ray traced lighting, `settled()` |
| `model_ref.h` | `ModelRef` (component): glTF path and tint, resolved by the viewer |
| `point_light.h` | `PointLight` (component): colour, intensity, radius of a torch |

## Main types and entry points

`Transform`, `RigidBody`, `Ground`, `HeightField`, `PointLight` and `ModelRef` have JSON forms registered in
`src/scene/system_registry.cpp`, usable in scene entities and prefabs. The context variables are emplaced by `Game`
(`FrameClock`), the renderer (`RenderSettings`, `VRRig`, `VRInput`, `LightingStats`), `PlayerControl` (`Camera`) and
the physics systems (`PhysicsStats`). Their component docs list who reads and writes them.

## Systems defined here

None.
