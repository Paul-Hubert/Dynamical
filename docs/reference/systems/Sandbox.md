# Sandbox

`SandboxSys` · [`src/logic/sandbox/sandbox.cpp`](../../../src/logic/sandbox/sandbox.cpp) · scope World · renderer no · folder [src/logic/sandbox](../folders/src/logic/sandbox/README.md)

The owner of a sandbox world ([docs/action-agents.md](../../action-agents.md)): animals of several species in one arena, each a ragdoll with two agents, a walker (`Animal_<species>`, every decision window) and a mind (`Action_<species>`, every `mind_every` windows). This system loads the rules of life, builds the arena, adds and removes animals, and once per window turns what the agents decided into walk commands, orders and joint drives. [SandboxLife](SandboxLife.md) applies the rules every tick and [SandboxObserve](SandboxObserve.md) writes the agents' observations and rewards.

## Behaviour

**Constructor.** Keeps the scene's `params` and makes the contact listener (`SandboxSys::Contacts`), a Jolt `ContactListener` that keeps, under a mutex, one event per contact added or persisted between bodies of two different animals. The group is the high 32 bits of a body's user data and the segment index is the low 32 bits. The impulse comes from `JPH::EstimateCollisionResponse`, summed over the contact points. Events with no impulse are dropped.

**preinit.**
1. Emplaces the [Sandbox](../components/Sandbox.md) context variable. Emplaces [AgentsReset](../components/AgentsReset.md) when the world has none: that is how the training host knows the world has component agents before any exists. Sets `puppet`, `heuristic` and `draw` from the params.
2. Reads the life params file (`params.life`, default `agents/params/life.params.json`, resolved by `libraryResourceFile`). A missing file throws `std::runtime_error`. Applies the scene's overrides to the JSON before parsing: `arena` replaces the top-level value, `species.<id>` merges into that species' block, and `only` keeps only the listed species. Naming an unknown species throws. `LifeParams::parse` checks the file: format 1, kind `life_params`, positive durations, consistent `start`/`min`/`max`, `young_scale` in 0.2..1, and no unknown keys in a species block. A `defaults` block applies to every species. Keeps the file's SHA-256, copies `base` to `params` and applies the environment parameters (see below).
3. Reads the walker parameters once from `agents/params/animal.params.json`.
4. For every species:
   - Loads the adult body `animals/bodies/<id>.body.json`. When `weapon_segment` is set, adds the weapon (a capsule on that segment) with `armAnimalBody`. If the body has no segment of that name, it throws.
   - When `young_scale < 1`, makes two smaller bodies with `scaleAnimalBody`: one at `young_scale` from age 0, and one at `(young_scale + 1) / 2` from half the adult age. The adult body is used from `adult` onwards.
   - Sets `ranges = GaitRanges::defaults()`. The walker behaviour is the body's `behavior` (`Animal_<id>`). The mind behaviour is `Action_<id>`.
   - Loads the reward program `<rewards>/<id>.rewards.json`. A missing file gives no shaped terms, and the objective is the whole reward.

**init.**
1. Builds the grass field (`GrassField`, [life.h](../../../src/logic/sandbox/life.h)) from the life params' `grass` block, the arena and the world seed from [WorldInfo](../components/WorldInfo.md).
2. Installs the contact listener on the world's Jolt `PhysicsSystem`.
3. Adds four static walls just outside the square of half side `arena` (boxes 2 m thick, 6 m high, friction 0.3, static layer).
4. With `draw`: adds one flat box entity (`Transform`, `WorldShape`, `ModelRef`) for every 5 m tile that is mostly grass, darker where the grass is taller.
5. `populate`: removes any animals, resets the species counters and spawns `start` animals of each species. Spawns happen at free places within 85% of the arena (40 attempts to stay 1.5 lengths + 2 m from the others), with random headings, alternating sex, and adult ages.
6. Logs one debug line per species.

**spawnSandboxAnimal** (also used for births and arrivals) creates an entity with:
- [SandboxAnimal](../components/SandboxAnimal.md): group from `next_group`, sex, and age. An adult with age < 0 gets a random age between `adult` and `old / 2` and 0.6..1 energy. A newborn gets age 0 and `newborn_energy`. Its stage is set from its age.
- [AnimalBot](../components/AnimalBot.md): the body of the stage, the walker params, the ranges, kinematic in puppet mode, `orders`, and `neck_may_touch`. The environment parameters are applied (`applyAnimalEnvParams`). The ragdoll is built in its own collision group on the animal layer and stood at the place.
- Outside puppet mode, the walker's [AgentIO](../components/AgentIO.md): `Animal_<id>`, the stacked observation `StackingSensor_size2_VectorSensor_size<frame>`, and the `nogail_order` vector sensor.

It also creates a second entity for the mind: [SandboxMind](../components/SandboxMind.md) (with a random phase in `0..mind_every-1`) and an `AgentIO` (`Action_<id>`, `MindObs::size_total` = 39 observations, 4 continuous actions, one branch of 5 modes, and an `Interests` buffer of `interests` rows x 12). With `draw` it makes the shapes.

**tick.** Runs every fixed tick. Its work at the start of a window happens only when `WorldClock::tick % decision_period == 0`, the same tick as the Act phase:
1. `applyEnv`: `lifeScale`, `walkerShare` and `rewardScale` from [AgentEnvParams](../components/AgentEnvParams.md), falling back to the file's values. The life scale is at least 0.01.
2. Dead animals whose death was reported: destroys the mind entity, removes the walker's `AgentIO` from the animal, and makes the ragdoll limp with a zero drive (not in puppet mode). Removes the animal (ragdoll, shapes, entity) once its meat is gone or it has rotted for `rot x life_scale` seconds.
3. Animals marked `restand` (after a fall, or after the growth that was due): stood up where they are, facing where they faced. When growing, the ragdoll is rebuilt with the next body and the shapes remade. After a fall, the animal is stunned for `stun` seconds. The command is reset, `previous_frame` cleared, the walker episode restarted, and the walker's `AgentIO` `done`/`truncated`/`action` cleared.
4. Births: a pregnant female whose gestation reached `gestation x life_scale`, with her species under `max`, gives birth at 1.2 lengths to a random side, clamped to 95% of the arena. The mother pays `birth_cost`. Both parents get +1 objective and a birth in their window. The young is spawned at age 0.
5. Arrivals: while a species has fewer than `min` alive, an adult is spawned on the border (92% of the arena), facing the middle. `spawned` is counted.
6. With `heuristic`: every mind with `requested` set and not `done` is answered by `sandboxHeuristic`, which clears `requested` and `stats`. When the scene also has [Policies](Policies.md), this covers the behaviours it has no model for.
7. For every living animal, `mindOrders` turns the mind's last action into orders:
   - Speed: `max(a0, 0) x top_speed x walk_speed`.
   - Turn: `a1 / (turn_radius x length)`.
   - Head offsets: from `a2`, `a3`.
   - Mode: from the discrete branch, clamped.
   - A stunned animal rests with its head straight. Mate and Rest stand still. Feed is capped at half `feed_speed`.
   - Outside puppet mode, the command's yaw snaps back to the trunk's yaw when the two differ by more than 0.5 rad.
   - Then outside puppet mode it calls `driveAnimalBot` with the walker's action and strength `weak + (1 - weak) x health`. In puppet mode it only counts the decision.

Every tick, for every living animal:
- The command eases toward the wanted speed and turn (rate 2/s), and the yaw advances by `turn x speed x dt`.
- In puppet mode, the origin slides along the command (clamped to 97% of the arena) and every segment is set to the standing pose there (`SetPositionAndRotation`, no activation).

**finish.** Removes every animal (ragdolls, agents, shapes), unsets its contact listener if it is still the installed one, and removes and destroys the walls.

**Without the context:** `finish` returns early when no `Sandbox` exists. `tick` assumes `preinit` ran.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `life` | `agents/params/life.params.json` | Life params file under resources (`life_dense`, `life_hunters` exist) |
| `rewards` | `agents/rewards` | Folder of `<species>.rewards.json` under resources |
| `puppet` | `false` | Kinematic bodies slid along their commands; no walker agents; a muzzle held on a trunk in Attack mode wounds |
| `heuristic` | `false` | Scripted minds answer the minds nothing else answered |
| `draw` | `false` | Shape entities for `WorldView`, and grass tiles |
| `arena` | file (100) | Half side of the square, m |
| `species` | none | `{ "<id>": { field: value } }` merged into the file's species blocks |
| `only` | none | `[ids]`: keep only these species |

The template `common/sandbox_world.json` maps the scene variables `life`, `rewards`, `arena`, `puppet`, `heuristic` and `draw` onto these.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SandboxAnimal](../components/SandboxAnimal.md) | create, readwrite, destroy | init, tick, finish | The animals' life state |
| [AnimalBot](../components/AnimalBot.md) | create, readwrite, destroy | init, tick, finish | Ragdoll, command, head, mode, drives |
| [AgentIO](../components/AgentIO.md) | create, read, readwrite, remove, destroy | init, tick, finish | Walker and mind agents. Minds' actions are read; with `heuristic` they are answered here |
| [SandboxMind](../components/SandboxMind.md) | create, read, destroy | init, tick, finish | Mind entities |
| [SandboxShape](../components/SandboxShape.md) | create, read, destroy | init, tick, finish | `draw` only |
| [Transform](../components/Transform.md) | create, destroy | init, tick, finish | `draw` only: shapes and grass tiles |
| [WorldShape](../components/WorldShape.md) | create, destroy | init, tick, finish | `draw` only |
| [ModelRef](../components/ModelRef.md) | create, destroy | init, tick, finish | `draw` only: colours |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Sandbox](../components/Sandbox.md) | create, readwrite | preinit, init, tick, finish | Everything about the sandbox |
| [AgentsReset](../components/AgentsReset.md) | create | preinit | Marks a world of component agents |
| [AgentEnvParams](../components/AgentEnvParams.md) | read | preinit, init, tick | `lifeScale`, `walkerShare`, `rewardScale`; the walker's parameters at spawn |
| [WorldClock](../components/WorldClock.md) | read | tick | First tick of the window |
| [WorldRng](../components/WorldRng.md) | readwrite | init, tick | All randomness |
| [WorldInfo](../components/WorldInfo.md) | read | init | Grass seed |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | init, tick, finish | Contact listener, walls, ragdolls, puppet poses |
| [TerrainColliders](../components/TerrainColliders.md) | read | init, tick | Only tested for presence by `buildAnimalRagdoll` |

## Side effects

- Reads the life params file, `agents/params/animal.params.json`, every species' `animals/bodies/<id>.body.json` (generated: [docs/animals.md](../../animals.md)) and `rewards/<id>.rewards.json`. Hashes the life and reward files. Throws on a bad life file, an unknown species override, or a weapon segment the body lacks.
- Jolt: a contact listener on the world's `PhysicsSystem`, four static walls, and the ragdoll bodies and constraints of every animal (built, rebuilt on growth, destroyed on removal).
- Entities: animal and mind entities, and with `draw` shape and grass tile entities, created and destroyed as described.
- Randomness: `WorldRng` only, so a world is reproducible from its seed.
- Log: one debug line per species after init.

## Order and dependencies

The template `common/sandbox_world.json` lists the fixed lane as:

`RigidBody`, `TrainerActions@act`, `Sandbox`, `PhysicsStep`, `SandboxLife`, `SandboxObserve@observe`

- `TrainerActions@act` (in training) or [Policies@act](Policies.md) (in `sandbox_eval` and `sandbox_view`) must run before `Sandbox` on the act tick, so that the actions it reads are this window's.
- `PhysicsStep` must run after it, because the drives and puppet poses are set for the step.
- [SandboxLife](SandboxLife.md) reads the contacts its listener collected.
- [SandboxObserve](SandboxObserve.md) reports deaths, which this system then cleans up at the next window.

The world clock is 60 Hz physics and 30 Hz control (a window of 2 ticks). Scenes: `sandbox_train`, `sandbox_puppet`, `sandbox_heuristic`, `sandbox_eval`, `sandbox_view`. `SandboxWatch` (view) follows its animals.

## Tests

`SANDBOX.1` to `SANDBOX.10` in [tests/unit/sandbox.cpp](../../../tests/unit/sandbox.cpp) (skipped without the deer's and the wolf's bodies): the population, standing with zero actions, wounds in Attack mode, falls, deaths and carcasses, feeding, mating and growth, the mind's observation, the scripted minds, and the weapon. `MA.5` in [tests/protocol/multi_env.cpp](../../../tests/protocol/multi_env.cpp) drives `sandbox_train` with the mock trainer.
