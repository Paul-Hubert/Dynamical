# Disturbances

`DisturbancesSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Random pushes on the HumanBot walker during training, as Unity's walker had them.

## Behaviour

Only `tick`, every physics tick. It returns unless the walker is built, dynamic, randomising (`params.randomize` and not recording) and `params.pushing` is on. Then, with probability `push_chance` per tick:
- picks a segment uniformly,
- strength = `push_force` × `total_mass`,
- force = a random unit vector × strength × cbrt(u) (u uniform), with its y made positive,
- torque = another random unit vector × strength × cbrt(u'),
- adds them as an impulse and an angular impulse to that segment's body.

The params also hold `pulling`, `pull_chance` and `pull_force` (and their env keys), but no code applies pulls.

## Parameters

None. From `HumanBot::params`: `randomize`, `pushing`, `push_chance` (0.001), `push_force` (5), `total_mass`.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | params, bodies, flags |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | chance, segment, directions, magnitudes |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | `AddImpulse`, `AddAngularImpulse` |

## Side effects

Jolt impulses on one segment; random draws.

## Order and dependencies

After `AgentFactory`, before `PhysicsStep`. Scenes: `humanbot_world` and `humanbot_terrain_world` templates.

## Tests

No test targets pushes directly; [tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) S4.3 runs the training world with it in the list.
