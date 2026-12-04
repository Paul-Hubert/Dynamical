# Torch

`TorchSys` · [`src/logic/sky/sky.cpp`](../../../src/logic/sky/sky.cpp) · scope Host · renderer no · folder [src/logic/sky](../folders/src/logic/sky/README.md)

A point light of the scene: one entity with a [Transform](../components/Transform.md) and a [PointLight](../components/PointLight.md). Carried, it stays at a fixed offset from the desktop camera, as if held; otherwise it stays where it was put.

## Behaviour

**Constructor** keeps the params.

**init**

1. Builds a `PointLight` from `color` (a 3-element array; ignored otherwise), `intensity`, `radius`.
2. `carried` (default true); `offset` and `position` are read when they are 3-element arrays.
3. Creates the torch entity with `Transform(position)` and the `PointLight`.

**tick**: when carried, the torch entity is valid and the context has a [Camera](../components/Camera.md): `position = camera.position + right x offset.x + cross(right, forward) x offset.y + forward x offset.z`, with the camera's `right()` and `forward()` (so `offset` is x to the right, y up, z ahead). The rotation is not touched.

**finish**: destroys the torch entity.

The renderer's `Lights` picks the few point lights nearest the viewers each frame; `RenderSettings::Lighting::shadowed_torches` decides how many cast traced shadows.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `color` | [1, 0.62, 0.3] | linear colour |
| `intensity` | 12 | light on a surface facing it one metre away |
| `radius` | 18 | metres; nothing is lit beyond |
| `carried` | true | follows the desktop camera |
| `offset` | [0.35, -0.25, 0.8] | metres from the camera: right, up, ahead (carried) |
| `position` | [0, 0, 0] | world position (not carried; the initial position otherwise) |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | torch position |
| [PointLight](../components/PointLight.md) | create | init | its light |
| [Transform](../components/Transform.md) | write | tick | follows the camera when carried |
| [Transform](../components/Transform.md), [PointLight](../components/PointLight.md) | destroy | finish | the torch entity |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Camera](../components/Camera.md) | read | tick | position, forward, right (optional: the torch stays put without it) |

## Side effects

- Creates one entity in init, destroys it in finish.

## Order and dependencies

- After the system that moves the camera (`CameraWalk`, `PlayerControl`) in the pre list, so the torch is where the camera is this frame.
- Scenes: `forest_torch` (carried, `intensity: ${torch_intensity}`, `radius: ${torch_radius}`), `tautavel_walk_torch`.

## Tests

- Capture `lighting_torch` (`tests/capture/lighting_torch.capture.json`, scene `forest_torch`). No unit test.
