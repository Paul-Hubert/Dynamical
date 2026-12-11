---
title: "DriveTargets"
kind: system
generated: tools/gen_reference.py
class: "DriveTargetsSys"
scope: "World"
---
# DriveTargets
Act phase: turns the window's 120 continuous actions into the swing-twist motors' gains, target orientations and target angular velocities.
| | |
|---|---|
| Kind | system |
| Class | `DriveTargetsSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:316`](../../../src/logic/agents/humanbot.h#L316), [`src/logic/agents/humanbot.cpp:556`](../../../src/logic/agents/humanbot.cpp#L556) |

## Functionality

Runs at the act phase (`DriveTargets@act`: once per decision window, at the first tick of the window, and not while the world is parked). Nothing happens for an unbuilt or kinematic bot.

For each of the 15 joints it reads 8 actions `a[8j .. 8j+7]` from `AgentIO::action`, each clamped to [-1, 1] (non-finite -> 0):
- `a0`, `a1` -> spring and damper factors in [0, 1]; stiffness = `rotation_spring * spring * torque_factor * joint.torque_factor * joint.spring_factor * drive_gain_scale`, damping likewise with `rotation_damper` and `damper_factor`; torque limit = `max_torque * torque_factor * joint.torque_factor`. Set on both the swing and twist motors.
- `a2` -> twist angle: the middle of the joint's twist range plus `a2` times its half range.
- `a3`, `a4` -> swing (y, z) as fractions of `swing_y`, `swing_z`; the swing is a rotation of their combined angle about (0, y, z); target = swing * twist, passed to `SetTargetOrientationCS`. When Jolt clamps it (dot < 0.99999) `bot.target_clamps` is incremented.
- `a5..a7` -> target angular velocity in constraint space, times `max_target_angular_velocity`.

Then `bot.decisions` is incremented and `bot.window_ticks` reset to 0 (the window's tick counter, used by Rewards).

## Lifecycle

### `tick`

Writes motor settings of every constraint from AgentIO::action; counts the decision.

## Expected behaviour

- A zero action gives half gains, the middle of the twist range, no swing and no target velocity.
- Never touches a kinematic bot.

## Ordering

After `TrainerActions@act` (which writes the action from the host or a policy) and before `PhysicsStep`. Templates `humanbot_world`, `humanbot_terrain_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | params, body joints, constraints (motor settings written), `target_clamps`, `decisions`, `window_ticks` |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | find, emplace | `action` (120 floats) |

## Side effects

- Writes Jolt SwingTwistConstraint motor settings and targets.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world@act |
| `devita_view` | world@act |
| `walker_eval` | world@act |
| `walker_terrain_eval` | world@act |
| `walker_terrain_train` | world@act |
| `walker_terrain_view` | world@act |
| `walker_train` | world@act |
| `walker_view` | world@act |

## Tests

- S6.*, T6.1 tests/unit/humanbot_joints.cpp
- tests/unit/humanbot.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)
- [docs/physical-agents/physics.md](../../../docs/physical-agents/physics.md)

