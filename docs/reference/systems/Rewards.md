---
title: "Rewards"
kind: system
generated: tools/gen_reference.py
class: "RewardsSys"
scope: "World"
---
# Rewards

Observe phase: performs a pending or requested episode reset, else computes the window's reward (root speed, life/dying, win/death, energy) and the trainer's stats.

| | |
|---|---|
| Kind | system |
| Class | `RewardsSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:355`](../../../src/logic/agents/humanbot.h#L355), [`src/logic/agents/humanbot.cpp:701`](../../../src/logic/agents/humanbot.cpp#L701), [`src/logic/agents/humanbot.cpp:317`](../../../src/logic/agents/humanbot.cpp#L317), [`src/logic/agents/humanbot_energy.cpp:178`](../../../src/logic/agents/humanbot_energy.cpp#L178) |

## Functionality

Runs as `Rewards@observe` (every decision window, even while parked), first of the three observe systems.

**Reset.** When `AgentIO::reset_requested` (the host's RESET) or `bot.pending_reset` (set by Episode after `done`) it clears the request and calls `resetHumanBot` (humanbot.cpp:317) and returns. The reset: applies the env params over the params file (`applyEnvParams`); in view mode disables randomisation and uses `view_speed`; draws the speed (continuous range or the `speeds` list), lets an env `targetSpeed` override it. For a non-recording bot it rewrites mass properties when `totalMass` changed; on a terrain draws a spawn point and first direction with `drawStart` (walk_routes.cpp:100); puts the state at the spawn pose; places the target; tilts the flat ground (`applySlope`, humanbot_energy.cpp:178: env `slopeAngle`, `slopeRandom`, `slopeIncludeLevel`, `slopeSign` choose +/-/0 degrees, every `Ground` box is rotated about its top face and lowered by `slopeFootReach * tan + slopeLiftMargin`; with `slopeCompensateSpeed` the speed is multiplied by cos(slope)); with randomisation a random yaw (random_target) and, with chance `random_init_chance`, a random orientation dropped from 2 m at -4 m/s; on a terrain without randomisation the walker faces the first direction and is lowered onto the ground until its lowest sole corner touches (+2 mm). Every body is teleported (`SetPositionRotationAndVelocity`), its max angular velocity set, constraint warm starts reset, state re-read and anchor history reset. Then the stack's older frame is zeroed, the decision snapshot refreshed, every counter and flag reset (`fresh` = true), energy window books cleared, AgentIO action/reward/done/stats cleared, and the previous episode's DeVita stats published (`DeVita/NegPos ratio`, `Pos/Neg Work per Stance`, `Accepted Stances`, when >= 4 stances) and added to the run totals; eval legs restarted; the world un-parked.

**Reward.** Over the window (`window_ticks * dt`): root velocity = spine displacement since the snapshot / window; root speed = its projection on the snapshot's target velocity direction; `root = min(root_speed, target_speed) * root_reward / target_speed`. Reward = `dying_reward` when dying, else `life_reward + root`. `win_reward` is added on a truncation. The energy term (when `energy_weight > 0` or there was motor work): positive and negative motor power from the Energy books (`window_pos/T`, `window_neg/T`) times their multipliers plus `torque_rate_weight * torque variation / T`; the speed toward the target is low-pass filtered (`energy_tau`); cost of transport = power / clamp(speed, floor, target speed); reward += `energy_weight * exp(-CoT / energy_scale) * gate`, where gate is a Gaussian of the speed error of width `energy_speed_edge`. A kill replaces the whole reward with `death_penalty`. `io.reward = reward * reward_factor`, added to `cumulative_reward`; the window's energy books are cleared.

**Stats.** `io.stats` is cleared and refilled with Unity's names: Head/*, Root/*, Death/*, Win/*, Environment/*, Collision/* (zeros), per joint Bot Joint/* (dynamic bots: spring/damper factors and gains, action magnitude, target and realised angular velocity), Terrain/Slope Along / Across (degrees, on a terrain), Terrain/Route Lost and Spawn Draws at an episode end, EnergyProvider/*, Energy/Closure Residual. Aggregations: 0 average, 3 histogram. Running maxima (`head_max_*`, `root_max_*`) are kept in the HumanBot across episodes.

## Lifecycle

### `tick`

Reset when requested/pending; else reward and stats for the window.

## Expected behaviour

- The tick right after Episode sets `done` performs the reset; that window's reward is not computed.
- A killed episode's last reward equals `death_penalty * reward_factor` (0 by default).
- Rewards are only meaningful when `snapshot` was set by Observation at the previous window.

## Ordering

Observe phase, before `Observation@observe` (which overwrites the snapshot the reward is measured against) and `Episode@observe`. After `Termination` and `DeVitaStepStat`. Templates `humanbot_world`, `humanbot_terrain_world`, `rig_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Ground`](../components/Ground.md) | **R** (read) | view | through `resetHumanBot` -> `applySlope` (humanbot_energy.cpp:178): `created()`, `body`, `top_y`, `size` of every flat ground box; the box's Jolt body (not the component) is tilted and lowered for the episode's slope |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | everything the reset rewrites; snapshot, books, energy speed, running maxima, cumulative reward |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | `reset_requested` (cleared), `action` (read for stats), `reward`, `stats`; `agentIO(reg)`: action zeroed, reward/done/truncated cleared, stats cleared then the previous episode's DeVita/* stats published |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for the window length; `dt` for episode and arc lengths |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | env params applied over the params file each episode (`applyEnvParams`, humanbot.cpp:97: rotationSpring, maxTorque, totalMass, pushing, rewards, continuousSpeed, energy*, ...), `targetSpeed` overrides the drawn speed, slope* keys in `applySlope` |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | speed draw, target/yaw draw, random init, slope sign, spawn point and direction draws (`drawStart`, `drawDirection`) |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)`: bodies teleported to the spawn pose (`SetPositionRotationAndVelocity`), mass properties rewritten when `totalMass` changed, max angular velocity set, constraint warm starts reset |
| [`Parked`](../components/Parked.md) | **W** (write) | find | set to false: the world runs again |

## Side effects

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world@observe |
| `devita_view` | world@observe |
| `rig_anim` | world@observe |
| `rig_check` | world@observe |
| `walker_demo` | world@observe |
| `walker_eval` | world@observe |
| `walker_terrain_eval` | world@observe |
| `walker_terrain_train` | world@observe |
| `walker_terrain_view` | world@observe |
| `walker_train` | world@observe |
| `walker_view` | world@observe |

## Tests

- T8.*, S8.1 tests/unit/humanbot.cpp
- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../physical-agents/agent-runtime.md)
- [docs/physical-agents/energy-formulas.md](../../physical-agents/energy-formulas.md)
- [docs/physical-agents/reports/terrain-walker.md](../../physical-agents/reports/terrain-walker.md)

