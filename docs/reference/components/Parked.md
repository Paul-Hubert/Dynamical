---
title: "Parked"
kind: context
generated: tools/gen_reference.py
header: "src/logic/systems/system_set.h:14"
registered_as: ""
---
# Parked

World flag: a killed agent waits for the end of its decision window; only Observe systems run.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/systems/system_set.h:14`](../../../src/logic/systems/system_set.h#L14) |

## Description

Checked by `SystemSet::fixed_tick`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `value` | `bool` | false | parked |

## Lifecycle

Emplaced by `World::World`; set by agents (sphere roller, humanbot, animal agents) when an episode ends mid-window.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [AgentFactory](../systems/AgentFactory.md), [AnimalEpisode](../systems/AnimalEpisode.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalRewards](../systems/AnimalRewards.md), [AnimalTermination](../systems/AnimalTermination.md), [Episode](../systems/Episode.md), [Rewards](../systems/Rewards.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [SphereTask](../systems/SphereTask.md), [Termination](../systems/Termination.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | find | set to false: the world runs again |
| [AnimalEpisode](../systems/AnimalEpisode.md) | system | World | **W** | find | parks the world at the end of an episode |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | find | set to false by the reset |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **W** | find | cleared by the reset |
| [AnimalTermination](../systems/AnimalTermination.md) | system | World | **W** | find | parks the world on a death |
| [Episode](../systems/Episode.md) | system | World | **W** | find | set true at an episode end |
| [Rewards](../systems/Rewards.md) | system | World | **W** | find | set to false: the world runs again |
| [SphereControl](../systems/SphereControl.md) | system | World | **W** | find | un-parked on reset |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **W** | find | un-parked when the end is reported |
| [SphereTask](../systems/SphereTask.md) | system | World | **W** | find | parked when the episode ends out of bounds |
| [Termination](../systems/Termination.md) | system | World | **W** | find | set true on a kill |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalEpisode](../systems/AnimalEpisode.md)

_None._

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [AnimalTermination](../systems/AnimalTermination.md)

_None._

### [Episode](../systems/Episode.md)

- Parks the world.

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [SphereTask](../systems/SphereTask.md)

- Parks the world (stops `Every`-phase systems) when the sphere leaves the field

### [Termination](../systems/Termination.md)

- Parks the world (SystemSet skips non-observe systems).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/systems/system_set.cpp:76`](../../../src/logic/systems/system_set.cpp#L76) | **R** | skips Every/Act systems |
| [`src/logic/agents/humanbot.cpp:212`](../../../src/logic/agents/humanbot.cpp#L212) | **W** |  |
| [`src/logic/agents/sphere_roller.cpp:66`](../../../src/logic/agents/sphere_roller.cpp#L66) | **W** |  |
| [`src/logic/animals/animal_agent.cpp:64`](../../../src/logic/animals/animal_agent.cpp#L64) | **W** |  |

