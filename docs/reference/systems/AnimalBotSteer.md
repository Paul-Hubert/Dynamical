# AnimalBotSteer

| | |
|---|---|
| Class | `dy::AnimalBotSteerSys` (`src/logic/animals/steer.h`, `src/logic/animals/steer.cpp`) |
| Registered | `src/logic/animals/steer.cpp` (`registerAnimalSteer`) — scope Host, needs renderer no |
| Params | `free` (string, `stand`; `wander`): what the animal does when no one steers its proxy |
| Runs | host pre, after `WorldStepper` (which steps the worlds) and before the systems that meet the proxy (`Mountables`, `Mounting`, `MountSteering`, `RiderSeat`) (scene `player_deer`) |

## Purpose

The host's stand-in for the physical animal of each world (a ragdoll driven by its policy in a registry of its own):
one `AnimalBotProxy` entity per world whose `AnimalBot` is built and not kinematic, placed where the animal is, with
its joints, and the link back: an `AnimalSteer` on the proxy becomes the animal's `WalkCommand`.

## Behaviour

- **preinit**: storages of `AnimalSteer`, `AnimalBotProxy`, `Transform`.
- **tick(dt)**: nothing without a `Worlds` context variable. Per world `w` with a built, dynamic `AnimalBot`:
  1. Speeds: `slowest = ranges.speed[0] * walk_speed`; `fastest = ranges.run_speed[1] * run_speed` when the ranges and
     the body run, else `ranges.speed[1] * walk_speed`.
  2. The proxy is created when missing (or destroyed elsewhere): `Transform`, `AnimalBotProxy` (world, library index of
     the body's species or -1, walk speed, top speed = fastest). When the library has the species, its skeleton and
     `animalBodyBind` are kept and an `AnimalPose` is emplaced.
  3. `Transform`: rotation = the trunk's heading (its rotation relative to its spawn rotation) about +y; position =
     the trunk minus that rotation times the trunk's spawn position: the animal's model space, upright.
  4. `AnimalPose::world`: `skeletonFromSegments` (joints that are bodies take their body's pose, the others ride on
     their segment as in the standing pose), brought into the proxy's space. `local` and `skin` are not written.
  5. Command: with an `AnimalSteer` on the proxy, or when `free` is `stand`: speed = the asked speed clamped to
     [0, fastest], raised to `slowest` when over 0.05 m/s (no order between standing and the slowest walk was
     trained), else 0; turn (only when steered and moving) = `1.5 * heading error / speed`, clamped to the tightest
     trained radius (`run_radius[0]` or `radius[0]` lengths, at least 0.5, of the body length) of the gait the speed is
     in. `command.wanted_speed`, `wanted_turn` are written and `command.until` set to the largest float, so the world's
     `AnimalTask` never draws again. With `free` = `wander` and no `AnimalSteer`, a command that was held
     (`until` = max) is released (`until = time`), handing it back to the task's draws.
- **finish**: destroys every proxy.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | ctx find; each world's registry |
| `AnimalBot` | context | RW | in each world's registry: state read, `command` written |
| `AnimalBotProxy` | component | W | create, emplace; destroy in finish |
| `Transform` | component | W | emplace; get, written |
| `AnimalPose` | component | W | emplace; get, `world` written |
| `AnimalSteer` | component | R | try_get on the proxy |
| `AnimalLibrary` | context | RW | `animalLibrary(reg)`: find, species |

## Side effects

- Creates one entity per world with a physical animal; destroys them in finish.
- Writes into the world registries (the bot's command); it relies on running on the main thread between world steps.

## Interactions

- After `WorldStepper`: the proxy shows the animal after this frame's steps, and the command is read by the world's
  `AnimalTask` / `AnimalObservation` at its next steps.
- `AnimalTask` (world) eases the speed and turn toward `wanted_*` (it does not draw while `until` is max).
- Riders (`Mounting`, `MountSteering`, `RiderSeat`) meet the proxy like a kinematic animal; `SteeredWalk` ignores
  proxies.

## Tests and scenes

No unit test; scene `player_deer` (`tools/ride_video.py --ride deer`).
