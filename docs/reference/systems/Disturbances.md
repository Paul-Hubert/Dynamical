# Disturbances

| | |
|---|---|
| Class | `dy::DisturbancesSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none (params file / env: `pushing`, `pushChance`, `pushForce`, `randomize`) |
| Runs | world fixed lane, every tick, after `DriveTargets@act`, before `PhysicsStep` |

## Purpose

Random pushes on the walker during training, as Unity's pushing option.

## Behaviour

Does nothing unless the ragdoll is built and dynamic, the episode randomises (`randomize` and not `recording`) and
`pushing` is on. Each tick, with probability `pushChance`: picks a uniformly random segment; strength =
`pushForce x totalMass`; force = random unit vector x strength x cbrt(u) with its y made positive; torque = another
random unit vector x strength x cbrt(u). Applies them as an impulse and an angular impulse to that segment.
`pulling` / `pullChance` / `pullForce` are parsed but not used here.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | get |
| `WorldRng` | context | RW | five draws per push, one per tick otherwise |
| `PhysicsWorld` | context | RW | `AddImpulse`, `AddAngularImpulse` |

## Side effects

Impulses on one Jolt body. Advances the world RNG every tick it is active (a run with pushing on draws differently).

## Interactions

Before `PhysicsStep`. Needs `AgentFactory`.

## Tests and scenes

No dedicated test; runs in every `humanbot_world` episode of `tests/unit/humanbot.cpp` (S4.3) with pushing as the params say.
