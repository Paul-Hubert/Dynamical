# AnimalSoftGround

| | |
|---|---|
| Class | `dy::AnimalSoftGroundSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (`AnimalParams::soft_resistance` 3, `soft_lift` 0.25; env params `softResistance`, `softLift`) |
| Runs | world fixed lane, Every, before `PhysicsStep` (forces are integrated by the step) |

## Purpose

Soft ground (mud, snow, sand) for the physical animal: the hard ground lies `soft_depth` under the surface, and a body
inside the layer is held by a drag, full sideways, a part of it upwards, none downwards, so pulling a foot straight
out is the cheap way and feet sink to the hard ground.

## Behaviour

- **tick(h)**: nothing when the bot is not built, is kinematic, or this episode's `soft_depth` is 0. For every
  segment: its lowest point (`lowestPoint` of its shapes); `depth = soft_depth - (height over the hard ground)`; when
  positive, the force `softGroundForce(params, segment mass, walk_speed, depth / soft_depth, linear velocity, h)`:
  `k = soft_resistance * m g * inside / max(walk_speed, 0.05)`, force `(-k vx, vy > 0 ? -k soft_lift vy : 0, -k vz)`,
  each component capped to what stops the body within the step (`m / h * |v|`). Added with `AddForce`.
- The soft depth is drawn per episode by `resetAnimalBot` (from `GaitRanges::soft` and `low/high.soft_depth`, in
  heights of the animal) or fixed by the spawn's `soft_depth`; it is in the observation (header value 6).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | R | ctx get |
| `PhysicsWorld` | context | RW | `physicsWorld(reg)`: AddForce |

## Side effects

Adds forces to Jolt bodies.

## Interactions

After `AnimalDrive@act`, before `PhysicsStep`; uses the state `AnimalSync` read after the previous step. Listed in the
`animal_world` template.

## Tests and scenes

`AA.9` (`tests/unit/animal_agents.cpp`).
