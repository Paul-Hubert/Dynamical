# DriveTargets

| | |
|---|---|
| Class | `dy::DriveTargetsSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `DriveTargets@act` (first tick of each decision window), after `TrainerActions@act` (or a policy) wrote the action, before `PhysicsStep` |

## Purpose

Turns the window's action (8 floats per joint, 15 joints) into the joint motors of the HumanBot ragdoll, as Unity's
`BotJoint.OnActionReceived`.

## Behaviour

Returns at once when the ragdoll is not built or is kinematic. For each joint `j`, with `a = action[8j .. 8j+7]`
(non-finite values read as 0, others clamped to [-1, 1]):

1. `spring = (a0 + 1) / 2`, `damper = (a1 + 1) / 2`; `scale = torqueFactor x joint.torque_factor`.
   Stiffness = `rotationSpring x spring x scale x joint.spring_factor x drive_gain_scale`, damping likewise with
   `rotationDamper` and `damper_factor`; torque limit = `maxTorque x scale`. Written to both the swing and the twist motor.
2. Target orientation in constraint space: twist = mid of [twist_min, twist_max] + a2 x half range; swing = a rotation of
   length |(a3 swing_y, a4 swing_z)| about (0, y, z); q = swing x twist. `SetTargetOrientationCS`; when Jolt's clamped
   result differs (|dot| < 0.99999) `target_clamps` is incremented.
3. Target angular velocity = (a5, a6, a7) x `maxTargetAngularVelocity`.

Then `decisions++` and `window_ticks = 0` (the window starts here; `BodySync` counts its ticks).

An action of zero is mid twist, no swing, half gains (test T6.3).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | get: params, body, constraints; writes `target_clamps`, `decisions`, `window_ticks` |
| `AgentIO` | context | R | `action` |

## Side effects

Writes motor spring settings, torque limits and targets of all 15 Jolt `SwingTwistConstraint`s.

## Interactions

Needs `AgentFactory`. The action is written by the host, `Policy`, or a heuristic in the `TrainerActions@act` slot.
`Rewards` reads `window_ticks` (window length) and the same action for its per-joint stats.

## Tests and scenes

`tests/unit/humanbot.cpp` (T6.3), `tests/unit/humanbot_joints.cpp` (S6.2 step responses, S6.4 standing),
`tests/unit/humanbot_rig.cpp` (S7.5, S8.4 rollouts against Unity).
