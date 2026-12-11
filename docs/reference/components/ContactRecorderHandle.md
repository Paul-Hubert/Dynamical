---
title: "ContactRecorderHandle"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/humanbot_formulas.cpp:25"
registered_as: ""
---
# ContactRecorderHandle

Owns the Jolt ContactImpulseListener that records the solved contacts of each step for EnergyFormulas.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/humanbot_formulas.cpp:25`](../../../src/logic/agents/humanbot_formulas.cpp#L25) |

## Description

Defined in an anonymous namespace of humanbot_formulas.cpp. `ContactRecorder::OnContactSolved` appends each `JPH::ContactImpulseReport` (patched Jolt); EnergyFormulas reads and clears them every tick. Training worlds step on one thread, so the vector is not locked.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `recorder` | `std::shared_ptr<ContactRecorder>` |  | the listener installed with `PhysicsSystem::SetContactImpulseListener` |

## Lifecycle

Emplaced by EnergyFormulas on its first eval tick; lives with the world.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [EnergyFormulas](../systems/EnergyFormulas.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [EnergyFormulas](../systems/EnergyFormulas.md) | system | World | **RW** | find, emplace | owns the ContactRecorder listener (defined in humanbot_formulas.cpp) |

## Side effects of those systems

### [EnergyFormulas](../systems/EnergyFormulas.md)

- Sets the Jolt PhysicsSystem's ContactImpulseListener (once per world).

