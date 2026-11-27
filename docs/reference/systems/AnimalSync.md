# AnimalSync

| | |
|---|---|
| Class | `dy::AnimalSyncSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, Every, right after `PhysicsStep`; before `AnimalTask`, `AnimalTermination`, `AnimalChecks` and the observe systems, which read the state it copies |

## Purpose

Copies the ragdoll's state out of Jolt after each step and moves the drawn shapes.

## Behaviour

- **tick(h)**: nothing when the bot is not built. `syncAnimalBot`:
  1. `readAnimalState`: position, rotation, linear and angular velocity of every segment body.
  2. `origin_velocity = (position - origin_previous) / h` when the history is valid, else 0 (after a teleport of the
     kinematic walk); `origin_previous = position`; `history_valid = true`.
  3. `tick++`, `window_ticks++`.
- With `draw`, every `WorldShape` + `Transform`: the shape's world pose from its segment; `PhysicsPose` (emplaced when
  missing) keeps the previous and current pose for interpolation by the viewer; `Transform` is set to it.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get |
| `PhysicsWorld` | context | R | `physicsWorld(reg)`: positions, velocities |
| `WorldShape` | component | R | view |
| `Transform` | component | W | view |
| `PhysicsPose` | component | RW | try_get, emplace |

## Side effects

None outside the registry.

## Interactions

After `PhysicsStep`. Origin velocities are what the observation and the rewards use (they follow the kinematic walk
too, where Jolt velocities do not).

## Tests and scenes

`AA.3`, `AA.4`, `AA.6` (`tests/unit/animal_agents.cpp`).
