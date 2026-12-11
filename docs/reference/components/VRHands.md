---
title: "VRHands"
kind: context
generated: tools/gen_reference.py
header: "src/view/systems/vr_control.cpp:19"
registered_as: ""
---
# VRHands

File-local (anonymous namespace) context variable of VRControl: the two hand entities that follow the controllers.

| | |
|---|---|
| Kind | context |
| Header | [`src/view/systems/vr_control.cpp:19`](../../../src/view/systems/vr_control.cpp#L19) |

## Description

Not to be confused with the `VRHands` system of the physical players (`logic/player`). Defined in a .cpp, so only VRControl can see it.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `hands` | `entt::entity[2]` | {null, null} | Left (0) and right (1) hand entities; null without a headset. |

## Lifecycle

Emplaced by `VRControlSys::preinit`; filled at init when a headset is enabled.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [VRControl](../systems/VRControl.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [VRControl](../systems/VRControl.md) | system | Host | **RW** | emplace, get | File-local context variable holding the two hand entities. |

## Side effects of those systems

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

