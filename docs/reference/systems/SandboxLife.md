# SandboxLife

`SandboxLifeSys` · [`src/logic/sandbox/sandbox.cpp`](../../../src/logic/sandbox/sandbox.cpp) · scope World · renderer no · folder [src/logic/sandbox](../folders/src/logic/sandbox/README.md)

The rules of life of the sandbox, applied every fixed tick after the physics step. It handles falls, what moving costs, feeding, healing, gestation, growth, wounds, mating and deaths, and it regrows the grass. The functions with no world in them (`energyDrain`, `woundOf`, `GrassField`) are in [life.h](../../../src/logic/sandbox/life.h).

## Behaviour

`tick` adds `h` to `Sandbox::seconds` and takes the animals in entity order. Each step below runs over all of them before the next step starts.

1. **State and timers.** For every animal, `syncAnimalBot` reads its segments from Jolt into its [AnimalBot](../components/AnimalBot.md). A dead animal only rots (`rot += dt`). A living animal counts the tick in its walker episode, its window and the window's mode, and ages. Its `lived`, `attacked` and `since_fed` grow, and its stun runs down.
2. **Falls** (not in puppet mode, and not when it already fell or awaits standing up). When `AnimalBot::fallen()` reports a cause:
   - the animal is marked `fell`
   - `AnimalBot::killed`, `fall_cause` and `fall_segment` are set
   - it loses `fall_damage` health, counted in its window and in the species' falls

   The walker's episode ends at the Observe phase. The animal's life goes on.
3. **Energy.**
   - The power is the positive change of the bodies' mechanical energy (kinetic + potential) per second, smoothed over about a quarter of a second. A puppet instead uses `0.1 m g |v|`.
   - The species' `work` and `moved` counters add the power over the reference `0.1 m g v_walk`, and the distance.
   - `energyDrain` takes `basal x (rest_drain or 1 + work x power / reference)` per second, where `basal = 1 / (starve x life_scale)`.
4. **Feeding.** Happens in Feed mode when the trunk is at most `feed_speed` walk speeds, the animal is not stunned and its store is not full.
   - A grazer eats where the muzzle is: the grass must be over the stubble and the muzzle within 5 cm of its top. It eats up to `graze x dt` m from that cell. The gain is the full rate `dt / (feed x life_scale)` times the part of the wanted amount that was there.
   - A predator feeds on the first carcass with meat that one of its bodies is within `carcass_reach x (heights of both)` of the muzzle. It takes up to the full rate from the carcass's meat.
   - Feeding sets `feeding`, raises energy (capped at 1), counts the gain and the feeding tick, and resets `since_fed`.
5. **Healing and growth.** Health grows by `dt / (heal x life_scale)`, `rest_heal` times faster in Rest mode. Gestation advances. `grow` is set once the age passes the next stage's age.
6. **Wounds.**
   - In puppet mode, an animal in Attack mode (not stunned) whose muzzle is within half a length of a living animal's trunk takes `bite x dt / 2` health from it, a full health in two seconds at a bite of 1.
   - Otherwise it drains the contact events of the [Sandbox](Sandbox.md) system's listener and counts them in `Sandbox::contacts`. For each event, and each side as the attacker, a blow counts when:
     - both animals are alive and the attacker is not stunned
     - the attacker is in Attack mode
     - the attacker's body in contact is its head segment or its species' weapon segment

     The wound is `woundOf(impulse / victim mass)`: nothing under `wound_threshold`, then `bite x (change - threshold) / kill_impulse`. It counts in `Sandbox::blows` and in both animals' windows, and the attacker is remembered.
7. **Mating.** A female can mate when she:
   - is not pregnant and not stunned
   - is in Mate mode with at least `mate_energy`
   - is an adult (the last stage and `adult` age)

   She looks for the first male of her species in the same state within `mate_reach` of her body length. While they are together, her `mating` time grows and the male's copies it. At `mate_time x life_scale` she becomes pregnant by him, and both count a conception. Otherwise her `mating` runs down.
8. **Deaths.** Health at or under 0 kills the animal as `Killed`, whatever wounded it (falls too). An empty store kills it as `Starved`. Reaching `old x life_scale` ends it as `Old`. `die()`:
   - marks the animal dead, keeps its cause and leaves its death unreported
   - gives the carcass `meat x scale³` and cancels a pregnancy
   - updates the species' alive / lives / lifetime counters and the cause counters
   - takes 1 from its objective unless it died old
   - credits a kill to a living attacker that wounded it in the last 10 s
9. **Shapes.** With `draw`, every [SandboxShape](../components/SandboxShape.md) is moved onto its segment: its [Transform](../components/Transform.md) and a [PhysicsPose](../components/PhysicsPose.md), created on first use, with the previous pose for interpolation.
10. **Grass.** On the last tick of each second of simulation (`tick % round(1/dt) == round(1/dt) - 1`), the grass grows back by `1 / life_scale` of a second. A cell regains `tall / regrow` per second, up to its full height.

Nothing is destroyed here. A dead animal stays an entity with its ragdoll until [SandboxObserve](SandboxObserve.md) reports it and [Sandbox](Sandbox.md) removes its agents and later its carcass.

## Parameters

None. Everything comes from the [Sandbox](../components/Sandbox.md) context variable (the life params file and the `Sandbox` system's params).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SandboxAnimal](../components/SandboxAnimal.md) | readwrite | tick | Life state and window counters |
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | Segment states read back from Jolt; fall flags; mode and positions |
| [SandboxShape](../components/SandboxShape.md) | read | tick | `draw`: which animal |
| [WorldShape](../components/WorldShape.md) | read | tick | `draw`: segment and local offset |
| [Transform](../components/Transform.md) | write | tick | `draw`: shape pose |
| [PhysicsPose](../components/PhysicsPose.md) | create, readwrite | tick | `draw`: interpolation pair |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Sandbox](../components/Sandbox.md) | readwrite | tick | Params, species counters, grass, contacts and blows |
| [WorldClock](../components/WorldClock.md) | read | tick | dt and the once-a-second regrowth |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | Body states; the installed contact listener |

## Side effects

- Drains the mutex-guarded contact event list of the `Sandbox` system's Jolt listener. It reaches the listener through `PhysicsSystem::GetContactListener()`, so it relies on `Sandbox` having installed it.
- No randomness. No entity created or destroyed except the `PhysicsPose` of drawn shapes.

## Order and dependencies

Runs after `PhysicsStep`, so the states it reads are the step's, and before `SandboxObserve@observe` in the same tick. It needs the [Sandbox](Sandbox.md) system (the context variable and the contact listener). Template: `common/sandbox_world.json`.

## Tests

In [tests/unit/sandbox.cpp](../../../tests/unit/sandbox.cpp):
- `SANDBOX.2`: the basal energy drain
- `SANDBOX.3`: wounds in Attack mode only
- `SANDBOX.4`: falls
- `SANDBOX.5`: deaths and carcasses
- `SANDBOX.6`: grazing and carcass feeding
- `SANDBOX.7`: mating, gestation, growth
- `SANDBOX.10`: the weapon strikes

`LIFE.1` to `LIFE.5` cover `energyDrain`, `woundOf`, `GrassField` and `scaleAnimalBody`.
