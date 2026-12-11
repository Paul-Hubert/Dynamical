---
title: "WorldInfo"
kind: context
generated: tools/gen_reference.py
header: "src/scene/world.h:41"
registered_as: ""
---
# WorldInfo

Index, seed and template name of a world.

| | |
|---|---|
| Kind | context |
| Header | [`src/scene/world.h:41`](../../../src/scene/world.h#L41) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `index` | `uint32_t` | 0 |  |
| `seed` | `uint64_t` | 0 |  |
| `template_name` | `std::string` |  |  |

## Lifecycle

Emplaced by `World::World`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Sandbox](../systems/Sandbox.md) | system | World | **R** | find, get | seed of the grass field |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **R** | find, get | grass seed on RESET |
| [SphereControl](../systems/SphereControl.md) | system | World | **R** | find | world index for `spawn_spacing` |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **R** | find | through `resetSphereEpisode` |

## Side effects of those systems

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

