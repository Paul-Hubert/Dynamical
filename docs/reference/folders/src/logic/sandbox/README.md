# src/logic/sandbox

The sandbox of action agents ([docs/action-agents.md](../../../../../action-agents.md)): animals of several species living in one world, each a ragdoll with two agents. The **walker** (`Animal_<species>`, one decision every window) drives the joints toward a walk command and an order. The **mind** (`Action_<species>`, one decision every `mind_every` windows) gives that command and order from what the animal senses: speed, turn, head yaw and pitch, and a mode among Move, Feed, Attack, Mate and Rest. The rules of life decide who eats, who is wounded, who is born and who dies. Policies are learned per species, all in one `mlagents-learn` run.

Part of `dynamical_sim` (no renderer, no ONNX, no gRPC).

## Files

| File | Content |
|---|---|
| [`sandbox.h`](../../../../../../src/logic/sandbox/sandbox.h) | `SandboxSignal` (what a reward file can read), `RewardProgram`, `SandboxSpecies`, the components `SandboxAnimal`, `SandboxShape`, `SandboxMind`, the mind's layout `MindObs`, the `Sandbox` context variable, `spawnSandboxAnimal`, `observeSandboxMind`, `sandboxSignals`, `sandboxHeuristic`, the four systems |
| [`sandbox.cpp`](../../../../../../src/logic/sandbox/sandbox.cpp) | All of the above: spawning, mind orders, the contact listener, the systems, `registerSandbox()` |
| [`life.h`](../../../../../../src/logic/sandbox/life.h) / [`life.cpp`](../../../../../../src/logic/sandbox/life.cpp) | Rules of life with no world in them: `SpeciesLife`, `GrassParams`, `LifeParams` (parse / load of `life.params.json`), `energyDrain`, `woundOf`, `GrassField`, `scaleAnimalBody` (a young's smaller body), `armAnimalBody` (a weapon as a second shape of a segment) |
| [`expr.h`](../../../../../../src/logic/sandbox/expr.h) / [`expr.cpp`](../../../../../../src/logic/sandbox/expr.cpp) | `Expression`: the reward files' expressions (numbers, signal names, `+ - * /`, comparisons, `min max abs exp log sqrt pow sign step clamp if`), compiled once to postfix code against the signal names. A non-finite result or a division by zero gives 0. `ExprError` gives the position of a fault |

## Systems

| System | Scope | Phase in `common/sandbox_world.json` | Role |
|---|---|---|---|
| [Sandbox](../../../../systems/Sandbox.md) | World | every tick, before `PhysicsStep` | Loads the species, arena, population; on the act tick removes the dead, stands up the fallen, births, arrivals, mind orders, walker drives |
| [SandboxLife](../../../../systems/SandboxLife.md) | World | every tick, after `PhysicsStep` | Falls, energy, feeding, healing, growth, wounds from contacts, mating, deaths, grass regrowth |
| [SandboxObserve](../../../../systems/SandboxObserve.md) | World | `@observe` | RESET; walker rewards and observations every window; mind rewards (objective + reward file), stats, observations when due |
| [SandboxHeuristic](../../../../systems/SandboxHeuristic.md) | World | `@act` (not used by any scene) | Scripted minds for minds that asked |

The fixed lane of the template: `RigidBody`, `TrainerActions@act`, `Sandbox`, `PhysicsStep`, `SandboxLife`, `SandboxObserve@observe`, with a 60 Hz physics and 30 Hz control clock. Evaluation and view scenes replace `TrainerActions@act` with [Policies@act](../../../../systems/Policies.md).

## Components and context variables

| Name | Kind | On |
|---|---|---|
| [Sandbox](../../../../components/Sandbox.md) | context | the sandbox world |
| [SandboxAnimal](../../../../components/SandboxAnimal.md) | component | an animal's entity, with its [AnimalBot](../../../../components/AnimalBot.md) and its walker's [AgentIO](../../../../components/AgentIO.md) |
| [SandboxMind](../../../../components/SandboxMind.md) | component | the mind's entity, with the mind's `AgentIO` |
| [SandboxShape](../../../../components/SandboxShape.md) | component | one drawn shape (`draw=true`), with `Transform`, `WorldShape`, `ModelRef` |

None of them can be declared in a scene: the systems make them all.

## Lifetime of an animal

1. `spawnSandboxAnimal` creates two entities:
   - the animal: `SandboxAnimal`, `AnimalBot` with its ragdoll in its own collision group on the animal layer, and the walker's `AgentIO` unless in puppet mode
   - the mind: `SandboxMind` and an `AgentIO` with an `Interests` buffer
2. Each tick `SandboxLife` updates it. A fall or a growth ends the walker's episode at the next Observe phase, and `Sandbox` stands the animal up (at its new size) at the following act tick.
3. A death (health, store, old age) marks it dead with a carcass of `meat`. `SandboxObserve` writes both agents' terminal steps and marks it `reported`.
4. At the next act tick, `Sandbox` destroys the mind entity, removes the walker's `AgentIO` and lets the ragdoll go limp. The carcass entity is removed once it is eaten or rotten.

## Data files

- `resources/agents/params/life.params.json` (also `life_dense`, `life_hunters` with men and their spear): arena, life scale, shares, `mind_every`, `interests`, wound threshold and kill impulse, walker episode, grass, a `defaults` block and a block per species.
- `resources/agents/rewards/<species>.rewards.json`: `round`, `scale`, `notes`, `terms` of `{ name, expr }`, rewritten between rounds by `tools/sandbox_round.py`. `TrainingEnv.exe mode=signals` prints the signal names.
- `resources/animals/bodies/<id>.body.json` (generated, see [docs/animals.md](../../../../../animals.md)) and `resources/agents/params/animal.params.json` for the walkers.

Environment parameters read every window: `lifeScale`, `walkerShare`, `rewardScale`, plus the walker's own (`rootReward`, `deathPenalty`, ...) at each spawn.

## Around it

- Built on [src/logic/animals](../animals/README.md): `AnimalBot`, `buildAnimalRagdoll`, `standAnimalBot`, `driveAnimalBot`, `syncAnimalBot`, `rateAnimal`, `observeAnimal`, `observeOrder`, `AnimalMode`.
- Built on [src/logic/agents](../agents/README.md): `AgentIO`, `AgentsReset`, `AgentEnvParams`, `WorldShape`, `headingFrame`.
- Uses `GrassHeightField` from `logic/grass` for the grass patches.
- Trained through [src/train](../../train/README.md) (`WorldsEnvironment` gathers its component agents, `TrainHost::evalSandbox` and `signals` are its eval and signal listing).
- Run with policies through [src/onnx](../../onnx/README.md) (`Policies`).
- Viewed with `SandboxWatch` and `WorldView` from `src/view`.
- Tests: `EXPR.*`, `LIFE.*`, `SANDBOX.*` in [tests/unit/sandbox.cpp](../../../../../../tests/unit/sandbox.cpp), and `MA.5` in [tests/protocol/multi_env.cpp](../../../../../../tests/protocol/multi_env.cpp).
