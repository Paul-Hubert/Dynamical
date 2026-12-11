---
title: "AnimalRewards"
kind: system
generated: tools/gen_reference.py
class: "AnimalRewardsSys"
scope: "World"
---
# AnimalRewards
Observe phase: resets the episode when asked, otherwise rates the decision window (progress along the command, with orders the head and mode rewards), writes the reward and the training statistics.
| | |
|---|---|
| Kind | system |
| Class | `AnimalRewardsSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:285`](../../../src/logic/animals/animal_agent.h#L285), [`src/logic/animals/animal_agent.cpp:776`](../../../src/logic/animals/animal_agent.cpp#L776), [`src/logic/animals/animal_agent.cpp:191`](../../../src/logic/animals/animal_agent.cpp#L191) |

## Functionality

Runs as `AnimalRewards@observe` at the end of each decision window. If the trainer requested a reset (`AgentIO::reset_requested`) or the last window ended the episode (`pending_reset`, set by `AnimalEpisode`), it clears the request, calls `resetAnimalBot` (new episode: see `AnimalFactory`) and returns.

Otherwise `rateAnimal` (src/logic/animals/animal_agent.cpp:191) rates the window (`window = max(window_ticks,1) x dt`): the trunk's velocity since the snapshot taken at the start of the window, `along` = its component along the snapshot command direction, and `root = min(along, commanded speed) x root_reward`; with orders, going over the speed costs as much; the root reward is divided by `max(commanded speed, 0.25 x walk speed)` when there is a speed (or orders). With `over_speed` > 0 (the `animal_gaits` params) any horizontal speed over the command costs `over_speed` times as much, and a negative result is bounded by `-life_reward x tanh` so a fall is never cheaper. The heading error is the angle between the trunk's heading and the commanded direction; the muzzle height over the ground is measured. With orders: `head = head_reward x exp(-err^2 / (2 x 0.35^2))` for the angle between the head direction and the asked one; `mode = mode_reward x` Feed: how far the muzzle came down to the ground; Attack: head-origin velocity along the head direction over 2 walk speeds; Mate: `exp(-|v| / 0.3 v0)`; Rest: `exp(-(|v| + mean segment speed) / 0.5 v0)`; Move: 0.

The reward is `life_reward + root + head + mode`; on a death it is replaced by `death_penalty` (0 by default). It is written as `io.reward = reward x reward_factor` and summed into `cumulative_reward`. Statistics (`io.stats`, cleared each window, aggregation 3 = histogram): `Root/Root Speed`, `Root/Root Damper Reward`, `Root/Root Horizontal Velocity`, `Animal/Speed Ratio`, `Animal/Commanded Speed`, `Animal/Heading Error` (deg), `Animal/Trunk Height`, `Animal/Target Clamped`, `Animal/Soft Depth`, `Order/*` (head reward and error, reward per mode, feed muzzle height), `Death/Alive`, per command kind `Gait/Idle|Walk|Run Speed` and ratios (when ranges stand or run), and at the end of an episode `Death/Death Frames`, `Animal/Fall Trunk Low`, `Animal/Fall Body Touch`, `Win/Won`, `Death/Dead`, `Animal/Episode Speed Ratio`, `Terrain/Route Lost`. It accumulates the `AnimalEpisode` record (distance, progress, commanded, heading error, per-kind seconds/distance/progress/commanded).

Scenes: every animal world (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`); `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`)): for the demonstrations the reward of the recorded walk is computed the same way.

## Lifecycle

### `tick`

Reset when requested / pending, else rate the window and publish reward and stats.

## Expected behaviour

- Following the command exactly earns `root_reward` per decision (0.34); a death step earns `death_penalty` only.
- On a recorded walk the speed the reward measures is the commanded one (AA.6); a command to stand is lost by moving (AA.11, with `over_speed`).
- The reset happens on the observe tick after the one that set `done`, so the trainer sees the terminal observation first.

## Ordering

First of the observe systems: before `AnimalObservation@observe` (which overwrites the snapshot the rating needs) and `AnimalEpisode@observe` (which sets `pending_reset` for the next window). Phases (logic/systems/system_set.cpp:72): plain fixed systems run every 60 Hz world tick unless the world's `Parked` flag is set; `@act` systems run on the first tick of a decision window (control_hz 30: every second tick) unless parked; `@observe` systems run at the end of every decision window, parked or not.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | reads state, snapshots, order, params; writes `episode`, `cumulative_reward`; reset writes nearly everything |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | get, emplace | `reset_requested` read and cleared; `reward`, `stats` written; reset clears action/done/truncated |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for the window length and episode length |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | through `resetAnimalBot` |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | through `resetAnimalBot` (`applyEnvParams`) |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get | through `resetAnimalBot` → `standAnimalBot`: bodies teleported, constraint warm starts reset |
| [`Parked`](../components/Parked.md) | **W** (write) | find | cleared by the reset |

## Side effects

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world@observe |
| `animal_demo_terrain` | world@observe |
| `animal_demo_view` | world@observe |
| `animal_eval` | world@observe |
| `animal_orders_eval` | world@observe |
| `animal_orders_train` | world@observe |
| `animal_stand` | world@observe |
| `animal_terrain_eval` | world@observe |
| `animal_terrain_train` | world@observe |
| `animal_terrain_view` | world@observe |
| `animal_train` | world@observe |
| `animal_view` | world@observe |
| `player_deer` | world@observe |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)
- [docs/action-agents.md](../../../docs/action-agents.md)

