---
title: "Disturbances"
kind: system
generated: tools/gen_reference.py
class: "DisturbancesSys"
scope: "World"
---
# Disturbances
Random pushes: with probability `push_chance` per tick, an impulse and an angular impulse on one random segment of the ragdoll.
| | |
|---|---|
| Kind | system |
| Class | `DisturbancesSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:323`](../../../src/logic/agents/humanbot.h#L323), [`src/logic/agents/humanbot.cpp:604`](../../../src/logic/agents/humanbot.cpp#L604) |

## Functionality

Every tick (when not parked), for a built, dynamic bot whose params have `randomize` on (and not `recording`) and `pushing` on: draws `rng.uniform()`; when it is <= `push_chance` it picks a uniformly random segment, and applies to its Jolt body an impulse of random direction (`unitSphere`, y made positive: never pushes down) and an angular impulse of random direction, both of magnitude `push_force * total_mass * cbrt(uniform())`.

`pulling` / `pull_chance` / `pull_force` are read from the params and env params but are not used here.

## Lifecycle

### `tick`

Maybe one random impulse per tick.

## Expected behaviour

- No effect unless `randomize && pushing && !recording` and the bot is dynamic.
- Pushes never point downward.

## Ordering

Before `PhysicsStep` (impulses are integrated by the next step). Templates `humanbot_world`, `humanbot_terrain_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | get | params (randomize, pushing, push_chance, push_force, total_mass), body ids |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | chance, segment, directions, magnitudes |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `AddImpulse`, `AddAngularImpulse` |

## Side effects

- Applies Jolt impulses.
- Consumes WorldRng draws every tick when pushing is on.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)

