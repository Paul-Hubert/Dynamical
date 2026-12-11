---
title: "WorldStepperState"
kind: context
generated: tools/gen_reference.py
header: "src/view/world_stepper.h:11"
registered_as: ""
---
# WorldStepperState

Where the drawn worlds are between their last two ticks (`alpha`), and the state of the Worlds panel (pause, single step, tick count).

| | |
|---|---|
| Kind | context |
| Header | [`src/view/world_stepper.h:11`](../../../src/view/world_stepper.h#L11) |

## Description

Host context variable published by WorldStepper. `alpha` is the interpolation factor between `PhysicsPose::prev_*` and the current pose used by every host system that draws world bodies.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `alpha` | `double` | 1.0 | Accumulated time / h after stepping (0..1); 1 while paused. |
| `h` | `double` | 1/60 | Fixed tick length (s), from world 0's `WorldClock::dt`. |
| `paused` | `bool` | false | No ticks while true (panel checkbox). |
| `step_once` | `bool` | false | One tick on the next frame while paused (Step button). |
| `ticks` | `uint64_t` | 0 | Total ticks run by the stepper. |

## Lifecycle

Emplaced by `WorldStepperSys::preinit`; read with `find` (optional) by WorldView, SphereView, VRRoller, DesktopRoller.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [DesktopRoller](../systems/DesktopRoller.md), [SphereView](../systems/SphereView.md), [VRRoller](../systems/VRRoller.md), [WorldView](../systems/WorldView.md) |
| **RW** readwrite | [WorldStepper](../systems/WorldStepper.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | find | `alpha`. |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | find | `alpha`. |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | find | `alpha`. |
| [WorldStepper](../systems/WorldStepper.md) | system | Host | **RW** | emplace, get | `h`, `paused`, `step_once`, `ticks`, `alpha`. |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | find | `alpha`. |

## Side effects of those systems

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [WorldStepper](../systems/WorldStepper.md)

- Runs every world's fixed systems (physics steps, agents, policies) synchronously on the main thread.
- ImGui window `Worlds`.

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

