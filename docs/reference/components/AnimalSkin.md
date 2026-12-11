---
title: "AnimalSkin"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/animals/steer.h:94"
registered_as: ""
---
# AnimalSkin

Marks an `Animal` that is only the skin drawn over a world's ragdoll, not an animal to meet.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/animals/steer.h:94`](../../../src/logic/animals/steer.h#L94) |

## Description

Empty struct. `Mountables` excludes such animals (the proxy is mounted instead).

## Lifecycle

Emplaced by `AnimalAgentView` (src/view/animal_view.cpp:73) on the skin entities it draws.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Mountables](../systems/Mountables.md) |
| **W** write | [AnimalAgentView](../systems/AnimalAgentView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **W** | emplace | Host tag: the Animal is a ragdoll's drawn skin. |
| [Mountables](../systems/Mountables.md) | system | Host | **R** | view | exclude filter: a ragdoll's drawn skin is not mountable |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

