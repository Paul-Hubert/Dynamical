---
title: "AnimalDrive"
kind: system
generated: tools/gen_reference.py
class: "AnimalDriveSys"
scope: "World"
---
# AnimalDrive
Act phase: turns the policy's action (8 values per joint) into the gains, target orientation and target angular velocity of every joint motor of the ragdoll.
| | |
|---|---|
| Kind | system |
| Class | `AnimalDriveSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:255`](../../../src/logic/animals/animal_agent.h#L255), [`src/logic/animals/animal_agent.cpp:697`](../../../src/logic/animals/animal_agent.cpp#L697), [`src/logic/animals/animal_agent.cpp:395`](../../../src/logic/animals/animal_agent.cpp#L395) |

## Functionality

Runs as `AnimalDrive@act`, once per decision window, after `TrainerActions@act` (or `Policy@act`) has written `AgentIO::action`. Skipped when the bot is not built or is kinematic. It calls `driveAnimalBot(bot, io.action.data())` (src/logic/animals/animal_agent.cpp:395).

For every joint `j` the 8 action values (each clamped to [-1, 1], non-finite read as 0) are: (0) spring gain and (1) damper gain, mapped to `0.02 + 0.98 x (a+1)/2` of the body file's `AnimalJointDrive::stiffness` and `damping` (never zero: Jolt treats a zero-stiffness spring as rigid), applied to both the swing and twist motors together with the torque limit `max_torque`; (2) twist, (3) swing about Y, (4) swing about Z: each mapped piecewise linearly from its lower limit through the standing pose (`drive.stand`) at 0 to its upper limit (`piece`, src/logic/animals/animal_agent.cpp:120), composed by `constraintRotation` into the target orientation in constraint space (`SetTargetOrientationCS`; when Jolt clamps it into the cone, `target_clamps` counts it); (5..7) target angular velocity in constraint space times the body's `max_target_angular_velocity`. A zero action therefore holds the standing pose at about half gains.

Motor state is `PositionAndVelocity`, or `Off` with a small friction torque (0.0005 x max torque) when the bot is `limp` (the standing test). It increments `bot.decisions` and resets `bot.window_ticks`.

Scenes: the dynamic animal worlds only (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`)).

## Lifecycle

### `tick`

`driveAnimalBot` with the current action.

## Expected behaviour

- A zero action holds the standing pose: a body stands 10 s with it and falls limp without motors (AA.2).
- Targets never leave the joint limits except where Jolt clamps the swing cone (`Animal/Target Clamped` stat).
- Does nothing on a kinematic body (demonstrations).

## Ordering

After `TrainerActions@act` / `Policy@act` (the action), before `PhysicsStep`. Phases (logic/systems/system_set.cpp:72): plain fixed systems run every 60 Hz world tick unless the world's `Parked` flag is set; `@act` systems run on the first tick of a decision window (control_hz 30: every second tick) unless parked; `@observe` systems run at the end of every decision window, parked or not.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | reads body, parts, limp; increments `decisions`, `target_clamps`, resets `window_ticks` |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | get | `action` |

## Side effects

- Sets Jolt SwingTwistConstraint motor states, spring settings, torque limits, friction, target orientations and angular velocities.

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
| `player_deer` | world@act |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

