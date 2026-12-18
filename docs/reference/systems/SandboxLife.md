---
title: "SandboxLife"
kind: system
generated: tools/gen_reference.py
class: "SandboxLifeSys"
scope: "World"
---
# SandboxLife

The sandbox's rules of life, every tick after PhysicsStep: reads the ragdolls, detects falls, spends and gains energy, feeds, wounds from the recorded contacts, mates, kills, and regrows the grass.

| | |
|---|---|
| Kind | system |
| Class | `SandboxLifeSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/sandbox/sandbox.h:249`](../../../src/logic/sandbox/sandbox.h#L249), [`src/logic/sandbox/sandbox.cpp:1032`](../../../src/logic/sandbox/sandbox.cpp#L1032) |

## Functionality

Every fixed tick, for every animal in entity order (sandbox.cpp:1032):

* `syncAnimalBot` reads the ragdoll's segment states from Jolt and derives the origin velocities. A dead animal only rots (`rot += dt`).
* Counters: walker ticks, window ticks and mode counts, age, lived, time since attacked and fed; `stun` counts down.
* **Falls** (not in puppet worlds): `AnimalBot::fallen` says why and which segment; the animal is marked `fell`, the bot `killed` (its walker episode ends), loses `fall_damage` health, counts a fall.
* **Work**: positive mechanical power, the positive change of the segments' kinetic + potential energy per second smoothed over a quarter second (a puppet: 0.1 m g |v|); summed in the species' `work`, `moved`, `ticks` counters. Energy drains by `energyDrain` (src/logic/sandbox/life.cpp:101): the basal rate `1 / (starve x life_scale)` times (1, or `rest_drain` in Rest mode, plus `work x power / (0.1 m g v_walk)`).
* **Feeding** in Feed mode, slow enough (`feed_speed` walk speeds), not stunned, not full: a grazer eats grass under its muzzle when it stands above the stubble and the muzzle is within 5 cm of its top (`GrassField::eat` of `graze x dt` m, gain proportional to what was eaten at `dt / (feed x life_scale)` a second); a predator feeds on the first carcass with meat one of whose segments is within `carcass_reach x (heights)` of its muzzle, taking meat. Feeding resets `since_fed`.
* Health heals at `1 / (heal x life_scale)` per second (`rest_heal` times faster in Rest); gestation runs; `grow` is set when the age reaches the next stage.

**Wounds**: in puppet worlds, a muzzle held in Attack mode within half a body length of another's trunk takes `bite x dt / 2` health a tick. Otherwise every contact event recorded by `SandboxSys::Contacts` during the step (the listener is taken from `PhysicsSystem::GetContactListener`) is counted in `Sandbox::contacts`; for each side, an attacker that is alive, not stunned, in Attack mode, whose touching segment is its head or its weapon, wounds the victim by `woundOf` (impulse over the victim's mass past `wound_threshold`, over `kill_impulse`, times `bite`), counted in `blows`, the victim remembering its attacker.

**Mating**: a female adult in Mate mode, not pregnant or stunned, with `mate_energy`, and a male of her species likewise within `mate_reach` body lengths accumulate time together; at `mate_time x life_scale` she becomes pregnant (father remembered) and both count a conception. Time apart decays the counter.

**Deaths**: health <= 0 is Killed (credited to the attacker when attacked within 10 s), energy <= 0 Starved, age >= `old x life_scale` Old. `die` makes a carcass (`meat x scale^3`), updates the species' counters, and adds -1 to the objective unless old.

With `draw`, the shape entities follow their segments (`moveShapes`). Once a simulated second the grass grows by that second over the life scale.

## Lifecycle

### `tick`

Sync, falls, energy, feeding, healing, wounds, mating, deaths, shapes, grass.

## Expected behaviour

- Energy and health stay at most 1; an animal dies on the tick either reaches 0.
- Only a head or a weapon in Attack mode wounds; contacts within one ragdoll are ignored.
- A fall costs `fall_damage` health and ends the walker's episode, not the life.
- Old age ends a life without the -1 objective.

## Ordering

After `PhysicsStep` (reads the stepped bodies and the contacts recorded during the step), before `SandboxObserve@observe`. Requires `Sandbox` to have installed its contact listener.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SandboxAnimal`](../components/SandboxAnimal.md) | **RW** (readwrite) | view, get | every life field; death, meat, rot, mating, window counters |
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | view, get | `syncAnimalBot` (segment states, velocities, tick counters); `killed`, `fall_cause`, `fall_segment`; reads mode and body |
| [`SandboxShape`](../components/SandboxShape.md) | **R** (read) | view | draw: which animal a shape follows |
| [`WorldShape`](../components/WorldShape.md) | **R** (read) | view | draw: segment and local pose of a shape |
| [`Transform`](../components/Transform.md) | **W** (write) | view | draw: pose of a shape |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | try_get, emplace | draw: interpolation poses of the shapes |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sandbox`](../components/Sandbox.md) | **RW** (readwrite) | get | seconds, grass (eaten, grown), species counters, contacts, blows, by_group |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | once-a-second grass growth |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | find, emplace | segment states; the contact listener |

## Side effects

- Consumes the contact events recorded by the Jolt listener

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

