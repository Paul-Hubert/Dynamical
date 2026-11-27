# AnimalRewards

| | |
|---|---|
| Class | `dy::AnimalRewardsSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (`AnimalParams`: `root_reward` 0.34, `life_reward` 0, `death_penalty` 0, `reward_factor` 1, `over_speed` 0, `head_reward` 0.3, `mode_reward` 0.4; env params of the camelCase names) |
| Runs | world fixed lane, `@observe` (last tick of a decision window), first of the observe systems: before `AnimalObservation`, which replaces the snapshot it rates against |

## Purpose

The reward of the decision window, the training stats, and the reset of an episode.

## Behaviour

- **tick**: nothing when the bot is not built.
  1. When the trainer asked for a reset (`AgentIO::reset_requested`, cleared) or the last episode ended
     (`pending_reset`): `resetAnimalBot` (see `AnimalFactory`) and return.
  2. `rateAnimal(bot, window)`, window = `window_ticks x dt`:
     - Trunk velocity over the window from the snapshot; `along` = its part on the commanded direction.
     - Command reward `min(along, speed asked) x root_reward`; with orders, going faster than asked costs as much;
       divided by `max(speed asked, 0.25 walk_speed)` when something was asked (or with orders). With `over_speed`
       > 0: `x = (min(along, asked) - over_speed x horizontal excess) / max(asked, 0.25 walk speed)`; a negative `x`
       with a life reward gives `-life_reward tanh(-x)` (never worse than a fall), else `x root_reward`.
     - With orders: head reward `head_reward exp(-err^2 / (2 x 0.35^2))` (err between where the head points and where
       it is asked to), and mode reward: Feed, the muzzle down from its standing height to the ground; Attack, the
       head's velocity along where it points over two walk speeds; Mate, standing still; Rest, trunk and every body
       still.
  3. Reward = `life_reward + root + head + mode`; a killed step gets `death_penalty` instead.
     `AgentIO::reward = reward x reward_factor`, summed into `cumulative_reward`.
  4. Stats (`AgentIO::stats`, cleared first): `Root/Root Speed`, `Root/Root Damper Reward`, `Root/Root Horizontal
     Velocity`, `Animal/Speed Ratio`, `Animal/Commanded Speed`, `Animal/Heading Error`, `Animal/Trunk Height`,
     `Animal/Target Clamped`, `Animal/Soft Depth`, `Order/*` with orders, `Gait/*` per command kind when the ranges
     stand or run, `Death/*`, `Animal/Fall *`, and at the end of an episode `Win/Won`, `Death/Dead`,
     `Animal/Episode Speed Ratio`, `Terrain/Route Lost`.
  5. Episode sums: distance, progress, commanded, heading error, and per command kind (stand, walk, run).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get; reset |
| `AgentIO` | context | RW | reset_requested; reward, stats; reset clears action, done, truncated |
| `WorldClock` | context | R | ctx get: dt |
| `WorldRng` | context | RW | on reset |
| `AgentEnvParams` | context | R | on reset |
| `PhysicsWorld` | context | RW | on reset: bodies teleported to the standing pose |
| `Parked` | context | W | on reset: false |

## Side effects

On reset, teleports the ragdoll (Jolt `SetPositionRotationAndVelocity`, constraint warm starts reset).

## Interactions

Reads `killed` / `truncated` from `AnimalTermination` and `AnimalEpisode`'s `pending_reset`; runs before
`AnimalObservation` (snapshot) and `AnimalEpisode`.

## Tests and scenes

`AA.4`, `AA.6`, `AA.11` (a command to stand is lost by moving) in `tests/unit/animal_agents.cpp`.
