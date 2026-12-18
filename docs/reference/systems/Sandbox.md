---
title: "Sandbox"
kind: system
generated: tools/gen_reference.py
class: "SandboxSys"
scope: "World"
---
# Sandbox

The sandbox's world-start and window-start rules: loads the species, builds the arena walls, spawns animals (ragdoll + walker agent + mind agent), and each window removes carcasses, stands the fallen up, gives births and immigrants, and turns the minds' decisions into walk commands and the walkers' into joint drives.

| | |
|---|---|
| Kind | system |
| Class | `SandboxSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/sandbox/sandbox.h:230`](../../../src/logic/sandbox/sandbox.h#L230), [`src/logic/sandbox/sandbox.cpp:743`](../../../src/logic/sandbox/sandbox.cpp#L743), [`src/logic/sandbox/sandbox.cpp:747`](../../../src/logic/sandbox/sandbox.cpp#L747), [`src/logic/sandbox/sandbox.cpp:877`](../../../src/logic/sandbox/sandbox.cpp#L877) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `life` | string | "agents/params/life.params.json" | Library resource path of the rules of life (`LifeParams`: arena, grass, species blocks). Missing file throws. |
| `rewards` | string | "agents/rewards" | Library resource folder of `<species>.rewards.json` (`RewardProgram`); a missing file means no shaped terms. |
| `puppet` | bool | false | Kinematic bodies slid along their commands in the standing pose, no walker agents: a check of the rules and the minds. |
| `heuristic` | bool | false | At each window start the scripted minds (`sandboxHeuristic`) answer every mind that asked and was not answered. |
| `draw` | bool | false | Creates Transform + WorldShape + ModelRef entities per body (and grass tiles) for WorldView. |
| `arena` | float | (life file, 100) | Overrides the life params' `arena` (half side of the square, m). |
| `species` | object | {} | `{ "<id>": { field: value } }` merged into the life params' species blocks; an unknown id throws. |
| `only` | array | [] | Keeps only these species ids of the life params; an unknown id throws. |

## Functionality

The sandbox (docs/action-agents.md) is animals of several species living in one world, each a ragdoll (`AnimalBot` component) with two agents: its **walker** (`AgentIO` on the animal's entity, behaviour `Animal_<id>`, a decision every window) and its **mind** (`AgentIO` on a second entity with `SandboxMind`, behaviour `Action_<id>`, a decision every `mind_every` windows: speed, turn, head yaw and pitch, and a mode among Move, Feed, Attack, Mate, Rest).

**preinit** (sandbox.cpp:747) emplaces the `Sandbox` context variable and `AgentsReset`, reads `puppet`, `heuristic`, `draw`, loads the life params JSON (comments allowed) with the scene's `arena`, `species` and `only` overrides, parses it into `Sandbox::base` (with the file's SHA-256) and `params`, and applies the environment parameters (`applyEnv`: `lifeScale`, `walkerShare`, `rewardScale` from `AgentEnvParams`, life scale at least 0.01). For each species it loads `animals/bodies/<id>.body.json` (`loadAnimalBody`), arms it with its weapon (`armAnimalBody`: throws when `weapon_segment` names no body), builds the growth stages (when `young_scale` < 1: bodies scaled by `young_scale` from age 0 and by the mean of it and 1 from half the adult age, then the adult body from `adult`; else the adult alone), loads the walker params `agents/params/animal.params.json`, the default `GaitRanges`, the walker behaviour (the body's), the mind behaviour `Action_<id>`, and the reward program `<rewards>/<id>.rewards.json`.

**init** (sandbox.cpp:812) creates the `GrassField` (seeded from `WorldInfo::seed`), installs its own Jolt `ContactListener` (`SandboxSys::Contacts`, sandbox.cpp:701: every added or persisted contact between bodies of two different ragdoll groups, read from the body user data `group << 32 | segment`, is recorded with its estimated impulse under a mutex), adds four static box walls around the arena (3 m high, 1 m thick, friction 0.3), with `draw` adds a flat tile entity per 5 m square that is mostly grass, then `populate`s: `start` animals of each species at free places (`freePlace`: up to 40 random tries keeping 1.5 body lengths + 2 m from others), random yaws, adults of random age, alternate sexes. It logs one debug line per species.

`spawnSandboxAnimal` (sandbox.cpp:334) creates the animal's entity with `SandboxAnimal` (group from `next_group`, sex, age, energy, growth stage), `AnimalBot` (body of its stage, walker params with the environment parameters applied, `kinematic` = puppet, `orders` on, ragdoll built with its collision group and the animal layer, stood at the place), the walker `AgentIO` (not in puppet worlds: observation 2 stacked frames, sensor `nogail_order`), and the mind entity (`SandboxMind` with a random phase, `AgentIO` with 39 observations `MindObs`, 4 actions, a branch of 5 modes, buffer `Interests` of `interests` rows x 12).

**tick**, on the first tick of a window (sandbox.cpp:884): applies the environment parameters again; for every animal that died and whose terminal steps went out (`reported`) destroys the mind entity, removes the walker's AgentIO and makes the ragdoll limp (zero drive), and removes the carcass when its meat is gone or it rotted (`rot * life_scale`); stands up again every living animal marked `restand` where it is (growing to the next stage's body by rebuilding the ragdoll when `grow`, otherwise stunned for `stun` s), resetting its walker episode; gives birth for every pregnant female whose gestation is over while the species is under `max` (newborn beside her, the mother pays `birth_cost`, both parents get +1 objective and a birth); brings adults in at the arena's edge, facing the middle, for every species under `min`; with `heuristic`, answers every mind that asked with `sandboxHeuristic`; and finally for every living animal turns its mind's action into orders (`mindOrders`: speed = max(action0, 0) x `top_speed` walk speeds, turn = action1 / (`turn_radius` x length), head offsets, mode; Rest while stunned; no speed in Mate or Rest, at most half the feed speed in Feed; the command yaw snaps to the trunk's yaw when it drifted more than 0.5 rad) and its walker's action into joint drives (`driveAnimalBot`, strength `weak + (1 - weak) x health`). In puppet worlds the walker's step is skipped (decision counters only).

Every tick, for every living animal, the walk command eases toward what was asked (`speed`, `turn` at 2/s) and its yaw turns by `turn x speed x dt`; a puppet's origin slides along it (clamped to 97% of the arena) and its bodies are set in the standing pose there (`placePuppet`).

**finish** removes every animal (ragdolls, mind entities, shapes), uninstalls the contact listener and removes and destroys the walls.

Used in `sandbox_train`, `sandbox_puppet`, `sandbox_heuristic`, `sandbox_eval`, `sandbox_view` (all through the template `sandbox_world` of `resources/scenes/common/sandbox_world.json`: 60 Hz physics, 30 Hz control).

## Lifecycle

### `preinit`

Sandbox and AgentsReset context variables; life params with overrides and environment parameters; species bodies, stages, walker params, reward programs.

### `init`

Grass field, contact listener, arena walls, grass tiles (draw), the starting animals.

### `tick`

Window start: carcasses, re-standing and growth, births, immigrants, scripted minds, minds' orders, walkers' drives. Every tick: commands ease and turn; puppets slide.

### `finish`

Removes the animals, the contact listener and the walls.

## Expected behaviour

- A species never stays under its `min` at a window start: adults are brought in at the edge.
- No birth while the species has `max` animals alive.
- A dead animal keeps its agents until their terminal steps went out (`reported`), then becomes a limp carcass that leaves when eaten or rotten.
- An animal's entity is kept across walker episodes (falls, growth): only the mind and walker AgentIOs change state.
- Throws `std::runtime_error` at preinit for a missing life file, an unknown species id in `species` / `only`, or a weapon segment the body lacks.

## Ordering

Template order: `RigidBody`, `TrainerActions@act` (or `Policies@act`), `Sandbox`, `PhysicsStep`, `SandboxLife`, `SandboxObserve@observe`. After the Act phase (it reads the actions of the window), before `PhysicsStep` (drives and puppet poses must be set before the step). `SandboxLife` reads the contacts its listener records during the step.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SandboxAnimal`](../components/SandboxAnimal.md) | **RW** (readwrite) | view, get, emplace, destroy_entity, create_entity | life state; created by spawn, destroyed with a carcass |
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | view, get, emplace, destroy_entity | ragdoll build / destroy / stand, command, mode, head, drives, limp |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | view, get, try_get, emplace, remove, destroy_entity | walker agent on the animal (emplaced, removed at death, action read for drives, done/action cleared on re-stand); mind agent on the mind entity (configured, action read for orders, answered by the heuristic) |
| [`SandboxMind`](../components/SandboxMind.md) | **RW** (readwrite) | view, create_entity, emplace, destroy_entity | mind entity created with the animal, destroyed at its death |
| [`SandboxShape`](../components/SandboxShape.md) | **RW** (readwrite) | view, create_entity, emplace, destroy_entity | draw: the drawn bodies of an animal, replaced when it grows |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: shape and grass tile entities (shapes destroyed with their animal or replaced when it grows) |
| [`WorldShape`](../components/WorldShape.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: shape and grass tile entities |
| [`ModelRef`](../components/ModelRef.md) | **W** (write) | create_entity, emplace, destroy_entity | draw: colour of shapes and tiles |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sandbox`](../components/Sandbox.md) | **RW** (readwrite) | emplace, get, find | params, species, grass, by_group, counters |
| [`AgentsReset`](../components/AgentsReset.md) | **W** (write) | find, emplace | emplaced in preinit when missing |
| [`AgentEnvParams`](../components/AgentEnvParams.md) | **R** (read) | find | lifeScale, walkerShare, rewardScale; the walker params through `applyAnimalEnvParams` |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | places, yaws, sexes, ages, mind phases, birth side |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | window start |
| [`WorldInfo`](../components/WorldInfo.md) | **R** (read) | find, get | seed of the grass field |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | contact listener, walls, ragdoll bodies and constraints |
| [`TerrainColliders`](../components/TerrainColliders.md) | **R** (read) | contains | through `buildAnimalRagdoll` (linear cast motion when present) |

## Side effects

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

## Scenes

| Scene | Lane |
|---|---|
| `sandbox_eval` | world |
| `sandbox_heuristic` | world |
| `sandbox_puppet` | world |
| `sandbox_train` | world |
| `sandbox_view` | world |

## Tests

- SANDBOX.* tests/unit/sandbox.cpp
- LIFE.* tests/unit/sandbox.cpp
- EXPR.* tests/unit/sandbox.cpp

## See also

- [docs/action-agents.md](../../action-agents.md)

