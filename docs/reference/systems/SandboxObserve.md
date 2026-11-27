# SandboxObserve

| | |
|---|---|
| Class | `dy::SandboxObserveSys` (`src/logic/sandbox/sandbox.h`, `src/logic/sandbox/sandbox.cpp`) |
| Registered | `src/logic/sandbox/sandbox.cpp` (`registerSandbox`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane `@observe` (the last tick of every window, and alone on a RESET through `fixed_observe_only`), after `SandboxLife` |

## Purpose

Writes what the trainer reads: every walker's reward, end and observation each window, and the same for the minds that are
due, with the stats of the run. Also carries out the trainer's RESET.

## Behaviour

1. `AgentsReset::requested`: cleared; the grass field rebuilt from the seed, `populate` (all animals replaced), `seconds = 0`.
2. `windows++`. Per animal (entity order), skipping dead ones already reported:
3. **Mind** (when its entity exists), due when `fresh` or `(windows + phase) % mind_every == 0`, or the animal died:
   - fresh: reward 0, not done.
   - else: `sandboxSignals` over the window (40 signals, `SandboxSignal`), shaped = sum of the reward file's terms x
     `reward_scale x file scale`; reward = objective (births +1, early death -1) + shaped. Stats under
     `Rewards/<id>/<term>`, `Objective`, `Shaped`, `Life/<id>/...` (energy, health, feeding, speed, population, modes; births,
     conceptions, kills, falls, damage dealt summed; on death lifetime, offspring, return, cause), once per world
     `Sandbox/Grass standing`, `Sandbox/Life scale`. `done = died`, `truncated` when died of old age. `share = walker_share x
     reward` for the walker; objective reset.
   - The window is reset, `observeSandboxMind` writes the 39-value vector and the `Interests` rows (others seen in the field
     of view or heard, nearest first), `requested = true`.
4. **Walker** (not puppets, with an `AgentIO`): fresh: reward 0. Else `rateAnimal` (root, head, mode rewards) + `life_reward`,
   or `death_penalty` on a fall; times `reward_factor`, plus `share`. Done on a fall, a death, a growth, or at
   `walker_episode` seconds (truncation unless a fall or an early death). Walker stats (histograms). Done and alive: a fall
   or growth sets `restand`; a time limit starts a new episode from where it is (previous frame zeroed). Then the snapshots of
   the command, the stacked observation (previous + current frame, non-finite to 0), the order sensor, `requested = true`.
   Puppets: only `snapshot_trunk`, `restand` when they must grow.
5. A dead animal is marked `reported`; `Sandbox` removes its agents at the next window.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentsReset` | context | RW | ctx find |
| `Sandbox` | context | RW | ctx |
| `WorldClock` | context | R | ctx |
| `WorldInfo` | context | R | ctx find |
| `PhysicsWorld` | context | RW | ctx (populate) |
| `WorldRng` | context | RW | ctx (populate) |
| `AgentEnvParams`, `TerrainColliders` | context | R | ctx (populate) |
| `SandboxAnimal` | component | RW | view, get, create, destroy (populate) |
| `AnimalBot` | component | RW | get, emplace (populate) |
| `SandboxMind` | component | RW | get, create, destroy (populate) |
| `AgentIO` | component | RW | get, try_get, emplace (populate) |
| `SandboxShape`, `WorldShape`, `ModelRef`, `Transform` | component | RW / W | populate with `draw` |

## Side effects

On RESET destroys every animal (ragdolls included) and spawns the start population.

## Interactions

`WorldsEnvironment::gather` collects the agents it marked `requested` or `done`; the trainer's actions come back through
`TrainerActions@act`.

## Tests and scenes

`tests/unit/sandbox.cpp` SANDBOX.1, SANDBOX.4, SANDBOX.5, SANDBOX.7, SANDBOX.8 (the mind's observation); EXPR.3 (reward files
parse against the signals); MA.5 in `tests/protocol/multi_env.cpp`.
