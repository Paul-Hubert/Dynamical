# AnimalDrive

`AnimalDriveSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Act phase of the physical animal: turns the window's action into the drives of the ragdoll's joints. Eight values a joint, each clamped to [-1, 1] (non-finite values count as 0): spring gain, damper gain, target twist, target swing about y, target swing about z, and three target angular velocities. A zero action holds the standing pose at half gains.

## Behaviour

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built or is kinematic. Otherwise `driveAnimalBot(bot, io.action)`, for each joint of the body:
1. Gains `0.02 + 0.98 x (a + 1) / 2` of the body file's stiffness and damping, on both the swing and twist motors; torque limit = the drive's `max_torque`.
2. Motor state `PositionAndVelocity`, or `Off` when the bot is `limp` (the standing test), with a small friction torque then; set only when it changes.
3. Target orientation: each angle runs piecewise linearly from its lower limit (a = -1) through the standing pose (a = 0) to its upper limit (a = 1). When Jolt clamps the target, `target_clamps` is counted.
4. Target angular velocity = the three values x `max_target_angular_velocity`.

Then `decisions++` and `window_ticks = 0`.

## Parameters
None.

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | body drives; decisions, window_ticks, target_clamps |
| [AgentIO](../components/AgentIO.md) | create, read | tick | the action (`agentIO()` emplaces it if missing) |

## Side effects
- Changes Jolt `SwingTwistConstraint` motor settings, states, friction and targets.

## Order and dependencies
`@act` phase: on the first tick of each decision window, after `TrainerActions@act` (or `Policy@act`) has written the action, before `PhysicsStep`. Templates `animal_world`, `animal_orders_world`, `animal_terrain_world` (not the demo templates: their body is kinematic).

## Tests
`AA.2` (zero action stands, limp falls), `AA.4` (deterministic training world), `AA.5` in `tests/unit/animal_agents.cpp`.
