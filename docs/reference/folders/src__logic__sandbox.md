---
title: "src/logic/sandbox"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/sandbox/`

The sandbox of action agents (docs/action-agents.md): deer, wolves (and hunters) living in one physics world, each animal a ragdoll with a walker agent and a mind agent, under rules of life (energy, health, grass, carcasses, mating, birth, growth, old age) with rewards written as expressions in per-species files.

## How it fits together

**Data**: `life.h` holds the parameters without a world: `LifeParams` (arena, life scale, mind rate, wound constants, walker episode length, `GrassParams`, one `SpeciesLife` per species) parsed from `resources/agents/params/life.params.json` (or `life_hunters.params.json`), the pure functions `energyDrain` and `woundOf`, the `GrassField` grid (heights from the engine's `GrassHeightField` noise, a patch noise thresholded to `cover`, eaten and regrown), and body transforms `scaleAnimalBody` (growth stages, Froude-scaled) and `armAnimalBody` (a weapon capsule on a segment). `expr.h` compiles reward expressions (numbers, signal names, arithmetic, comparisons, min/max/abs/exp/log/sqrt/pow/sign/step/clamp/if) to postfix code evaluated on a float array; non finite results and divisions by zero give 0.

**ECS**: `sandbox.h` declares the world context variable `Sandbox`, the components `SandboxAnimal` (on the animal with its `AnimalBot` and walker `AgentIO`), `SandboxMind` (on a second entity with the mind's `AgentIO`) and `SandboxShape` (viewer shapes), the observation layout `MindObs` (39 floats + `Interests` buffer of 12-float rows), the 40 `SandboxSignal`s a reward file can read, and `RewardProgram` (`resources/agents/rewards/<species>.rewards.json`: round, scale, notes, named terms).

**Data flow in one decision window** (template `sandbox_world` in `resources/scenes/common/sandbox_world.json`: `RigidBody`, `TrainerActions@act`, `Sandbox`, `PhysicsStep`, `SandboxLife`, `SandboxObserve@observe`): the host (or `Policies@act`, or the scripted minds) writes the agents' actions; `Sandbox` at the window start handles carcasses, re-standing, births, immigrants and turns the minds' actions into `WalkCommand`s, head offsets and modes, the walkers' actions into joint drives; Jolt steps, with `SandboxSys::Contacts` recording the impulses between ragdolls; `SandboxLife` applies the rules every tick; `SandboxObserve` computes the minds' rewards (objective + reward-file terms over the signals) and observations, and the walkers' rewards (`rateAnimal`) and stacked observations, then sets `requested`.

**Entry points**: `registerSandbox()` (called from `registerSimSystems`, src/scene/system_registry.cpp:209), `spawnSandboxAnimal`, `sandboxHeuristic`, `sandboxSignalNames` (printed by `TrainingEnv.exe mode=signals`). The training host's sandbox side (eval summary and replay) is `src/train/sandbox_host.cpp`; the viewer's follow camera is `src/view/sandbox_watch.cpp`. Rounds of reward rewriting are driven by `tools/sandbox_round.py`.

## Files

| File | Role |
|---|---|
| [`expr.cpp`](../../../src/logic/sandbox/expr.cpp) | Recursive-descent `ExprParser` to postfix instructions, stack-depth check, evaluator with the function table; non finite results give 0 |
| [`expr.h`](../../../src/logic/sandbox/expr.h) | `Expression` (parse against a list of signal names, `eval`, `uses`) and `ExprError`: the reward-file expression language |
| [`life.cpp`](../../../src/logic/sandbox/life.cpp) | Parsing of the life params file (species blocks, validation, SHA), energy and wound formulas, the grass grid (generation, nearest, eat, regrow, standing), body scaling and arming |
| [`life.h`](../../../src/logic/sandbox/life.h) | Rules of life without a world: `SpeciesLife`, `GrassParams`, `LifeParams`, `energyDrain`, `woundOf`, `GrassField`, `scaleAnimalBody`, `armAnimalBody` |
| [`sandbox.cpp`](../../../src/logic/sandbox/sandbox.cpp) | Systems `Sandbox`, `SandboxLife`, `SandboxObserve`, `SandboxHeuristic`; spawning, mind orders, signals, mind observation, scripted minds, the Jolt contact listener, reward program loading, registration |
| [`sandbox.h`](../../../src/logic/sandbox/sandbox.h) | World context `Sandbox`, components `SandboxAnimal` / `SandboxMind` / `SandboxShape`, `SandboxSpecies`, `RewardProgram`, `SandboxSignal`, `MindObs`, the four systems |

## Systems implemented here

- [Sandbox](../systems/Sandbox.md): The sandbox's world-start and window-start rules: loads the species, builds the arena walls, spawns animals (ragdoll + walker agent + mind agent), and each window removes carcasses, stands the fallen up, gives births and immigrants, and turns the minds' decisions into walk commands and the walkers' into joint drives.
- [SandboxHeuristic](../systems/SandboxHeuristic.md): Act phase: the scripted mind `sandboxHeuristic` answers every mind agent that asked for a decision.
- [SandboxLife](../systems/SandboxLife.md): The sandbox's rules of life, every tick after PhysicsStep: reads the ragdolls, detects falls, spends and gains energy, feeds, wounds from the recorded contacts, mates, kills, and regrows the grass.
- [SandboxObserve](../systems/SandboxObserve.md): Observe phase of the sandbox: the minds that are due (or whose animal died) get their reward from the objective and the reward file's terms, their end and observation; every walker gets its reward, end and stacked observation.

## Components and context types defined here

- [`Sandbox`](../components/Sandbox.md) (context): World context variable of the sandbox: rules of life, species, grass, the group map and world counters.
- [`SandboxAnimal`](../components/SandboxAnimal.md) (component): An animal of the sandbox, on the entity of its AnimalBot (ragdoll) and, while it lives, its walker's AgentIO.
- [`SandboxMind`](../components/SandboxMind.md) (component): On the entity of an animal's mind (action agent), next to its AgentIO.
- [`SandboxShape`](../components/SandboxShape.md) (component): On the entity of a drawn body of a sandbox animal (draw mode), next to its Transform, WorldShape and ModelRef.

