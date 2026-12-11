---
title: "Worlds"
kind: context
generated: tools/gen_reference.py
header: "src/scene/world.h:81"
registered_as: ""
---
# Worlds

The worlds of a scene in dynamical (host context variable), stepped by WorldStepper and drawn by WorldView.

| | |
|---|---|
| Kind | context |
| Header | [`src/scene/world.h:81`](../../../src/scene/world.h#L81) |

## Description

`list` of `World` (each its own registry, Jolt system, clock, RNG and fixed lane). `step(ticks, executor)` steps them in parallel.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `list` | `std::vector<std::unique_ptr<World>>` | empty |  |

## Lifecycle

Emplaced in `Game::start` when the scene has worlds (`src/view/game.cpp:146`).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalBotSteer](../systems/AnimalBotSteer.md), [DesktopRoller](../systems/DesktopRoller.md), [GaitView](../systems/GaitView.md), [ModelWatcher](../systems/ModelWatcher.md), [SandboxWatch](../systems/SandboxWatch.md), [SphereView](../systems/SphereView.md), [VRRoller](../systems/VRRoller.md), [WalkerView](../systems/WalkerView.md), [WorldView](../systems/WorldView.md) |
| **RW** readwrite | [WorldStepper](../systems/WorldStepper.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **R** | find | Every world (skins), the viewed one. |
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **R** | find | the scene's world registries |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | find | The ridden world. |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | find | The viewed world. |
| [ModelWatcher](../systems/ModelWatcher.md) | system | Host | **R** | find, get | host: the world registries |
| [SandboxWatch](../systems/SandboxWatch.md) | system | Host | **R** | find | World 0's registry. |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | find | The followed world. |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | find | The ridden world. |
| [WalkerView](../systems/WalkerView.md) | system | Host | **R** | find | The viewed world. |
| [WorldStepper](../systems/WorldStepper.md) | system | Host | **RW** | find | `step(ticks)` advances every world registry (all their systems run inside). |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | find | All world registries. |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [ModelWatcher](../systems/ModelWatcher.md)

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

### [SandboxWatch](../systems/SandboxWatch.md)

_None._

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [WalkerView](../systems/WalkerView.md)

- ImGui window `Walker`.

### [WorldStepper](../systems/WorldStepper.md)

- Runs every world's fixed systems (physics steps, agents, policies) synchronously on the main thread.
- ImGui window `Worlds`.

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/game.cpp:146`](../../../src/view/game.cpp#L146) | **W** | create, preinit, init, finish |
| [`src/onnx/policy_systems.cpp:134`](../../../src/onnx/policy_systems.cpp#L134) | **R** | policies per world |

