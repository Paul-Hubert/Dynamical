# SandboxWatch

`SandboxWatchSys` · [`src/view/sandbox_watch.cpp`](../../../src/view/sandbox_watch.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The desktop camera round an animal of the sandbox (docs/action-agents.md, scene `sandbox_view`). It stays on one living animal of world 0 until it dies, then takes another; with `tour` it goes from animal to animal, alternating species.

## Behaviour

**tick** (nothing without `Worlds`, with no world, or without a `Sandbox` context variable in world 0):
1. The current target is lost when it is no longer valid, has no `SandboxAnimal` or is `dead`. With `tour`, while not flying, a timer runs and the camera leaves after `stay` seconds.
2. On leaving, `pick` a new target among world 0's living entities with `SandboxAnimal` and `AnimalBot` (sorted by entity id):
   - the first time (or without tour): the species named by `species` scores 3; with no species named, a predator (`life.predator`) scores 2; anyone else 1; the first best wins;
   - on a tour: the nearest (horizontally) to the current focus, -1e6 for the same species as the last target, -1e4 for the last six visited; the current target is excluded.
   If nothing is found and the target was lost, the frame ends with the camera untouched. With a tour and a previous focus, a flight starts: from the current focus, lasting `clamp(distance / 10, 1.5, 4)` seconds. The new target joins `visited` (six kept).
3. Framing from the target's `AnimalBot`: reach = `distance` x max(body length, height); rise = `height` x body height - standing height.
4. Flying: smoothstep from the start to the animal for the focus; the look point turns to the animal sooner (by 1.8 x the flight time); reach and rise blend and bulge out by up to 6 m and 4 m in the middle of the way; the orbit slows to 30 % in the middle. At the end, the stay timer restarts. Not flying: the focus eases after the animal (rate 4/s, 8/s on a tour) so a fall or a blow does not shake the view.
5. The orbit angle grows by `orbit` degrees a second. Camera = focus + (cos, rise, sin) x reach, at least 0.4 m up, looking at the look point.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `species` | "" | species id to prefer (`life.id`); empty: a predator first |
| `distance` | 3.5 | distance from the animal, in its sizes (max of length and height) |
| `height` | 2 | height of the camera, in body heights, from the standing height |
| `orbit` | 6 | degrees a second round the animal |
| `tour` | false | go from animal to animal |
| `stay` | 5 | seconds on each animal of a tour |

## Components

All in world 0's registry.

| Component | Access | When | What for |
|---|---|---|---|
| [SandboxAnimal](../components/SandboxAnimal.md) | read | tick | alive, species |
| [AnimalBot](../components/AnimalBot.md) | read | tick | trunk position, body sizes |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | world 0 |
| [Sandbox](../components/Sandbox.md) | read | tick | world 0: species definitions |
| [Camera](../components/Camera.md) | write | tick | position, yaw, pitch |

## Side effects

None beyond the camera.

## Order and dependencies

After `PlayerControl` (which it overrides) and `WorldStepper` (this frame's ticks). Scene: sandbox_view (params from the scene variables `watch`, `watch_distance`, `watch_height`, `watch_orbit`, `tour`, `watch_stay`).

## Tests

None.
