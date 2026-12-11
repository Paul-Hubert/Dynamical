---
title: "VRTracking"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:111"
registered_as: ""
---
# VRTracking

Head and hands of a headset in stage space, for one VR player.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:111`](../../../src/logic/player/player.h#L111) |

## Description

A per-player copy of the VRInput context variable (or test values): `focused` says poses can be trusted. Hands are indexed by VRInput::left / right.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `focused` | `bool` | false | a running, focused session |
| `head` | `VRPose` | invalid | stage space |
| `hands[2].pose` | `VRPose` | invalid | controller pose, stage space |
| `hands[2].velocity` | `glm::vec3` | 0 | m/s, stage |
| `hands[2].angular_velocity` | `glm::vec3` | 0 | rad/s, stage |
| `hands[2].grip` | `float` | 0 | 0..1 |
| `hands[2].trigger` | `float` | 0 | 0..1 |

## Lifecycle

Emplaced by makeVRPlayer; written each frame by VRPlayerInput (or a test).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [PlayerViewpoint](../systems/PlayerViewpoint.md), [VRBody](../systems/VRBody.md), [VRHands](../systems/VRHands.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md), [VRPlayerInput](../systems/VRPlayerInput.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | VR player |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | view | filter |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | view | focused, head pose |
| [VRHands](../systems/VRHands.md) | system | Host | **R** | try_get | of the player: focused, hands[side] |
| [VRPlayerInput](../systems/VRPlayerInput.md) | system | Host | **W** | view | focused, head, hands[i].pose / velocity / angular_velocity / grip / trigger |

## Side effects of those systems

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [VRPlayerInput](../systems/VRPlayerInput.md)

_None._

