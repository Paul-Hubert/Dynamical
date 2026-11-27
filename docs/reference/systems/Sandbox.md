# Sandbox

| | |
|---|---|
| Class | `dy::SandboxSys` (`src/logic/sandbox/sandbox.h`, `src/logic/sandbox/sandbox.cpp`) |
| Registered | `src/logic/sandbox/sandbox.cpp` (`registerSandbox`) — scope World, needs renderer no |
| Params | `life` (string, `"agents/params/life.params.json"`): resources path of the life params; `rewards` (string, `"agents/rewards"`): folder of `<species>.rewards.json`; `puppet` (bool, false); `heuristic` (bool, false); `draw` (bool, false); overrides of the life params: `arena` (float), `species` (object `{ "<id>": { key: value } }` merged into each species block), `only` (list of ids kept) |
| Runs | world fixed lane, every tick (no `@` suffix), after `RigidBody` and `TrainerActions@act` (the actions of this window), before `PhysicsStep` (template `common/sandbox_world.json`) |

## Purpose

The sandbox world (docs/action-agents.md): deer, wolves (and men with spears in `life_hunters`) living in one arena. Each
animal is an `AnimalBot` ragdoll with two agents, its walker (`AgentIO` on the animal, behaviour of its body, every window)
and its mind (`AgentIO` on a second entity, `Action_<id>`, every `mind_every` windows). This system sets the world up,
manages populations at window starts, and turns the agents' actions into the ragdolls' commands and drives.

## Behaviour

- **preinit**:
  1. Emplaces the `Sandbox` context variable, and `AgentsReset` if missing (so the host's RESET reaches the world); reads
     `puppet`, `heuristic`, `draw`.
  2. Opens the life params file (throws `"Sandbox: cannot open ..."`), applies `arena`, `species` (unknown species throws),
     `only`; `LifeParams::parse` (throws on unknown keys or inconsistent values), file hash; `params = base`, then the
     environment parameters `lifeScale`, `walkerShare`, `rewardScale` (`AgentEnvParams`, `life_scale` at least 0.01).
  3. Per species: the adult body `animals/bodies/<id>.body.json` armed with its weapon (`armAnimalBody`; a named
     `weapon_segment` that does not exist throws); with `young_scale < 1`, two smaller stages (`young_scale` from age 0, the
     mean of it and 1 from half the adult age) built with `scaleAnimalBody`, then the adult from `adult`. Walker params
     `agents/params/animal.params.json`, default `GaitRanges`, walker behaviour = the body's, mind behaviour `Action_<id>`,
     `RewardProgram::load` of the reward file (none: no shaped terms).
- **init**: the grass field (`GrassField` from the params, arena and `WorldInfo::seed`); installs the `Contacts` contact
  listener on the physics system; four static walls 3 m high around the arena; with `draw`, a flat tile entity per 5 m square
  mostly covered by grass (`Transform`, `WorldShape`, `ModelRef`); `populate` (below); a debug log per species.
- **populate**: removes every animal, resets the counters, spawns `start` animals per species at free places (no animal within
  1.5 lengths + 2 m, 40 attempts, within 85 % of the arena), random yaw, adults of random age, alternating sex.
- **spawnSandboxAnimal**: entity with `SandboxAnimal` (group, sex, age, energy, stage), `AnimalBot` (body of its stage,
  `kinematic = puppet`, `orders`, env params, `buildAnimalRagdoll` with its group colliding with other animals,
  `standAnimalBot`, a `WalkCommand` facing `yaw`); unless puppet, the walker's `AgentIO` (stacked observation, `nogail_order`
  vector); a mind entity with `SandboxMind` (random phase) and `AgentIO` (39 observations, 4 actions, a 5-way mode branch, an
  `Interests` buffer of `interests` rows of 12); shapes when `draw`.
- **tick(h)**, on the first tick of a window (`clock.tick % decision_period == 0`):
  1. Environment parameters re-applied.
  2. Dead animals whose terminal steps went out (`reported`): mind entity destroyed, walker `AgentIO` removed, the ragdoll
     made limp (zero drive); the carcass leaves when its meat is gone or it rotted for `rot x life_scale`.
  3. Animals with `restand`: stood up where they are, facing as they faced; with `grow`, rebuilt at the next stage's body;
     after a fall, `stun` seconds. Command, previous frame, walker episode and AgentIO flags reset.
  4. Births: a pregnant female at the end of gestation, species under `max`: a newborn beside her (1.2 lengths, clamped to
     95 % of the arena), she pays `birth_cost`, +1 objective for her and the father if alive.
  5. A species under `min` gets adults at the edge of the arena, facing the middle (`spawned`).
  6. With `heuristic`: `sandboxHeuristic` for every mind that asked and was not answered.
  7. For every live animal, `mindOrders`: speed (negative stands), turn over `turn_radius x length`, head yaw / pitch, mode
     (stunned: Rest, head straight; Mate / Rest: speed 0; Feed: at most half `feed_speed`); the command's yaw snaps back to
     the trunk when they are over 0.5 rad apart. Puppets count a decision; walkers are driven with `driveAnimalBot` at
     strength `weak + (1 - weak) x health`.
- **every tick**: commands ease toward the asked speed and turn (rate 2/s) and turn the heading; puppets slide their origin
  along it (clamped to 97 % of the arena) and are placed in their standing pose (`placePuppet`).
- **finish**: removes every animal, the contact listener and the walls.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Sandbox` | context | RW | ctx emplace |
| `AgentsReset` | context | W | ctx emplace |
| `PhysicsWorld` | context | RW | ctx (listener, walls, puppets) |
| `WorldClock` | context | R | ctx |
| `WorldInfo` | context | R | ctx find |
| `WorldRng` | context | RW | ctx |
| `AgentEnvParams` | context | R | ctx find |
| `TerrainColliders` | context | R | ctx contains (`buildAnimalRagdoll`) |
| `SandboxAnimal` | component | RW | create, emplace, view, get, destroy |
| `AnimalBot` | component | RW | emplace, view, get |
| `AgentIO` | component | RW | emplace, remove, get, try_get |
| `SandboxMind` | component | RW | create, emplace, view, destroy |
| `SandboxShape` | component | RW | emplace, view, destroy (draw) |
| `WorldShape`, `ModelRef`, `Transform` | component | W | emplace (draw) |

## Side effects

- Reads the life params, the walker params, every species' body file and reward file; throws `std::runtime_error` on a missing
  life file or a malformed one.
- Jolt: four static walls, a `ContactListener` (records impulses between bodies of different animal groups), ragdolls created
  and destroyed, puppets placed every tick.
- Creates and destroys animal and mind entities; debug log per species at init.

## Interactions

- `TrainerActions@act` or `Policies` write the `AgentIO` actions it reads; `SandboxLife` (after `PhysicsStep`) reads the
  contacts and applies the rules; `SandboxObserve@observe` writes rewards and observations and sets `reported`, `restand`,
  `grow` that this system acts on at the next window.
- `WorldsEnvironment` gathers the `AgentIO` components.

## Tests and scenes

`tests/unit/sandbox.cpp` SANDBOX.1 to SANDBOX.10 (skipped without the deer's and the wolf's bodies), LIFE.4; protocol MA.5
(`tests/protocol/multi_env.cpp`). Scenes `sandbox_train`, `sandbox_puppet`, `sandbox_heuristic`, `sandbox_eval`,
`sandbox_view` (all through `common/sandbox_world.json`).
