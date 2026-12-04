# DriveTargets

`DriveTargetsSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Act phase of the HumanBot walker: turns the window's 120 actions into the motor settings of the 15 joint constraints (docs/physical-agents/physics.md). The motors then hold these targets for the whole decision window.

## Behaviour

Only `tick`. It runs as `DriveTargets@act`, on the first tick of each decision window, after `TrainerActions@act` (or the `Policy@act` that replaces it in viewer scenes). It returns at once when the walker is not built or is kinematic.

For each joint `j`, it reads the 8 values `AgentIO::action[8j .. 8j+7]`, each clamped to [-1, 1] (a non-finite value counts as 0):

| Value | Meaning |
|---|---|
| 0 | spring factor s = (a0 + 1) / 2 |
| 1 | damper factor d = (a1 + 1) / 2 |
| 2 | twist: mid + a2 × half of the twist range |
| 3, 4 | swing about the plane and normal axes: a3 × `swing_y`, a4 × `swing_z` |
| 5, 6, 7 | target angular velocity in constraint space × `max_target_angular_velocity` |

With scale = `torque_factor` (params) × the joint's `torque_factor`:
- stiffness = `rotation_spring` × s × scale × joint `spring_factor` × `drive_gain_scale`
- damping = `rotation_damper` × d × scale × joint `damper_factor` × `drive_gain_scale`
- torque limit = `max_torque` × scale

These go to both the swing and the twist motor. The target orientation is swing × twist, where swing is a rotation of length |(a3 swing_y, a4 swing_z)| about (0, y, z) and twist is about X. It is set with `SetTargetOrientationCS`; when Jolt's clamped value differs from the asked one, `HumanBot::target_clamps` is incremented. The target angular velocity is set with `SetTargetAngularVelocityCS`.

Then `decisions` is incremented and `window_ticks` reset to 0.

## Parameters

None. Gains come from `HumanBot::params` (the params file and `AgentEnvParams`): `rotation_spring`, `rotation_damper`, `max_torque`, `torque_factor`, `drive_gain_scale`, `max_target_angular_velocity`.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | body, params, constraints; `decisions`, `window_ticks`, `target_clamps` |
| [AgentIO](../components/AgentIO.md) | read | tick | `action` |

## Side effects

Writes Jolt swing-twist motor settings, target orientations and target angular velocities.

## Order and dependencies

After `AgentFactory` and the action slot (`TrainerActions@act`, `Policy@act`), before `PhysicsStep`. Scenes: the `humanbot_world` and `humanbot_terrain_world` templates (walker_train, walker_view, walker_eval, devita_train, devita_view, walker_terrain_train, walker_terrain_eval, walker_terrain_view).

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) T6.3 (action zero is mid twist, full deflection the limits), S4.3; [tests/unit/humanbot_joints.cpp](../../../tests/unit/humanbot_joints.cpp) S6.2, S6.4; [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S7.5, S8.4.
