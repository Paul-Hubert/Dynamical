---
title: "BodySync"
kind: system
generated: tools/gen_reference.py
class: "BodySyncSys"
scope: "World"
---
# BodySync
After the physics step: reads every segment's pose and velocities into `HumanBot::state`, finite-differences joint anchor velocities, counts the tick, and moves the drawn shapes.
| | |
|---|---|
| Kind | system |
| Class | `BodySyncSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:331`](../../../src/logic/agents/humanbot.h#L331), [`src/logic/agents/humanbot.cpp:624`](../../../src/logic/agents/humanbot.cpp#L624), [`src/logic/agents/humanbot.cpp:75`](../../../src/logic/agents/humanbot.cpp#L75) |

## Functionality

`readState` copies each Jolt body's position, rotation, linear and angular velocity into `bot.state` (`RagdollState`, 16 segments). For every joint, the 'anchor' (the child segment's origin) velocity is `(anchor - anchor_previous) / h` when the history is valid and h > 0; the previous anchor is then updated and `history_valid` set. `bot.tick` and `bot.window_ticks` are incremented: this is the bot's episode clock.

With `draw`, every `WorldShape` + `Transform` entity gets the world pose of its shape (segment pose times local offset): its `PhysicsPose` is emplaced if missing, shifted (previous <- current) and set, and its `Transform` is written, so `WorldView` can interpolate between physics steps.

Works for dynamic and kinematic bots alike (the IK and rig worlds read the kinematic bodies moved by RigPoseApply / TrackActions).

## Lifecycle

### `tick`

Reads Jolt state into HumanBot, increments tick counters, updates drawn shapes.

## Expected behaviour

- `HumanBot::state` always reflects the last physics step when the observe phase runs.
- `tick` counts physics ticks since the episode's reset.

## Ordering

Right after `PhysicsStep`; before `Energy`, `EnergyFormulas`, `Task`, `Termination`, `GaitChecks` and the observe phase, which all read `bot.state`. Used by every HumanBot template: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`); ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`WorldShape`](../components/WorldShape.md) | **R** (read) | view | segment and local offset of each drawn shape (only with `draw`) |
| [`Transform`](../components/Transform.md) | **W** (write) | view | world pose of the drawn shape |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | try_get, emplace | previous/current pose for interpolation in WorldView |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | `state` (positions, rotations, velocities, anchor velocities), `tick`, `window_ticks` |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | find, emplace | body positions and velocities |

## Side effects

- Emplaces PhysicsPose on drawn shape entities.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `rig_anim` | world |
| `rig_check` | world |
| `walker_demo` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## Tests

- tests/unit/humanbot.cpp
- tests/unit/humanbot_rig.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)

