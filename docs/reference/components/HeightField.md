---
title: "HeightField"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/rigid_body.h:55"
registered_as: "HeightField"
---
# HeightField

Rolling hills: a static Jolt height field centred on the origin, sampled from a sum of plane waves.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/rigid_body.h:55`](../../../src/logic/components/rigid_body.h#L55) |
| Scene name | `HeightField` |

## Description

`RigidBodySys` draws the waves (`drawWaves`: wavelengths log-uniform in `wavelength`, directions and phases uniform, amplitudes `wave_slope / k`) from `seed`, or from one draw of the world RNG when `seed` is 0, samples them on `samples` x `samples` points `spacing` apart and adds a static HeightFieldShape body. `height(x, z)` is the smooth surface. Scene JSON validates: samples a power of 2 >= 8, spacing > 0, waves >= 0, 0 < wavelength.min <= max, seed >= 0.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `samples` | `int` | 256 | per side, power of 2 >= 8 |
| `spacing` | `float` | 0.5 | metres between samples |
| `waves` | `int` | 6 | number of plane waves |
| `wavelength` | `glm::vec2` | (6, 40) | log-uniform range of the wavelengths, metres |
| `wave_slope` | `float` | 0.07 | steepest slope of each wave (amplitude x wavenumber) |
| `friction` | `float` | 1 |  |
| `restitution` | `float` | 0 |  |
| `seed` | `uint32_t` | 0 | 0: one draw of the world RNG |
| `wave_list` | `std::vector<HeightField::Wave>` | empty | drawn at creation: `k` (wave vector, rad/m), `amplitude`, `phase` |
| `body` | `uint32_t` | 0xffffffff | Jolt body id |

## Lifecycle

Created from scene entities (`common/sphere_world_hills.json`); body removed with the component or at finish.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [RigidBody](../systems/RigidBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [RigidBody](../systems/RigidBody.md) | system | Both | **RW** | view, get, on_destroy | static height field bodies; `wave_list` drawn when empty, `body` written |

## Side effects of those systems

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:105`](../../../src/scene/system_registry.cpp#L105) | **RW** | JSON emplace and save |
| [`src/physics/height_field.cpp`](../../../src/physics/height_field.cpp) | **RW** | `drawWaves`, `sampleHeights`, `HeightField::height` |

