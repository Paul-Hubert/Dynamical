---
title: "PolicySources"
kind: context
generated: tools/gen_reference.py
header: "src/onnx/policy_systems.h:38"
registered_as: ""
---
# PolicySources

Host context variable: what policy each world runs, written by ModelWatcher.

| | |
|---|---|
| Kind | context |
| Header | [`src/onnx/policy_systems.h:38`](../../../src/onnx/policy_systems.h#L38) |

## Description

One `PolicySource` (policy_systems.h:30) per world (index = world index): `spec` (the model parameter), `file` (the loaded checkpoint, empty before the first load), `step` (from `<behavior>-<step>.onnx`, -1 without), `error`. `find(world)` returns null past the end.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `worlds` | `std::vector<PolicySource>` | {} | per world: spec, file, step, error |

## Lifecycle

Emplaced by the ModelWatcher constructor; sized on its first tick.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SphereView](../systems/SphereView.md) |
| **RW** readwrite | [ModelWatcher](../systems/ModelWatcher.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ModelWatcher](../systems/ModelWatcher.md) | system | Host | **RW** | emplace, get | host: one PolicySource per world (spec, file, step, error) |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | find | Host context (ONNX builds): the policy loaded for this world. |

## Side effects of those systems

### [ModelWatcher](../systems/ModelWatcher.md)

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/sphere_view.cpp:157`](../../../src/view/sphere_view.cpp#L157) | **R** | viewer panel shows the loaded checkpoint and its step |

