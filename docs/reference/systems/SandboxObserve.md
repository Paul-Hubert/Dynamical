# SandboxObserve

`SandboxObserveSys` · [`src/logic/sandbox/sandbox.cpp`](../../../src/logic/sandbox/sandbox.cpp) · scope World · renderer no · folder [src/logic/sandbox](../folders/src/logic/sandbox/README.md)

The Observe phase of the sandbox: the last tick of every decision window. It writes what the trainer (or a policy) reads from each agent: the walker's reward, end flags and observation every window, and the mind's reward, stats, observation and interest buffer when its decision is due. Every agent it writes asks for a decision (`requested = true`).

## Behaviour

**RESET.** When [AgentsReset](../components/AgentsReset.md) is `requested` (set by the training host on RESET), it clears the flag, rebuilds the grass field from the world seed, re-runs `populate` (every animal removed, the start population spawned again) and resets `Sandbox::seconds`.

It then adds one to `Sandbox::windows`. The walker episode length in ticks is `walker_episode / dt`.

**For every animal in entity order**, skipping dead ones already reported:

*The mind* (while its entity exists) is due when it is fresh, when `(windows + phase) % mind_every == 0`, or when the animal just died.
- A fresh mind gets reward 0 and no end.
- Otherwise:
  1. `sandboxSignals` fills the `SandboxSignal` values over the decision that ended: life state, gains and losses, distances to the nearest predator, prey, mate, carcass and herd, grass, closings, and so on. It also updates the nearest distances kept for the next decision's closings.
  2. Each term of the species' reward file is evaluated and scaled by `reward_scale x file scale`.
  3. The reward is the objective (births, an early death) plus the shaped sum.
  4. Stats are added to the mind's `AgentIO`:
     - `Rewards/<species>/<term>`, `Objective`, `Shaped`
     - `Life/<species>/Energy`, `Health`, `Feeding`, `Speed`, `Population`
     - `Mode/<species>/<mode>`
     - summed events when non-zero: `Births`, `Conceptions`, `Kills`, `Falls`, `Damage dealt`
     - on death: `Lifetime`, `Offspring`, `Return`, `Died starved/killed/old`, `Deaths`
     - once per window, from the first mind written: `Sandbox/Grass standing` and `Sandbox/Life scale`
  5. `done` is set on death. `truncated` is set when it died old. `walker_share x reward` is kept for the walker's next step. The objective is cleared.
- The window counters restart from the trunk's position. `observeSandboxMind` writes the observation:
  - 39 values (`MindObs`): itself, its speed and head, the arena's centre, its mode, and the grass at 8 directions 3 m and 10 m away
  - the `Interests` buffer: the others it perceives, nearest first. An animal is perceived when it is within sight and inside the field of view around where the head points, or heard (moving faster than 0.3 m/s within `hearing`, giving a direction and a rough distance only). Carcasses with meat count.
- `requested` is set.

*The walker* (not in puppet mode, while the animal has an `AgentIO`):
- A fresh episode gets reward 0.
- Otherwise `rateAnimal` rates the window, and the reward is `life_reward + root + head + mode`. A fall replaces it with `death_penalty`. The result is times `reward_factor`, plus the mind's share.
- The episode ends (`done`) on a fall, a death, a growth due, or the episode time. `truncated` is set unless it fell or died early.
- Histogram stats `Walker/<species>/Root Reward`, `Order Reward`, `Head Error`, `Commanded Speed`, `Speed Ratio`, and `Fell` at the end.
- When it ended without a death: a fall or a growth marks the animal `restand` (stood up by [Sandbox](Sandbox.md) at the next window). A time limit restarts the episode in place, and the stacked frame is cleared.
- The snapshots (trunk, direction, speed, mode, head) are taken. `observeAnimal` gives the current frame (non-finite values become 0). The observation is the previous frame then the current one. `observeOrder` fills the `nogail_order` sensor. `requested` is set.

*A puppet* only snapshots its trunk and, when a growth is due, is marked `restand`.

A dead animal is marked `reported` once both terminal steps are written. [Sandbox](Sandbox.md) destroys its mind and removes its walker's `AgentIO` at the next window. Because the training host gathers on the same window, both terminal steps reach the trainer before the agents leave.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SandboxAnimal](../components/SandboxAnimal.md) | readwrite (create, destroy on RESET) | tick | Window counters, nearest distances, objective, share, walker episode, reported |
| [AnimalBot](../components/AnimalBot.md) | readwrite (create, destroy on RESET) | tick | Rated and observed; snapshots, `previous_frame`, `killed` |
| [SandboxMind](../components/SandboxMind.md) | readwrite (create, destroy on RESET) | tick | `fresh` |
| [AgentIO](../components/AgentIO.md) | readwrite (create, destroy on RESET) | tick | Reward, done, truncated, stats, observation, sensors, requested |
| [SandboxShape](../components/SandboxShape.md), [Transform](../components/Transform.md), [WorldShape](../components/WorldShape.md), [ModelRef](../components/ModelRef.md) | create, destroy | tick | `draw`, on RESET only |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AgentsReset](../components/AgentsReset.md) | readwrite | tick | Consumes the host's RESET |
| [Sandbox](../components/Sandbox.md) | readwrite | tick | `windows`, grass, species, reward programs, params |
| [WorldClock](../components/WorldClock.md) | read | tick | Window length, episode ticks |
| [WorldInfo](../components/WorldInfo.md) | read | tick | Grass seed on RESET |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | New population on RESET |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | Ragdolls rebuilt on RESET |

## Side effects

- Evaluates the reward file's expressions (`Expression::eval`).
- Writes trainer stats on the agents. `WorldsEnvironment` averages them per key and window into the stats side channel.
- On RESET: every animal's ragdoll, agents and shapes destroyed and the start population spawned again, with draws from `WorldRng`.

## Order and dependencies

Phase `@observe`, last in the fixed lane of `common/sandbox_world.json`, after [SandboxLife](SandboxLife.md). It is the only sandbox system that runs while a world is `Parked`, and the only one `SystemSet::fixed_observe_only` runs on the host's RESET. Which minds are due depends on `Sandbox::windows`, which it alone advances.

## Tests

In [tests/unit/sandbox.cpp](../../../tests/unit/sandbox.cpp):
- `SANDBOX.1`: agents and layouts
- `SANDBOX.4`: the walker's episode ends on a fall
- `SANDBOX.5`: both agents end on a death
- `SANDBOX.8`: the mind's observation

`MA.5` in [tests/protocol/multi_env.cpp](../../../tests/protocol/multi_env.cpp) checks four behaviours on `sandbox_train`: walkers every window, minds every sixth. `EXPR.3` parses the repository's reward files against the signal names.
