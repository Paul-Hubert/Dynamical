---
title: "Holder"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:192"
registered_as: ""
---
# Holder

The FPS hold: picks up the dynamic body looked at and holds it in front of the eyes through a BodyDrive.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:192`](../../../src/logic/player/player.h#L192) |

## Description

`interact` picks up or drops, `primary` throws, the control axis (wheel) moves it nearer or further. Needs an input component and PlayerView. Presses are detected against `was_interact` / `was_primary`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `reach` | `float` | 3 | m, pick-up ray |
| `distance` | `float` | 1.2 | m in front of the eyes |
| `min_distance` | `float` | 0.6 | m |
| `max_distance` | `float` | 2.5 | m |
| `wheel_step` | `float` | 0.15 | m per notch |
| `max_force` | `float` | 1500 | N per axis of the drive: heavier stays on the ground |
| `max_torque` | `float` | 300 | N m |
| `throw_speed` | `float` | 8 | m/s |
| `break_distance` | `float` | 1.5 | m off its place: dropped |
| `held` | `entt::entity` | null | written |
| `held_rotation` | `glm::quat` | identity | written: body rotation in the view's frame |
| `was_interact` | `bool` | false | written: last seen button state |
| `was_primary` | `bool` | false | written: last seen button state |

## Lifecycle

Emplaced by makeFPSPlayer.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [Hold](../systems/Hold.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Hold](../systems/Hold.md) | system | Host | **RW** | view | parameters read; held, held_rotation, distance, was_interact, was_primary written |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |

## Side effects of those systems

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

