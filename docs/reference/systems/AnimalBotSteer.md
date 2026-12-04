# AnimalBotSteer

`AnimalBotSteerSys` · [`src/logic/animals/steer.cpp`](../../../src/logic/animals/steer.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

The bridge between the host and the physical animal of each world (scene `player_deer`). The worlds are separate registries with their own physics, so the host gets a stand-in: one [`AnimalBotProxy`](../components/AnimalBotProxy.md) entity per world, with a `Transform` at the animal's model space under its trunk and an `AnimalPose` of its joints. An [`AnimalSteer`](../components/AnimalSteer.md) put on the proxy (by the rider) becomes the bot's `WalkCommand`, within the speeds and turns its policy was trained on.

## Behaviour

**Constructor**: `wander = (free == "wander")`.

**preinit**: creates the `AnimalSteer`, `AnimalBotProxy`, `Transform` storages.

**tick**: nothing without the `Worlds` context variable. For each world whose registry has a built, non-kinematic [`AnimalBot`](../components/AnimalBot.md):
1. Speeds: slowest = `ranges.speed[0] x walk_speed`; fastest = the run's top (`run_speed[1] x body.run_speed`) when the ranges run and the body has a run, else `speed[1] x walk_speed`.
2. Proxy creation (once per world, again if it was destroyed): an entity with `Transform` and `AnimalBotProxy` (world, species index in the library, walk speed, top speed). When the library has the species, also an `AnimalPose` and the `AnimalBodyBind` kept for the world.
3. `Transform`: rotation = the heading of the trunk segment (its rotation without its spawn rotation), upright; position = trunk position minus the rotated trunk spawn position.
4. `AnimalPose::world` (when the species is known): `skeletonFromSegments` from the bot's segment positions and rotations, expressed in the proxy's space. `local` and `skin` are not written.
5. Command, written into the world's bot:
   - with an `AnimalSteer` on the proxy, or when `free` is `stand`: speed = the steer's clamped to [0, fastest], raised to the slowest walk when over 0.05 m/s, else 0; turn = `1.5 x heading error / speed`, clamped to the tightest trained radius (walk or run, in body lengths); `wanted_speed`, `wanted_turn` set and `until` = never (no new draws).
   - with `free = wander` and no steer: if the command was held by this system (`until` == never), `until = time` so [AnimalTask](AnimalTask.md) draws again.

**finish**: destroys the proxy entities.

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `free` | `"stand"` | without a steer the animal stands (`stand`), or follows its task's draws (`wander`) |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, write, destroy | tick, finish | the proxy's pose |
| [AnimalBotProxy](../components/AnimalBotProxy.md) | create, destroy | tick, finish | the proxy |
| [AnimalPose](../components/AnimalPose.md) | create, write, destroy | tick, finish | joints of the ragdoll (world matrices) |
| [AnimalSteer](../components/AnimalSteer.md) | read | tick | what the rider asks |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | the worlds |
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | in each world's registry: state read, `command` written |
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | tick | species of the body |

## Side effects
- Writes into other registries (each world's `AnimalBot`).
- Creates one host entity per world; destroys them at finish.

## Order and dependencies
After `WorldStepper` (the worlds have stepped this frame). In `player_deer` it runs before `MountSteering`, so the steer written by the rider is applied the next frame. `Mountables` makes the proxy mountable. Scene: `player_deer`.

## Tests
No unit test. Capture `tests/capture/player_deer.capture.json` (spawn, touch, mounted, walk).
