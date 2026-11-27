# Torch

| | |
|---|---|
| Class | `dy::TorchSys` (`src/logic/sky/sky.h`, `src/logic/sky/sky.cpp`) |
| Registered | `src/logic/sky/sky.cpp` (`registerSky`) — scope Host, needs renderer no |
| Params | `color` ([3 floats], (1, 0.62, 0.3)); `intensity` (float, 12); `radius` (float, 18): the `PointLight`; `carried` (bool, true): kept at `offset` from the desktop camera, else left at `position`; `offset` ([3 floats], (0.35, -0.25, 0.8)): x to the camera's right, y up, z ahead; `position` ([3 floats], (0, 0, 0)) |
| Runs | host pre, after the system that moves the camera (`CameraWalk`, `PlayerControl`) so that the torch is where the camera is this frame |

## Purpose

A point light of the scene (scenes `forest_torch`, `tautavel_walk_torch`): a torch carried by the viewer or a fixed
light. The renderer lights the scene with the few `PointLight` + `Transform` entities nearest to the viewers.

## Behaviour

**Constructor**: keeps the params.

**init**: makes a `PointLight` (colour only when `color` is an array of 3), reads `carried`, `offset` and `position`
(each only when an array of 3), creates the torch entity with `Transform(position)` and the `PointLight`.

**tick**: when carried and the entity is valid and the context has a `Camera`: with `f = forward()`, `r = right()`,
`Transform::position = camera.position + r × offset.x + cross(r, f) × offset.y + f × offset.z`. The rotation is not
touched.

**finish**: destroys the torch entity when it is still valid.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | W | create_entity, emplace, get (position written), destroy_entity |
| `PointLight` | component | W | emplace |
| `Camera` | context | R | find |

## Side effects

- One entity created in init and destroyed in finish.

## Interactions

- The renderer's `Lights` reads `PointLight` + `Transform` every frame; `RenderSettings::Lighting::shadowed_torches`
  decides how many cast traced shadows.

## Tests and scenes

Shot `tests/capture/lighting_torch.capture.json`; no unit test of the system itself.
