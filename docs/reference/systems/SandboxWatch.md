# SandboxWatch

| | |
|---|---|
| Class | `dy::SandboxWatchSys` (`src/view/sandbox_watch.h`, `src/view/sandbox_watch.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `species` (string, ""): animal id to prefer, empty: a predator first; `distance` (float, 3.5): camera distance in lengths of the animal (max of length and height); `height` (float, 2): camera height in heights of the animal; `orbit` (float, 6): degrees a second the camera turns round it; `tour` (bool, false): go from animal to animal; `stay` (float, 5): seconds with each animal on a tour |
| Runs | host pre, after `PlayerControl` and `WorldStepper` (the poses of this frame's ticks); scene `sandbox_view` |

## Purpose

The desktop camera round an animal of the sandbox (docs/action-agents.md) in world 0: it keeps a living animal in
view, orbiting it, until it dies, then takes another; with `tour` it flies from animal to animal of alternating species.

## Behaviour

- **tick** (returns without `Worlds`, with no world, or without a `Sandbox` context variable in world 0):
  1. The target is lost when its entity is invalid, has no `SandboxAnimal` or is `dead`. On a tour, while not flying,
     `timer += dt` and the camera leaves after `stay` seconds.
  2. On leaving, `pick(world, tour && has_focus)` over the living `SandboxAnimal` + `AnimalBot` entities, sorted by
     entity id:
     - first pick: score 3 for the `species` asked, 2 for a predator (`SandboxSpecies::life.predator`) when no species
       is asked, 1 otherwise; the first best in entity order;
     - next pick on a tour: not the current target; minus the horizontal distance from the focus; -1e6 for the same
       species as the last; -1e4 for one of the last six visited.
     With nothing living and the target lost, the tick returns (the camera stays). The new target is pushed on
     `visited` (kept to 6). On a tour with a previous focus a flight starts: `flight = clamp(distance / 10, 1.5, 4)` s.
  3. Target framing: `reach = distance * max(body.length, body.height)`, `rise = height * body.height - body.stand_height`
     from `AnimalBot::body`; the animal is `AnimalBot::position[0]` (trunk). The first frame snaps the focus there.
  4. Flying: smoothstep `s` of `timer / flight`; focus mixes from the start to the animal; the look point leads
     (reaches the animal at 55 % of the flight); reach and rise get a bump `sin(pi t)` (up to +6 m back, +4 m up); the
     orbit slows by `1 - 0.7 bump`. At t = 1 the flight ends.
     Not flying: the focus eases toward the animal at rate 4/s (8/s on a tour).
  5. `angle += radians(orbit) * turn * dt`; `Camera::position = focus + (cos angle * reach, rise, sin angle * reach)`,
     y at least 0.4; yaw and pitch look at the look point.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `Sandbox` | context | R | world 0 `ctx().find` / `get`: species table |
| `SandboxAnimal` | component | R | world 0 `view`, `try_get`, `get`: alive, species |
| `AnimalBot` | component | R | world 0 `view`, `get`: trunk position, body sizes |
| `Camera` | context | W | `ctx().get` (host) |

## Side effects

None besides the camera.

## Interactions

- After `WorldStepper` (positions of this frame) and `PlayerControl` (which it overrides).
- `SandboxLife` marks animals dead and respawns them; the watch follows.

## Tests and scenes

No automated test; scene `sandbox_view` (and `tools/sandbox_video.py` replays).
