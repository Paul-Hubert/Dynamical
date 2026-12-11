---
title: "SphereAgent"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/sphere_roller.h:30"
registered_as: "SphereAgent"
---
# SphereAgent

The sphere roller agent next to the sphere's Transform and RigidBody: the task settings (scene JSON) and the episode state.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/sphere_roller.h:30`](../../../src/logic/agents/sphere_roller.h#L30) |
| Scene name | `SphereAgent` |

## Description

Settings are read from the scene through `registerComponent("SphereAgent")` (sphere_roller.cpp:343), which validates: `behavior` not empty, `max_decisions` >= 1, 0 <= speed_range.x <= speed_range.y, 0 < goal_interval.x <= goal_interval.y, `reward_scale` > 0; unknown keys are errors (`JsonFields::finish`). The episode state fields are not serialized. Headings are radians, the direction (cos h, 0, sin h).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `behavior` | `std::string` | "SphereRoller" | the trainer's behaviour name |
| `max_torque` | `float` | 20 | N m for an action component of 1 |
| `speed_range` | `glm::vec2` | (0.5, 3) | target speeds drawn, m/s |
| `stop_chance` | `float` | 0.1 | probability of a target speed of 0 |
| `turn_rate` | `float` | 0.7 | rad/s of the target heading toward its goal |
| `acceleration` | `float` | 0.75 | m/s^2 of the target speed toward its goal |
| `goal_interval` | `glm::vec2` | (2, 6) | seconds between goal draws |
| `max_goal_turn` | `float` | 2.1 | rad: a new goal heading within this of the current one |
| `home_radius` | `float` | 30 | m; beyond it from the spawn point new goals point back (+-45 deg); 0 off |
| `bounds` | `float` | 55 | m; \|x\| or \|z\| beyond it ends the episode; 0 off |
| `fall_depth` | `float` | 100 | m below the spawn point that ends the episode |
| `spawn_radius` | `float` | 10 | m around the spawn centre |
| `spawn_spacing` | `float` | 0 | m: world i spawns around (i * spawn_spacing, 0) |
| `stagger` | `bool` | true | a trainer RESET starts at a random decision count |
| `reward_scale` | `float` | 1 | m/s in r = exp(-\|v_xz - v*\| / reward_scale) |
| `probe_distance` | `float` | 1 | m: horizontal distance of the look-ahead normals |
| `max_decisions` | `int` | 600 | episode length in decisions |
| `steered` | `bool` | false | a player sets the goal (`steerSphere`): no goal draws, no time limit |
| `home` | `glm::vec3` | 0 | episode's spawn point |
| `heading` | `float` | 0 | live target heading, rad |
| `speed` | `float` | 0 | live target speed, m/s |
| `goal_heading` | `float` | 0 | rad |
| `goal_speed` | `float` | 0 | m/s |
| `goal_timer` | `float` | 0 | seconds to the next goal draw |
| `decision_target` | `glm::vec3` | 0 | target velocity of the last observation, the reward's reference |
| `decision_heading` | `float` | 0 | its heading: the frame of the action's torque |
| `has_decision` | `bool` | false | an observation of this episode went out |
| `torque` | `glm::vec3` | 0 | world torque held over the window, N m |
| `reward_sum` | `double` | 0 | per-tick rewards over the window |
| `error_sum` | `double` | 0 | per-tick horizontal speed errors, m/s |
| `reward_ticks` | `int` | 0 | ticks summed |
| `decisions` | `int` | 0 | in this episode |
| `ended` | `bool` | false | episode ended (time or bounds) |
| `out_of_bounds` | `bool` | false | ended by bounds or fall |
| `pending_reset` | `bool` | false | terminal observation sent: new episode at the next window |

## Lifecycle

Created from the scene entity (`common/sphere_world.json`, `sphere_world_hills.json`); state reset by `resetSphereEpisode`. One per world.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SphereView](../systems/SphereView.md) |
| **RW** readwrite | [DesktopRoller](../systems/DesktopRoller.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [SphereTask](../systems/SphereTask.md), [VRRoller](../systems/VRRoller.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **RW** | view, get | World: `goal_speed`, `goal_heading` via `steerSphere`. |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | view, get | torque, decision_heading, has_decision, pending_reset; all episode state on reset |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | view, get | decisions, ended, pending_reset, sums, decision target |
| [SphereTask](../systems/SphereTask.md) | system | World | **RW** | view, get | reward sums, heading, speed, goal, ended, out_of_bounds |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | view, get | World registry: `targetVelocity()`, `heading`, `speed`, `decisions`, `max_decisions`, `steered`. |
| [VRRoller](../systems/VRRoller.md) | system | Host | **RW** | view, get | World: `goal_speed` and `goal_heading` written by `steerSphere`. |

## Side effects of those systems

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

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

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/sphere_view.cpp:83`](../../../src/view/sphere_view.cpp#L83) | **R** | viewer overlay: target and state of the sphere |
| [`src/view/roller_player.cpp:113`](../../../src/view/roller_player.cpp#L113) | **W** | `steerSphere` from the player's command (VR lean or desktop) |

