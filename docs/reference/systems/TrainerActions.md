---
title: "TrainerActions"
kind: system
generated: tools/gen_reference.py
class: "TrainerActionsSys"
scope: "World"
---
# TrainerActions
The Act-phase placeholder of training templates: does nothing, the training host writes `AgentIO::action` itself.
| | |
|---|---|
| Kind | system |
| Class | `TrainerActionsSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/sphere_roller.h:133`](../../../src/logic/agents/sphere_roller.h#L133) |

## Functionality

An empty system (its `tick` has no body). Training templates list it as `TrainerActions@act` to mark the slot where actions come from: in `mode=train` the host (`WorldsEnvironment::step`) writes every agent's `action` / `discrete` before stepping, so nothing needs to happen in the world. Viewer and eval scenes replace the slot (`systems.replace`) with `Policy@act` (one agent per world), `Policies@act` (component agents), or `SphereHeuristic@act`.

Listed in almost every agent world template: `common/sphere_world.json`, `sphere_world_hills.json`, `pursuit_world.json`, `sandbox_world.json`, `humanbot_world.json`, `humanbot_terrain_world.json`, `animal_world.json`, `animal_orders_world.json`, `animal_terrain_world.json`, and the scenes built on them.

## Lifecycle

### `tick`

Nothing.

## Expected behaviour

- Never changes any state.

## Ordering

Act phase (first tick of a window), before the systems that read the action.

## Components (read / write)

_None._

## Context variables (read / write)

_None._

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_eval` | world@act |
| `animal_orders_eval` | world@act |
| `animal_orders_train` | world@act |
| `animal_stand` | world@act |
| `animal_terrain_eval` | world@act |
| `animal_terrain_train` | world@act |
| `animal_terrain_view` | world@act |
| `animal_train` | world@act |
| `animal_view` | world@act |
| `devita_train` | world@act |
| `devita_view` | world@act |
| `player_deer` | world@act |
| `pursuit` | world@act |
| `pursuit_eval` | world@act |
| `sandbox_eval` | world@act |
| `sandbox_heuristic` | world@act |
| `sandbox_puppet` | world@act |
| `sandbox_train` | world@act |
| `sandbox_view` | world@act |
| `sphere_roll` | world@act |
| `sphere_roll_hills` | world@act |
| `sphere_view` | world@act |
| `sphere_view_heuristic` | world@act |
| `vr_roller` | world@act |
| `walker_eval` | world@act |
| `walker_terrain_eval` | world@act |
| `walker_terrain_train` | world@act |
| `walker_terrain_view` | world@act |
| `walker_train` | world@act |
| `walker_view` | world@act |
| `wheel_roll` | world@act |
| `wheel_view` | world@act |

## See also

- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)
- [docs/action-agents.md](../../../docs/action-agents.md)

