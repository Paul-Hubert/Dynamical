# AnimalRewards

`AnimalRewardsSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Observe phase: rates the decision window that ends and writes the walker's reward and its training statistics. It is also where an episode is reset, at the observe after it ended or when the trainer asks.

## Behaviour

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built.

1. Reset: if `AgentIO::reset_requested` or `pending_reset` (set by [AnimalEpisode](AnimalEpisode.md)), clears the request, calls `resetAnimalBot()` (see [AnimalFactory](AnimalFactory.md): env params, soft depth, yaw, route start, the ragdoll teleported to its standing pose, first command and order, counters, `AgentIO` action/reward/done/stats cleared, world unparked) and returns.
2. `rateAnimal(bot, window)` with window = `window_ticks x dt`:
   - trunk velocity over the window, its part along the commanded heading;
   - root reward = `min(along, commanded) x root_reward`, minus the excess over the command with orders, divided by `max(commanded, 0.25 x walk_speed)` when the command moves (or with orders); with `over_speed` > 0, any horizontal speed over the command costs too, and a negative score is bounded by `life_reward` (tanh);
   - heading error, muzzle height;
   - with orders: head reward = `head_reward x exp(-err^2 / (2 x 0.35^2))` on the angle between where the head points and where it is asked to; mode reward x `mode_reward`: Feed (muzzle down to the ground), Attack (head thrown along where it points), Mate (standing still), Rest (trunk and every body still), Move none.
3. Reward = `life_reward + root + head + mode`; on a death it is `death_penalty` instead. `io.reward = reward x reward_factor`, added to `cumulative_reward`.
4. Stats (`io.stats`, cleared first): `Root/*`, `Animal/Speed Ratio`, `Commanded Speed`, `Heading Error`, `Trunk Height`, `Target Clamped`, `Soft Depth`, `Order/*` with orders, `Gait/* Speed` per command kind when the ranges stand or run, `Death/*`, `Win/Won`, `Animal/Episode Speed Ratio`, `Terrain/Route Lost` at the end.
5. Episode summary: distance, progress along the command, commanded distance, heading error, and per command kind (stand, walk, run).

## Parameters
None (reward weights from the params file and `AgentEnvParams`).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | rating, episode sums; the whole bot on a reset |
| [AgentIO](../components/AgentIO.md) | create, readwrite | tick | reset_requested; reward, stats; cleared on reset |
| [WorldClock](../components/WorldClock.md) | read | tick | window length |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | reset draws |
| [AgentEnvParams](../components/AgentEnvParams.md) | read | tick | params rebuilt on reset |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | ragdoll teleported on reset |
| [Parked](../components/Parked.md) | write | tick | unparked on reset |

## Side effects
- On a reset, sets Jolt body positions and velocities and resets the constraints' warm start; logs a warning when no route start is found.

## Order and dependencies
`@observe` phase (last tick of a decision window), first of the three observe systems: before [AnimalObservation](AnimalObservation.md) (which replaces the command snapshot this rating uses) and [AnimalEpisode](AnimalEpisode.md). Runs in all five animal world templates (demo worlds too, where the reward is only measured).

## Tests
`AA.11` (a command to stand is lost by moving, via `rateAnimal`), `AA.6` (speed the reward measures is the commanded one) in `tests/unit/animal_agents.cpp`.
