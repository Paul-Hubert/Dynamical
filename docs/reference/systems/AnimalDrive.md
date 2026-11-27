# AnimalDrive

| | |
|---|---|
| Class | `dy::AnimalDriveSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `@act` (first tick of a decision window), after `TrainerActions@act` or `Policy@act` (which fill `AgentIO::action`), before `PhysicsStep` |

## Purpose

The action of the decision window as motor gains and targets of the ragdoll's joints. A zero action holds the
standing pose at half gains.

## Behaviour

- **tick**: nothing when the bot is not built or kinematic. `driveAnimalBot(bot, io.action)` with strength 1, for
  every joint `j` and its 8 values (non finite values are 0, all clamped to [-1, 1]):
  1. Spring and damper gains `0.02 + 0.98 (a + 1) / 2` of the body file's stiffness and damping (never zero: a spring
     without stiffness is rigid to Jolt), on both swing and twist motors; torque limit = `max_torque`.
  2. Motor state `PositionAndVelocity`, or `Off` when the bot is `limp` (with a small friction torque, 0.0005 of the
     max torque); changed only when it differs.
  3. Target orientation: twist and the two swings, each mapped piecewise from its lower limit (-1) through the
     standing pose (0) to its upper limit (+1), as a constraint space rotation. When Jolt clamps it,
     `target_clamps` counts it.
  4. Target angular velocity = values 5 to 7 times `max_target_angular_velocity`.
  5. `decisions++`, `window_ticks = 0`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get: body, parts; decisions, window_ticks, target_clamps |
| `AgentIO` | context | R | `agentIO(reg)`: action |

## Side effects

Writes the Jolt `SwingTwistConstraint`s' motor settings, states, friction and targets.

## Interactions

Fed by `TrainerActions@act` / `Policy@act`; its targets act during `PhysicsStep`. A kinematic body is moved by
`AnimalGaitPlayer` instead.

## Tests and scenes

`AA.2` (zero action stands, limp falls), `AA.3` (8 actions a joint), `AA.4`.
