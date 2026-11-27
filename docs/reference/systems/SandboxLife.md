# SandboxLife

| | |
|---|---|
| Class | `dy::SandboxLifeSys` (`src/logic/sandbox/sandbox.h`, `src/logic/sandbox/sandbox.cpp`) |
| Registered | `src/logic/sandbox/sandbox.cpp` (`registerSandbox`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, every tick, after `PhysicsStep` (bodies and contacts of this tick), before `SandboxObserve@observe` |

## Purpose

The rules of life applied to the bodies' new state: falls, energy, feeding, wounds, mating, ages, deaths, the grass.

## Behaviour

`tick(h)` (`dt = h`, `scale = life_scale`; `sb.seconds += h`; animals in entity order):

1. Per animal: `syncAnimalBot` (positions, velocities). A dead one only rots (`rot += dt`).
2. Live animals: walker ticks, window ticks, mode counts, `age`, `lived`, `attacked`, `since_fed` grow; `stun` counts down.
3. Fall (not puppets, not already fallen or restanding): `bot.fallen()` sets `fell`, `bot.killed`, cause and segment; health -=
   `fall_damage`; window and species counts.
4. Power: puppets `0.1 m g |v|`; walkers the positive change of the segments' mechanical energy (kinetic + potential) over the
   tick, smoothed over a quarter second. Species work / moved / ticks accumulated. Energy -= `energyDrain(life, scale, power,
   mass, walk_speed, resting) x dt`.
5. Feeding (Feed mode, trunk slower than `feed_speed`, not stunned, energy < 1): grazers eat grass at the muzzle when it is
   over the stubble and the muzzle within 5 cm of its top (`graze x dt` m of height, gain proportional to what was eaten at
   `dt / (feed x scale)`); predators eat from the first carcass with meat whose segment is within `carcass_reach x (heights)`
   of the muzzle. A gain sets `feeding`, energy, window gain, `since_fed = 0`.
6. Healing at `dt / (heal x scale)`, `rest_heal` times faster in Rest; gestation grows; `grow` when the age passes the next
   stage's age.
7. Wounds. Puppets: a muzzle in Attack mode within half the victim's length of its trunk takes `bite x dt / 2`. Walkers: the
   contact events of the tick (`Contacts::take`), each counted in `sb.contacts`; for both sides, an attacker alive, not
   stunned, in Attack mode, whose touching segment is its head or its weapon, deals `woundOf(params, life, impulse, victim
   mass)` (counted in `sb.blows`). The victim records `attacker` and `attacked = 0`.
8. Mating: a female adult in Mate mode with `mate_energy`, not pregnant or stunned, and a male of its species likewise within
   `mate_reach x length`: `mating += dt` for both; at `mate_time x scale` she is pregnant (father kept), conceptions counted.
   Without a partner `mating` decays.
9. Deaths: health <= 0 Killed (a kill credited to an attacker within 10 s), energy <= 0 Starved, age >= `old x scale` Old.
   `die` sets the carcass meat (`meat x stage scale³`), species counts, -1 objective unless Old.
10. With `draw`, the shapes follow their segments (`Transform`, `PhysicsPose`).
11. Once a simulated second, the grass grows by that time over the life scale.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Sandbox` | context | RW | ctx |
| `WorldClock` | context | R | ctx |
| `PhysicsWorld` | context | RW | ctx (contact listener events) |
| `SandboxAnimal` | component | RW | view, get |
| `AnimalBot` | component | RW | view, get |
| `SandboxShape`, `WorldShape` | component | R | view (draw) |
| `Transform` | component | W | view (draw) |
| `PhysicsPose` | component | RW | try_get, emplace (draw) |

## Side effects

Reads the ragdolls' Jolt state; drains the contact listener's event list.

## Interactions

`Sandbox` reacts at the next window to `dead`, `fell`, `grow`, pregnancies; `SandboxObserve` turns the window's counts into
signals and rewards.

## Tests and scenes

`tests/unit/sandbox.cpp` LIFE.1 to LIFE.3 (functions), SANDBOX.2 (basal drain), SANDBOX.3 (Attack mode wounds), SANDBOX.4
(falls), SANDBOX.5 (death, carcass), SANDBOX.6 (feeding), SANDBOX.7 (mating, birth, growth), SANDBOX.9, SANDBOX.10 (weapon).
