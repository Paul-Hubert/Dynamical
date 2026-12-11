---
title: "Sandbox"
kind: context
generated: tools/gen_reference.py
header: "src/logic/sandbox/sandbox.h:189"
registered_as: ""
---
# Sandbox

World context variable of the sandbox: rules of life, species, grass, the group map and world counters.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/sandbox/sandbox.h:189`](../../../src/logic/sandbox/sandbox.h#L189) |

## Description

`LifeParams` (life.h:78) hold arena (half side, m, default 100), life_scale, walker_share, reward_scale (environment parameters lifeScale, walkerShare, rewardScale), mind_every (6 windows), interests (16 rows), wound_threshold (0.01 m/s), kill_impulse (0.25 m/s), weak (0.5), walker_episode (33.3 s), `GrassParams` and the `SpeciesLife` blocks (life.h:21: id, predator, start/min/max, durations starve, feed, adult, gestation, old, heal, mate_time, rot; work, rest_drain, rest_heal, top_speed, turn_radius, feed_speed, graze, carcass_reach, mate_energy, mate_reach, birth_cost, newborn_energy, young_scale, meat, bite, fall_damage, stun, fov, sight, hearing, weapon). Each `SandboxSpecies` (sandbox.h:75) holds its life block, bodies per growth stage with their ages and scales, walker params, gait ranges, `RewardProgram`, behaviour names, weapon segment and counters (born, spawned, starved, killed, aged, kills, falls, lives, lifetime, work, moved, ticks, alive).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `params` | `LifeParams` | - | in force: `base` with the environment parameters applied every window |
| `base` | `LifeParams` | - | as the file (and scene overrides) have them |
| `species` | `std::vector<SandboxSpecies>` | - | in life-file order; `SandboxAnimal::species` indexes it |
| `grass` | `GrassField` | - | grid of grass heights over the arena, eaten and regrowing |
| `by_group` | `std::unordered_map<uint32_t, entt::entity>` | {} | ragdoll collision group -> animal entity (contact attribution) |
| `next_group` | `uint32_t` | 1 | next ragdoll group |
| `windows` | `uint64_t` | 0 | observe phases since the start |
| `seconds` | `double` | 0 | simulated seconds (reset on RESET) |
| `puppet` | `bool` | false | kinematic check world |
| `heuristic` | `bool` | false | scripted minds answer the unanswered |
| `draw` | `bool` | false | shapes for WorldView |
| `rewards_dir` | `std::string` | "" | folder of the reward files |
| `contacts` | `uint64_t` | 0 | contact events between two animals so far |
| `blows` | `uint64_t` | 0 | those that wounded |

## Lifecycle

Emplaced and filled by `Sandbox` preinit; grass created at init and again on each trainer RESET; lives as long as the world.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SandboxHeuristic](../systems/SandboxHeuristic.md), [SandboxWatch](../systems/SandboxWatch.md) |
| **RW** readwrite | [Sandbox](../systems/Sandbox.md), [SandboxLife](../systems/SandboxLife.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | emplace, get, find | params, species, grass, by_group, counters |
| [SandboxHeuristic](../systems/SandboxHeuristic.md) | system | World | **R** | get | species life params |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **RW** | get | seconds, grass (eaten, grown), species counters, contacts, blows, by_group |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | get | windows, grass, species, params; populate on RESET |
| [SandboxWatch](../systems/SandboxWatch.md) | system | Host | **R** | find, get | World 0 context: `species[i].life.id`, `life.predator`. |

## Side effects of those systems

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxHeuristic](../systems/SandboxHeuristic.md)

_None._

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
| [`src/train/sandbox_host.cpp:22`](../../../src/train/sandbox_host.cpp#L22) | **R** | mode=eval summary, replay and series; `sandboxWorlds()` detects sandbox scenes |
| [`src/view/sandbox_watch.cpp:29`](../../../src/view/sandbox_watch.cpp#L29) | **R** | viewer: follows an animal |

