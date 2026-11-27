# Rewards

| | |
|---|---|
| Class | `dy::RewardsSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none (params / env: `lifeReward`, `dyingReward`, `rootReward`, `winReward`, `deathPenalty`, `rewardFactor`, `energyBonusWeight`, `energyScale`, `energySpeedEdge`, `energyMinSpeedFloor`, `energyVelocitySmoothingTau`, `positiveEnergyMultiplier`, `negativeEnergyMultiplier`, `torqueRateWeight`) |
| Runs | world fixed lane, `Rewards@observe` (last tick of the window), first of the Observe phase: before `Observation@observe` and `Episode@observe` |

## Purpose

The reward of the decision window that ends, rated against the command snapshot of the observation the action answered,
and the stats the trainer logs. Also the place where a new episode starts.

## Behaviour

Returns when not built.

**Reset**: when the host asked (`AgentIO::reset_requested`, cleared here) or the last window ended the episode
(`pending_reset`, set by `Episode`), calls `resetHumanBot` (see `AgentFactory`) and returns: that window's observation is
the first of the new episode.

**Reward** otherwise, with `T = max(window_ticks, 1) x dt`:
1. Root velocity = spine displacement since the snapshot / T; root speed = its component along the snapshot's target
   velocity; `root = min(root_speed, target_speed) x rootReward / target_speed` (0 when target speed is 0).
2. `reward = dyingReward` when dying, else `lifeReward + root`.
3. Stats (`AgentIO::stats` cleared first): Head/*, Root/*, Death/*, Environment/*, Collision/* (zeros, kept for Unity's
   names), maxima since the world began, per joint `Bot Joint/*` from the window's action (dynamic walker only).
4. Killed: Death/Death Frames, Death/Total Death Reward. Truncated: `+winReward`.
5. With terrain routes: Terrain/Slope Along, Slope Across under the spine; at the episode end Route Lost and Spawn Draws.
6. Energy reward (when its weight > 0 or the window did work): mean positive and negative joint power from
   `HumanBot::books` times their multipliers plus the torque rate term; a smoothed speed toward the target (time constant
   tau); cost of transport = power / clamp(speed, floor, target); `r = gate(speed - target, edge) x exp(-cot / scale) x
   weight` added. EnergyProvider/* stats. The window sums of the books are zeroed.
7. A killed episode's reward is replaced by `deathPenalty` (the fall takes the whole step's reward).
8. `AgentIO::reward = reward x rewardFactor`; added to `cumulative_reward`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | snapshot, books, maxima, energy_speed, cumulative_reward; the whole state on reset |
| `AgentIO` | context | RW | reset_requested, reward, stats, action (read) |
| `WorldClock` | context | R | dt |
| `AgentEnvParams` | context | R | on reset |
| `WorldRng` | context | RW | on reset |
| `PhysicsWorld` | context | RW | on reset: bodies teleported, masses |
| `Ground` | component | R | on reset: Ground boxes tilted (applySlope) |
| `Parked` | context | W | on reset: un-parked |

## Side effects

On reset, as `resetHumanBot`: the ragdoll is teleported, masses may change, the ground boxes tilt, `DeVita/*` stats are
published. Queries the ground field for the terrain stats.

## Interactions

Reads what `Energy` booked over the window and what `Termination` decided. `Observation` then takes the new snapshot,
`Episode` sets done.

## Tests and scenes

`tests/unit/humanbot.cpp` (T8.8, S8.1, S8.2 Unity's root rewards, torque-rate term, DeVita stats with the reset),
`tests/unit/terrain_walker.cpp`.
