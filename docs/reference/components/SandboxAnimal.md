---
title: "SandboxAnimal"
kind: component
generated: tools/gen_reference.py
header: "src/logic/sandbox/sandbox.h:99"
registered_as: ""
---
# SandboxAnimal

An animal of the sandbox, on the entity of its AnimalBot (ragdoll) and, while it lives, its walker's AgentIO.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/sandbox/sandbox.h:99`](../../../src/logic/sandbox/sandbox.h#L99) |

## Description

Life state of one animal: durations in seconds, energy and health 0..1 (full store / full health). `Cause`: Alive, Starved, Killed, Old. `Window` accumulates what happened since the mind's last decision (the reward signals).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `species` | `int` | 0 | index in `Sandbox::species` |
| `group` | `uint32_t` | 0 | ragdoll collision group, unique in the world |
| `mind` | `entt::entity` | null | entity of its action agent |
| `male` | `bool` | false |  |
| `age` | `float` | 0 | s |
| `energy` | `float` | 1 | of a full store |
| `health` | `float` | 1 |  |
| `stage` | `int` | 0 | growth stage |
| `pregnant` | `bool` | false |  |
| `gestation` | `float` | 0 | s |
| `father` | `entt::entity` | null |  |
| `mating` | `float` | 0 | s together with a partner |
| `stun` | `float` | 0 | s left standing after a fall |
| `since_fed` | `float` | 0 | s |
| `lived` | `float` | 0 | s in this world |
| `offspring` | `int` | 0 |  |
| `feeding` | `bool` | false | fed this tick |
| `dead` | `bool` | false | a carcass |
| `cause` | `int` | Alive | Cause of death |
| `reported` | `bool` | false | its agents' terminal steps went out |
| `meat` | `float` | 0 | a carcass: full stores of an adult of its species left |
| `rot` | `float` | 0 | s since death |
| `attacker` | `entt::entity` | null | who wounded it last |
| `attacked` | `float` | 1e9 | s since |
| `walker_ticks` | `int` | 0 | ticks in the walker's episode |
| `walker_fresh` | `bool` | true | next walker observation starts an episode |
| `fell` | `bool` | false | fell this window |
| `restand` | `bool` | false | stood up again at the next window (fall, growth) |
| `grow` | `bool` | false | a new size is due |
| `share` | `float` | 0 | of the mind's last reward, for the walker's next step |
| `mechanical` | `double` | 0 | J, energy of the bodies |
| `mechanical_valid` | `bool` | false |  |
| `power` | `float` | 0 | W, positive mechanical power smoothed |
| `window` | `SandboxAnimal::Window` | {} | energy_gain, energy_spent, damage_taken, damage_dealt, kills, births, falls, feeding, ticks, conceptions, modes[5], from (trunk position) |
| `nearest` | `float[5]` | -1 | predator, prey, mate, carcass, grass distances at the mind's last decision; < 0 none |
| `objective` | `float` | 0 | births and death to pay with the mind's next decision |
| `lifetime_reward` | `float` | 0 | sum of the mind's rewards |

## Lifecycle

Created by `spawnSandboxAnimal` (populate, births, immigrants); turned into a carcass by death; the entity is destroyed by `Sandbox` when the carcass is eaten or rotten, or by a RESET / finish.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SandboxHeuristic](../systems/SandboxHeuristic.md), [SandboxWatch](../systems/SandboxWatch.md) |
| **RW** readwrite | [Sandbox](../systems/Sandbox.md), [SandboxLife](../systems/SandboxLife.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | view, get, emplace, destroy_entity, create_entity | life state; created by spawn, destroyed with a carcass |
| [SandboxHeuristic](../systems/SandboxHeuristic.md) | system | World | **R** | try_get | species of the mind's animal |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **RW** | view, get | every life field; death, meat, rot, mating, window counters |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | view, get, create_entity, emplace, destroy_entity | window counters, objective, share, nearest distances, walker episode flags, reported, restand; every animal destroyed and spawned again by `populate` on a RESET |
| [SandboxWatch](../systems/SandboxWatch.md) | system | Host | **R** | view, get, try_get | World 0: `dead`, `species` index. |

## Side effects of those systems

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxHeuristic](../systems/SandboxHeuristic.md)

_None._

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SandboxWatch](../systems/SandboxWatch.md)

_None._

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/sandbox_host.cpp:59`](../../../src/train/sandbox_host.cpp#L59) | **R** | eval replay and summary |
| [`src/view/sandbox_watch.cpp:31`](../../../src/view/sandbox_watch.cpp#L31) | **R** | viewer: picks an animal to follow |

