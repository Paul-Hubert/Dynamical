---
title: "SandboxObserve"
kind: system
generated: tools/gen_reference.py
class: "SandboxObserveSys"
scope: "World"
---
# SandboxObserve

Observe phase of the sandbox: the minds that are due (or whose animal died) get their reward from the objective and the reward file's terms, their end and observation; every walker gets its reward, end and stacked observation.

| | |
|---|---|
| Kind | system |
| Class | `SandboxObserveSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/sandbox/sandbox.h:257`](../../../src/logic/sandbox/sandbox.h#L257), [`src/logic/sandbox/sandbox.cpp:1245`](../../../src/logic/sandbox/sandbox.cpp#L1245) |

## Functionality

Listed as `SandboxObserve@observe` in `common/sandbox_world.json`; runs on the last tick of each window, and alone on a trainer RESET.

On a RESET (`AgentsReset::requested`) the grass field is made again, the world repopulated (every animal and agent replaced) and `seconds` reset. `Sandbox::windows` counts the windows.

For every animal in entity order that is alive or dead but not yet `reported`:

**Mind** (when its entity exists, and it is fresh, due by `(windows + phase) % mind_every == 0`, or the animal died): a fresh mind gets reward 0. Otherwise `sandboxSignals` (sandbox.cpp:398) computes the 40 `SandboxSignal`s over the decision (energy, health, age, flags, energy gained / spent, damage, kills, births, falls, speed in walk speeds, time in each mode, feeding, grass under the muzzle and around, muzzle height, distances to the nearest predator, prey, mate, carcass, herd member and grass, herd count, since fed, dt, conceptions, lived, the closing of those distances, mating progress). The shaped reward is the sum of the species' `RewardProgram` terms, each `expression.eval(signals) x rewardScale x file scale`; the reward is `objective + shaped` (objective: +1 a birth for each parent, -1 an early death). Stats `Rewards/<id>/<term>`, `Objective`, `Shaped`, `Life/<id>/Energy`, `Health`, `Feeding`, `Speed`, `Population`, `Mode/<id>/<mode>`, event sums (`Births`, `Conceptions`, `Kills`, `Falls`, `Damage dealt`, aggregation 2), at death `Lifetime`, `Offspring`, `Return`, `Died *`, `Deaths`, and once a window `Sandbox/Grass standing`, `Sandbox/Life scale`. `done` = died, `truncated` = died of old age; `walker_share x reward` is kept for the walker's next step; the objective is cleared. Then the window counters restart and `observeSandboxMind` (sandbox.cpp:484) writes the 39-float vector (itself, its speed in its heading frame, head offsets, muzzle height, grass under the muzzle, stun, the arena's centre, mode one-hot, grass heights at 8 directions at 3 m and 10 m) and the `Interests` buffer (others within sight, seen inside the field of view around the head's direction or heard within `hearing` when moving; nearest first; kind, sex, size, mate availability, or only a rough direction when heard). `requested = true`.

**Walker** (not in puppet worlds, every window): fresh gets reward 0; otherwise `rateAnimal` over the window gives the root, head and mode rewards; reward = `life_reward + root + head + mode` (`death_penalty` after a fall), times `reward_factor`, plus the mind's share. `done` on a fall, a death, a growth, or `walker_episode` seconds; `truncated` unless a fall or an early death. Histogram stats `Walker/<id>/Root Reward`, `Order Reward`, `Head Error`, `Commanded Speed`, `Speed Ratio`, and `Fell` at an end. A fall or a growth marks the animal `restand` (stood up by `Sandbox` at the next window); a time limit starts a new walker episode in place. Then the snapshot of the command (trunk, direction, speed, mode, head), the observation (previous frame + `observeAnimal` frame, non finite values zeroed) and the order sensor (`observeOrder`); `requested = true`. A puppet only snapshots its trunk and is marked `restand` to grow.

A dead animal is then marked `reported`: its agents sent their terminal step.

## Lifecycle

### `tick`

Reset when requested; mind and walker reward, end and observation per animal.

## Expected behaviour

- A mind sends a terminal step exactly once, in the window its animal died; `truncated` only for old age.
- Walker episodes are cut every `walker_episode` seconds (truncation) without affecting the animal.
- Mind rewards are the objective plus the scaled reward-file terms; with no reward file only the objective.
- Minds ask for a decision every `mind_every` windows (phase per mind), walkers every window.

## Ordering

Observe phase, after `SandboxLife`. The host reads the AgentIOs after it; `Sandbox` acts on `reported`, `restand`, `grow` at the next window start.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SandboxAnimal`](../components/SandboxAnimal.md) | **RW** (readwrite) | view, get, create_entity, emplace, destroy_entity | window counters, objective, share, nearest distances, walker episode flags, reported, restand; every animal destroyed and spawned again by `populate` on a RESET |
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | view, get, emplace, destroy_entity | rating, observation, order sensor, snapshots, previous frame, killed; ragdolls destroyed and rebuilt on a RESET |
| [`SandboxMind`](../components/SandboxMind.md) | **RW** (readwrite) | get, create_entity, emplace, destroy_entity | fresh, phase; mind entities replaced on a RESET |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | get, try_get, emplace, destroy_entity | mind and walker: reward, done, truncated, stats, observation, sensors, requested |
| [`SandboxShape`](../components/SandboxShape.md) | **RW** (readwrite) | view, create_entity, emplace, destroy_entity | through populate on a RESET (draw) |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |
| [`WorldShape`](../components/WorldShape.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |
| [`ModelRef`](../components/ModelRef.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sandbox`](../components/Sandbox.md) | **RW** (readwrite) | get | windows, grass, species, params; populate on RESET |
| [`AgentsReset`](../components/AgentsReset.md) | **RW** (readwrite) | find | the trainer's RESET |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | window length, walker episode ticks |
| [`WorldInfo`](../components/WorldInfo.md) | **R** (read) | find, get | grass seed on RESET |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | through populate on RESET |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | through spawn on RESET |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | ragdolls rebuilt on RESET |

## Side effects

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

## Scenes

| Scene | Lane |
|---|---|
| `sandbox_eval` | world@observe |
| `sandbox_heuristic` | world@observe |
| `sandbox_puppet` | world@observe |
| `sandbox_train` | world@observe |
| `sandbox_view` | world@observe |

## Tests

- SANDBOX.* tests/unit/sandbox.cpp
- LIFE.* tests/unit/sandbox.cpp
- EXPR.* tests/unit/sandbox.cpp

## See also

- [docs/action-agents.md](../../action-agents.md)

