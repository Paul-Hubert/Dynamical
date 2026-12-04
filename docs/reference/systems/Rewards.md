# Rewards

`RewardsSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

First of the HumanBot walker's three Observe phase systems. It starts the next episode when one is due; otherwise it rates the decision window that just ended against the command the last observation carried (the decision snapshot), and writes the trainer's stats.

## Behaviour

Only `tick`, as `Rewards@observe` (the last tick of each window; it also runs while the world is parked). Returns when the walker is not built.

**Reset.** If `AgentIO::reset_requested` (the trainer's RESET) or `HumanBot::pending_reset` (set by `Episode` at the end of the last episode): clears `reset_requested`, calls `resetHumanBot` (see [AgentFactory](AgentFactory.md#behaviour)) and returns. `Observation` then writes the new episode's first observation and `Episode` reports it as not done.

**Reward.** With window = max(`window_ticks`, 1) × dt:
- root velocity = (spine now − snapshot spine) / window; root speed = its component along the snapshot's target velocity direction.
- root = min(root speed, snapshot target speed) × `root_reward`, divided by the target speed when it is positive.
- reward = `dying_reward` when dying, else `life_reward` + root.
- A kill: stats only here; a truncation (win): + `win_reward`.
- Energy reward (when `energy_weight > 0` or the window had joint work): positive and negative joint power from `Energy`'s window books, plus `torque_rate_weight` × torque variation / window; a smoothed speed toward the target (time constant `energy_tau`); cost of transport = power / clamp(smoothed speed, `energy_min_speed_floor`, max(floor, target speed)); r_energy = exp(−err² / (2 `energy_speed_edge`²)) × exp(−cot / `energy_scale`) × `energy_weight`, err = smoothed speed − target speed. Added to the reward. The window books are then zeroed.
- A kill replaces the whole reward with `death_penalty` (0 by default).
- `AgentIO::reward` = reward × `reward_factor`; added to `cumulative_reward`.

**Stats** (`AgentIO::stats` cleared first): `Head/*` (spring error, height, damper speed, max speed/error/height, min height), `Death/*`, `Root/*` (speed, speed error, damper reward, velocities, max speed/error/distance, spring error and reward, damper reward derivative), `Environment/Total Frame Reward` and its dying / alive split, `Collision/*` (always 0), per joint when dynamic `Bot Joint/Spring Factor`, `Damper Factor`, `Spring`, `Damper`, `Angular Velocity Factor` (0), `Target Angular Velocity`, `Joint Angular Velocity`, `Action <joint>` (each also under `<name> <joint>`), on routes `Terrain/Slope Along`, `Terrain/Slope Across` (and at the end `Terrain/Route Lost`, `Terrain/Spawn Draws`), at the end `Win/*` and `Death/*`, and `EnergyProvider/*` (energy reward, positive and negative energy, cost of transport, smoothed speed, torque rate power, torque variation rate) plus `Energy/Closure Residual`. Most use the histogram aggregation (3).

## Parameters

None. From `HumanBot::params`: `root_reward` (0.34), `life_reward`, `dying_reward`, `win_reward`, `death_penalty`, `reward_factor` (1), `energy_weight` (0), `energy_scale` (30000), `energy_speed_edge` (0.15), `energy_min_speed_floor` (0.1), `energy_tau` (0.2), `energy_positive_multiplier`, `energy_negative_multiplier` (1), `torque_rate_weight` (0). `head_spring_reward`, `head_damper_reward` and `collision_penalty` are read but give 0.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Ground](../components/Ground.md) | read | tick | only on a reset: `applySlope` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | state, snapshot, books, params; normaliser maxima, `energy_speed`, `cumulative_reward`; reset |
| [AgentIO](../components/AgentIO.md) | readwrite | tick | `reset_requested` cleared, `action` read for stats, `reward` and `stats` written |
| [WorldClock](../components/WorldClock.md) | read | tick | window length |
| [AgentEnvParams](../components/AgentEnvParams.md) | read | tick | on a reset |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | on a reset |
| [Parked](../components/Parked.md) | write | tick | on a reset: set false |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | on a reset: bodies teleported, masses set, warm starts reset |

## Side effects

On a reset, everything `resetHumanBot` does: Jolt bodies teleported, ground box tilted, random draws. Ground field look-ups for heights and the terrain slope stats.

## Order and dependencies

After `Termination`, `Energy` and `DeVitaStepStat` (it reads their flags and books), before `Observation@observe` (which overwrites the snapshot it rates against) and `Episode@observe`. Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world`.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) T8.8 (zero target speed: no NaN, root reward 0), S8.1/S8.2 (root rewards against Unity), S4.3, the torque-rate test; [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S7.5.
