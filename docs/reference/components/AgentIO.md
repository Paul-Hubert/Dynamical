---
title: "AgentIO"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/agent_io.h:46"
registered_as: ""
---
# AgentIO

An agent as the training host sees it: behaviour, observation/action sizes, the action written by the host, and the observation, reward, done flags and stats written by the world.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/agent_io.h:46`](../../../src/logic/agents/agent_io.h#L46) |

## Description

Either the one agent of a world (a **context variable**: sphere_roll, the HumanBot walker, the animal walker; it asks for a decision every window) or a **component** (every entity holding one is an agent: pursuit, the sandbox's animals). The host writes `action` / `discrete` and `reset_requested` between decision windows and reads the rest after the Observe phase (docs/action-agents.md, several agents in a world). `configure(behavior, observations, actions)` sets the sizes and the sensor name `VectorSensor_size<N>`; `addBranch` adds a discrete branch; `addVector` / `addBuffer` add `AgentSensor`s (a further vector, or a buffer of up to `rows` rows of `size` floats with `count` filled, `clear()` / `add()`). `AgentStat` is `{key, value, aggregation}` with aggregation 0 average, 1 most recent, 2 sum, 3 histogram. `agentIO(reg)` (agent_io.h:101) finds or emplaces the context variable.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `behavior` | `std::string` | "" | ML-Agents behaviour name (HumanBot: params `behavior`, default HeidelBotBehavior) |
| `observation_size` | `int` | 0 | floats of the vector observation (HumanBot: 276) |
| `action_size` | `int` | 0 | continuous actions (HumanBot: 120) |
| `sensor_name` | `std::string` | "" | name of the vector sensor (HumanBot: StackingSensor_size2_VectorSensor_size138) |
| `branches` | `std::vector<int>` | {} | sizes of the discrete action branches |
| `action` | `std::vector<float>` | zeros | host -> world: the decision for the coming window |
| `discrete` | `std::vector<int>` | zeros | host -> world: one choice per branch |
| `reset_requested` | `bool` | false | host -> world: start a new episode at the next Observe phase (RESET) |
| `observation` | `std::vector<float>` | zeros | world -> host, written by the Observe phase |
| `sensors` | `std::vector<AgentSensor>` | {} | further observations, sent after the vector one in this order |
| `reward` | `float` | 0 | over the window that just ended (since its last decision for a component) |
| `done` | `bool` | false | the episode ended with this observation |
| `truncated` | `bool` | false | ... by a limit (time, bounds, route lost), not a terminal state |
| `recordable` | `bool` | true | false: this observation belongs to no episode (a demo's warm-up); recorders skip it |
| `stats` | `std::vector<AgentStat>` | {} | this window's stats, averaged over the agents by the host |
| `requested` | `bool` | false | components only: the agent asks for a decision with this observation; cleared by the host |
| `id` | `int` | -1 | components only: given by the host, unique in the run, kept over episodes |

## Lifecycle

Context form: created in preinit by the agent's factory (`AgentFactory`, `SphereControl`, `AnimalFactory`), configured in init, lives with the world. Component form: emplaced on each agent entity by the systems that create agents (pursuit, sandbox), destroyed with the entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalDrive](../systems/AnimalDrive.md), [DriveTargets](../systems/DriveTargets.md), [ModelWatcher](../systems/ModelWatcher.md), [SphereView](../systems/SphereView.md), [WalkerView](../systems/WalkerView.md) |
| **W** write | [AnimalEpisode](../systems/AnimalEpisode.md) |
| **RW** readwrite | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalObservation](../systems/AnimalObservation.md), [AnimalRewards](../systems/AnimalRewards.md), [Episode](../systems/Episode.md), [GaitRoutes](../systems/GaitRoutes.md), [Observation](../systems/Observation.md), [Policies](../systems/Policies.md), [Policy](../systems/Policy.md), [Pursuit](../systems/Pursuit.md), [PursuitObserve](../systems/PursuitObserve.md), [Rewards](../systems/Rewards.md), [Sandbox](../systems/Sandbox.md), [SandboxHeuristic](../systems/SandboxHeuristic.md), [SandboxObserve](../systems/SandboxObserve.md), [SphereControl](../systems/SphereControl.md), [SphereHeuristic](../systems/SphereHeuristic.md), [SphereObserve](../systems/SphereObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **RW** | find, emplace | created in preinit; `configure(behavior, 276, 120)`, sensor name; cleared by the reset; `agentIO(reg)`: action zeroed, reward/done/truncated cleared, stats cleared then the previous episode's DeVita/* stats published |
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **R** | get | World context of the viewed world: `reward`. |
| [AnimalDrive](../systems/AnimalDrive.md) | system | World | **R** | find, emplace | `action` |
| [AnimalEpisode](../systems/AnimalEpisode.md) | system | World | **W** | find, emplace | `done`, `truncated` |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **RW** | find, emplace | emplaced in preinit; `configure`, `sensor_name`, `sensors` (`nogail_order`), action/reward/done/stats cleared by the reset |
| [AnimalObservation](../systems/AnimalObservation.md) | system | World | **RW** | find, emplace | writes `observation`, `sensors[0].data`, `recordable`; reads `sensors` |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **RW** | find, emplace | `reset_requested` read and cleared; `reward`, `stats` written; reset clears action/done/truncated |
| [DriveTargets](../systems/DriveTargets.md) | system | World | **R** | find, emplace | `action` (120 floats) |
| [Episode](../systems/Episode.md) | system | World | **RW** | find, emplace | writes `done`, `truncated` |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | find, emplace | `recordable`, `done`, `truncated` |
| [ModelWatcher](../systems/ModelWatcher.md) | system | Host | **R** | find | world: the layout of the first world of a feed |
| [Observation](../systems/Observation.md) | system | World | **RW** | find, emplace | writes `observation` |
| [Policies](../systems/Policies.md) | system | World | **RW** | view | observation and sensors in; action, discrete out; requested and stats cleared |
| [Policy](../systems/Policy.md) | system | World | **RW** | find | observation and sensors in, action and discrete out |
| [Pursuit](../systems/Pursuit.md) | system | World | **RW** | view, get, emplace, create_entity, destroy_entity | component agent of each dot: reads `action` and `discrete`; on a chaser restart clears `done`, `truncated`, `reward`, `action`, `discrete`; configured on spawn (behaviour, branch, `Others` buffer) |
| [PursuitObserve](../systems/PursuitObserve.md) | system | World | **RW** | view, get, emplace, create_entity, destroy_entity | writes observation, `Others` sensor, reward, done, truncated, stats, requested |
| [Rewards](../systems/Rewards.md) | system | World | **RW** | find, emplace | `reset_requested` (cleared), `action` (read for stats), `reward`, `stats`; `agentIO(reg)`: action zeroed, reward/done/truncated cleared, stats cleared then the previous episode's DeVita/* stats published |
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | view, get, try_get, emplace, remove, destroy_entity | walker agent on the animal (emplaced, removed at death, action read for drives, done/action cleared on re-stand); mind agent on the mind entity (configured, action read for orders, answered by the heuristic) |
| [SandboxHeuristic](../systems/SandboxHeuristic.md) | system | World | **RW** | view | observation in; action, discrete out; requested and stats cleared |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | get, try_get, emplace, destroy_entity | mind and walker: reward, done, truncated, stats, observation, sensors, requested |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | find, emplace | the world's one agent (context variable, `agentIO(reg)`) |
| [SphereHeuristic](../systems/SphereHeuristic.md) | system | World | **RW** | find | reads observation, writes action |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | find, emplace | the world's one agent (context variable, `agentIO(reg)`) |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | find | World context: `reward`. |
| [WalkerView](../systems/WalkerView.md) | system | Host | **R** | get | World context: `reward`. |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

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

### [AnimalObservation](../systems/AnimalObservation.md)

_None._

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [DriveTargets](../systems/DriveTargets.md)

- Writes Jolt SwingTwistConstraint motor settings and targets.

### [Episode](../systems/Episode.md)

- Parks the world.

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

### [ModelWatcher](../systems/ModelWatcher.md)

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

### [Observation](../systems/Observation.md)

_None._

### [Policies](../systems/Policies.md)

- Reads ONNX files and directory listings
- Creates ONNX Runtime sessions in a process-wide cache (global state)
- Logs loads and errors

### [Policy](../systems/Policy.md)

- ONNX Runtime inference on the CPU
- Logs an error when the agent policy does not fit

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [PursuitObserve](../systems/PursuitObserve.md)

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxHeuristic](../systems/SandboxHeuristic.md)

_None._

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereHeuristic](../systems/SphereHeuristic.md)

_None._

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [WalkerView](../systems/WalkerView.md)

- ImGui window `Walker`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/worlds_env.cpp:71`](../../../src/train/worlds_env.cpp#L71) | **RW** | WorldsEnvironment: gathers agents by behaviour, writes actions / reset_requested, reads observations, rewards, done, stats; clears `requested` |
| [`src/train/train_host.cpp:130`](../../../src/train/train_host.cpp#L130) | **RW** | train / eval / demo hosts: actions, reset, done, stats |
| [`src/onnx/policy_systems.cpp:22`](../../../src/onnx/policy_systems.cpp#L22) | **RW** | policy inference writes `action` from `observation` |
| [`src/onnx/agent_policy.cpp:245`](../../../src/onnx/agent_policy.cpp#L245) | **RW** | per-entity agents (component form) |

