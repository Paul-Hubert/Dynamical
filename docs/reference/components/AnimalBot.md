---
title: "AnimalBot"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/animal_agent.h:108"
registered_as: ""
---
# AnimalBot

The physical animal of a world: its body, params, ranges, ragdoll parts, per-segment state, command, order, episode bookkeeping and recording state.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/animal_agent.h:108`](../../../src/logic/animals/animal_agent.h#L108) |

## Description

A world context variable created by `AnimalFactory` for the single animal of a training / demonstration world; in the sandbox it is a **component** on each `SandboxAnimal` entity (src/logic/sandbox/sandbox.cpp:358), driven by the same free functions (`buildAnimalRagdoll`, `standAnimalBot`, `driveAnimalBot`, `syncAnimalBot`, `rateAnimal`, `observeAnimal`).

Frames: world space, metres, Y up; the animal looks down -Z; the observation uses the trunk's heading frame (`headingFrame(rotation[0])`). Segment 0 is the trunk.

`AnimalParams` (src/logic/animals/animal_agent.h:47, file `resources/agents/params/animal.params.json`, `format_version` 1, `kind` `animal_params`; env params override): `max_frames_60hz` 2000, `root_reward` 0.34, `death_penalty` 0, `life_reward` 0, `reward_factor` 1, `die_on_fall` true, `fall_height` 0.55 (of the standing height), `touch_margin` 0.004 (of the height), `random_yaw` true, `soft_resistance` 3, `soft_lift` 0.25, `over_speed` 0, `head_reward` 0.3, `mode_reward` 0.4.

`WalkCommand` (gait_walk.h:22): `yaw` (rad about +Y, 0 = -Z), `speed` m/s, `turn` rad/m to the left, `wanted_speed`/`wanted_turn` (eased toward at 2/s), `until` (time of the next draw; `+inf` = held by `AnimalBotSteer` or a view), `time`, `target_yaw`/`has_target` (terrain), `run_speed`, `only` (0 any, 1 no run, 2 runs), `kind` (0 stand, 1 walk, 2 run).

`AnimalEpisode` (src/logic/animals/animal_agent.h:93): ticks, fell, cause (1 trunk low, 2 body touch), segment, distance, progress, commanded, mean heading_error, soft_depth, and per command kind seconds / distance / progress / commanded.

Observation: `frame_size = 7 + 9 x segments`, stacked twice; actions `8 x joints`. Modes `AnimalMode` Move, Feed, Attack, Mate, Rest; head limits yaw ±1 rad, pitch -1.1..+0.5 rad.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `body` | `std::shared_ptr<const AnimalBody>` | null | the body file (segments, joints, drives, legs, sizes, walk/run speeds) |
| `base_params` | `std::shared_ptr<const AnimalParams>` | null | the params file |
| `params` | `AnimalParams` |  | base params with the world's environment parameters over them |
| `ranges` | `GaitRanges` |  | the commands' (and demonstration styles') ranges |
| `ranges_hash` | `std::string` |  | SHA-256 of the ranges file |
| `spawn` | `AnimalSpawn` |  | copy of the spawn |
| `kinematic, recording, draw, view, view_truncate` | `bool` | false | from the spawn |
| `built` | `bool` | false | the ragdoll exists |
| `immortal` | `bool` | false | standing test: no end by falling |
| `limp` | `bool` | false | standing test: motors off |
| `parts` | `RagdollParts` |  | Jolt body ids and SwingTwist constraints |
| `position, linear, angular` | `std::vector<glm::vec3>` |  | per segment: world position (m), Jolt linear (m/s) and angular (rad/s) velocity |
| `rotation` | `std::vector<glm::quat>` |  | per segment world rotation |
| `origin_previous, origin_velocity` | `std::vector<glm::vec3>` |  | finite differences of the segments' origins (m/s) |
| `history_valid` | `bool` | false | the previous origins are usable (false after a teleport) |
| `command` | `WalkCommand` |  | the walk command (see description) |
| `snapshot_trunk, snapshot_direction, snapshot_speed` | `glm::vec3, glm::vec3, float` | 0, (0,0,-1), 0 | the trunk position and command at the last observation: the window's reward is measured against them |
| `orders` | `bool` | false | the animal takes modes and head offsets |
| `mode` | `int` | 0 | AnimalMode asked |
| `head` | `glm::vec2` | 0 | yaw left and pitch up asked of the head, radians from standing |
| `order_until` | `float` | 0 | command time at which the next order is drawn |
| `snapshot_mode, snapshot_head` | `int, glm::vec2` | 0 | order at the last observation |
| `head_segment` | `int` | 0 | the head's segment |
| `muzzle` | `glm::vec3` | 0 | front of the head, in the head segment's frame |
| `head_stand` | `glm::vec3` | (1,0,0) | head direction standing, in the trunk's heading frame |
| `muzzle_stand` | `float` | 1 | m: muzzle height standing |
| `neck` | `std::vector<char>` |  | per segment: head and neck chain to the shoulders |
| `neck_may_touch` | `bool` | false | with orders the neck/head may touch the ground without a fall |
| `frame_size` | `int` | 0 | 7 + 9 x segments |
| `previous_frame` | `std::vector<float>` |  | last observation frame (the stack) |
| `tick, decisions, window_ticks` | `int` | 0 | physics ticks of the episode, decisions, ticks in the current window |
| `killed, truncated, pending_reset, fresh` | `bool` | false | episode end flags; `fresh` = first observe after a reset |
| `fall_cause, fall_segment` | `int` | 0, -1 | how and by which segment it fell |
| `cumulative_reward` | `double` | 0 | sum of rewards this episode |
| `target_clamps` | `uint64_t` | 0 | drive targets Jolt clamped into the cone (cumulative) |
| `soft_depth` | `float` | 0 | m: this episode's soft layer depth |
| `demo_restart` | `bool` | true | the gait player starts a new walk at its next tick |
| `warm_left, recorded` | `int` | 0 | warm-up ticks left; decisions recorded of this walk |
| `walks` | `uint64_t` | 0 | walks started by the gait player |
| `ground` | `std::shared_ptr<GroundField>` | null | the world's ground field (null: flat y = 0) |
| `routes` | `std::optional<WalkRoutes>` |  | slope bands for starts and headings (terrain worlds) |
| `origin` | `glm::vec3` | 0 | this episode's spawn point |
| `route_lost` | `bool` | false | no heading found in the slope band: truncates |
| `episode` | `AnimalEpisode` |  | the episode in progress |
| `episodes` | `std::vector<AnimalEpisode>` |  | finished episodes kept in eval (`view_truncate`) |

## Lifecycle

Emplaced by `AnimalFactory::init` (world context); its ragdoll destroyed in `AnimalFactory::finish`. Reset per episode by `resetAnimalBot` (from `AnimalRewards@observe`). In the sandbox, emplaced per animal entity by the sandbox systems and destroyed with it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalChecks](../systems/AnimalChecks.md), [AnimalSoftGround](../systems/AnimalSoftGround.md), [SandboxWatch](../systems/SandboxWatch.md) |
| **W** write | [AnimalFactory](../systems/AnimalFactory.md) |
| **RW** readwrite | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalBotSteer](../systems/AnimalBotSteer.md), [AnimalDrive](../systems/AnimalDrive.md), [AnimalEpisode](../systems/AnimalEpisode.md), [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md), [AnimalObservation](../systems/AnimalObservation.md), [AnimalRewards](../systems/AnimalRewards.md), [AnimalSync](../systems/AnimalSync.md), [AnimalTask](../systems/AnimalTask.md), [AnimalTermination](../systems/AnimalTermination.md), [Sandbox](../systems/Sandbox.md), [SandboxLife](../systems/SandboxLife.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **RW** | find | World context: `built`, `body`, segment `position`/`rotation`, `origin_velocity`, `tick`, `decisions`, `params.fall_height`, `cumulative_reward`, `groundUnder`, `trunkHeight`; `command` (WalkCommand) written by the orders. |
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **RW** | find | in each world's registry: reads segments, body, ranges; writes `command.wanted_speed`, `wanted_turn`, `until` |
| [AnimalChecks](../systems/AnimalChecks.md) | system | World | **R** | get | segment states, snapshots, command, recorded, warm_left, demo_restart, body, ranges |
| [AnimalDrive](../systems/AnimalDrive.md) | system | World | **RW** | get | reads body, parts, limp; increments `decisions`, `target_clamps`, resets `window_ticks` |
| [AnimalEpisode](../systems/AnimalEpisode.md) | system | World | **RW** | get | reads killed/truncated/recorded; writes `fresh`, `truncated`, `episode`, `episodes`, `pending_reset` |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | emplace | created and filled; reset for the first episode |
| [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) | system | World | **RW** | find, get | command, demo_restart, walks, soft_depth, origin, route_lost, warm_left, recorded, decisions, window_ticks, history_valid; init may set `ground` |
| [AnimalObservation](../systems/AnimalObservation.md) | system | World | **RW** | get | writes snapshots, `previous_frame`, `recorded`; reads state and command |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **RW** | get | reads state, snapshots, order, params; writes `episode`, `cumulative_reward`; reset writes nearly everything |
| [AnimalSoftGround](../systems/AnimalSoftGround.md) | system | World | **R** | get | soft_depth, segment states, params, body, ground |
| [AnimalSync](../systems/AnimalSync.md) | system | World | **RW** | get | position, rotation, linear, angular, origin_previous, origin_velocity, history_valid, tick, window_ticks |
| [AnimalTask](../systems/AnimalTask.md) | system | World | **RW** | get | `command` (time, until, speed, turn, yaw, wanted_*, target), `route_lost`, `mode`, `head`, `order_until`; reads routes, ground, ranges, body |
| [AnimalTermination](../systems/AnimalTermination.md) | system | World | **RW** | get | reads state, params, body, ground; writes `killed`, `fall_cause`, `fall_segment`, `truncated` |
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | view, get, emplace, destroy_entity | ragdoll build / destroy / stand, command, mode, head, drives, limp |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **RW** | view, get | `syncAnimalBot` (segment states, velocities, tick counters); `killed`, `fall_cause`, `fall_segment`; reads mode and body |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | view, get, emplace, destroy_entity | rating, observation, order sensor, snapshots, previous frame, killed; ragdolls destroyed and rebuilt on a RESET |
| [SandboxWatch](../systems/SandboxWatch.md) | system | Host | **R** | view, get | World 0 (component on each animal): `position[0]` (trunk), `body->length`, `body->height`, `body->stand_height`. |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [AnimalChecks](../systems/AnimalChecks.md)

_None._

### [AnimalDrive](../systems/AnimalDrive.md)

- Sets Jolt SwingTwistConstraint motor states, spring settings, torque limits, friction, target orientations and angular velocities.

### [AnimalEpisode](../systems/AnimalEpisode.md)

_None._

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md)

- Reads the species files (`resources/animals/species/<id>.json` / `.bin`) from disk at init.
- Moves Jolt kinematic bodies.
- Logs errors when the walk cannot be set up.
- Consumes `WorldRng`.

### [AnimalObservation](../systems/AnimalObservation.md)

_None._

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [AnimalSoftGround](../systems/AnimalSoftGround.md)

- Adds forces to Jolt bodies.

### [AnimalSync](../systems/AnimalSync.md)

_None._

### [AnimalTask](../systems/AnimalTask.md)

- Consumes the world's `WorldRng` stream.

### [AnimalTermination](../systems/AnimalTermination.md)

_None._

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SandboxWatch](../systems/SandboxWatch.md)

_None._

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/animal_host.cpp:41`](../../../src/train/animal_host.cpp#L41) | **RW** | train host: records replays of segment poses, reads walks/sizes for the checks file, drains `episodes` in eval |
| [`src/train/sandbox_host.cpp:65`](../../../src/train/sandbox_host.cpp#L65) | **R** | sandbox replay: trunk position, heading, mode, head direction of each animal (component) |
| [`src/logic/animals/animal_agent.cpp:1216`](../../../src/logic/animals/animal_agent.cpp#L1216) | **RW** | `animalStandTest`: sets `immortal` and `limp`, reads the state over the run |

