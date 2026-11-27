# src/logic/sandbox

The sandbox of action agents (docs/action-agents.md): animals of several species (deer, wolves, optionally men with spears)
living in one arena to survive and reproduce. Each animal is an `AnimalBot` ragdoll with two agents: its walker (the joints,
every decision window) and its mind (speed, turn, head yaw and pitch, a mode among Move, Feed, Attack, Mate, Rest, every
`mind_every` windows). The rules of life decide who eats, is wounded, is born and dies; the minds' intermediate rewards are
expressions over signals in per-species reward files.

## Files

| File | What |
|---|---|
| `sandbox.h` | `SandboxSignal` (the 40 signals a reward file reads), `RewardProgram`, `SandboxSpecies`, the components `SandboxAnimal`, `SandboxShape`, `SandboxMind`, the `Sandbox` context variable, `MindObs` (the mind's observation layout), `spawnSandboxAnimal`, `observeSandboxMind`, `sandboxSignals`, `sandboxHeuristic`, the four systems |
| `sandbox.cpp` | Everything of `sandbox.h`: population, contacts (a Jolt `ContactListener` recording impulses between animal groups), window logic, observations, signals, the scripted mind, the systems and `registerSandbox` |
| `life.h` | Parameters with no world in them: `SpeciesLife`, `GrassParams`, `LifeParams` (file `resources/agents/params/life.params.json`), `energyDrain`, `woundOf`, `GrassField`, `scaleAnimalBody`, `armAnimalBody` |
| `life.cpp` | Parsing and checking of the life params (unknown keys and inconsistent values throw), the energy and wound formulas, the grass grid (Perlin patches from `GrassHeightField`, eaten and regrown), body scaling (lengths x s, masses x s³, inertias x s⁵, drives x s⁴, speeds x √s) and the weapon shape |
| `expr.h` | `Expression`: the reward expression language (numbers, signals, arithmetic, comparisons, `min max abs exp log sqrt pow sign step clamp if`), compiled to postfix against the signal names; `ExprError` with position |
| `expr.cpp` | The parser (`ExprParser`) and evaluator (division by zero and non-finite results give 0) |

## Main types and entry points

- `Sandbox` (world context): `params` (with environment parameters `lifeScale`, `walkerShare`, `rewardScale`), `base`,
  `species`, `grass`, `by_group` (ragdoll group to entity), flags `puppet`, `heuristic`, `draw`, counters.
- `SandboxAnimal` (on the animal entity with `AnimalBot` and the walker's `AgentIO`): life state, the walker's episode, the
  window since the mind's last decision. `SandboxMind` (on a second entity with the mind's `AgentIO`).
- `spawnSandboxAnimal(reg, species, at, yaw, age, male)`: the one place an animal and its two agents are made.
- Rewards: objective in the engine (+1 for each parent at a birth, -1 at a death other than of old age); shaped terms from
  `resources/agents/rewards/<id>.rewards.json` (`RewardProgram::load`), rewritten between rounds by `tools/sandbox_round.py`.
- Window flow in the fixed lane (`common/sandbox_world.json`): `RigidBody`, `TrainerActions@act`, `Sandbox`, `PhysicsStep`,
  `SandboxLife`, `SandboxObserve@observe`.
- `TrainingEnv.exe mode=signals` prints `sandboxSignalNames()`; `mode=eval` on a sandbox scene is `TrainHost::evalSandbox`
  (`src/train/sandbox_host.cpp`).

## Systems

- [Sandbox](../systems/Sandbox.md)
- [SandboxLife](../systems/SandboxLife.md)
- [SandboxObserve](../systems/SandboxObserve.md)
- [SandboxHeuristic](../systems/SandboxHeuristic.md)

Tests: `tests/unit/sandbox.cpp` (EXPR.1 to 3, LIFE.1 to 5, SANDBOX.1 to 10). Scenes `sandbox_train`, `sandbox_puppet`,
`sandbox_heuristic`, `sandbox_eval`, `sandbox_view`.
