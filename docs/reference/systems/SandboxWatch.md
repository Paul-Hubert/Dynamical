---
title: "SandboxWatch"
kind: system
generated: tools/gen_reference.py
class: "SandboxWatchSys"
scope: "Host"
---
# SandboxWatch
Orbits the desktop camera round a living animal of the sandbox in world 0 (until it dies), or tours from animal to animal of alternating species.
| | |
|---|---|
| Kind | system |
| Class | `SandboxWatchSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/sandbox_watch.h:26`](../../../src/view/sandbox_watch.h#L26), [`src/view/sandbox_watch.cpp:16`](../../../src/view/sandbox_watch.cpp#L16), [`src/view/sandbox_watch.cpp:28`](../../../src/view/sandbox_watch.cpp#L28), [`src/view/sandbox_watch.cpp:56`](../../../src/view/sandbox_watch.cpp#L56) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `species` | string | "" | Species id to prefer for the first pick; empty: a predator first. |
| `distance` | float | 3.5 | Orbit radius in sizes (max of length, height) of the animal. |
| `height` | float | 2.0 | Camera height in heights of the animal (minus its standing height). |
| `orbit` | float | 6.0 | Orbit speed, degrees per second. |
| `tour` | bool | false | Go from animal to animal instead of staying with one. |
| `stay` | float | 5.0 | Seconds of close-up per animal in tour mode. |

## Functionality

Viewer of the action-agent sandbox (`sandbox_view`). Each `tick` (`sandbox_watch.cpp:56`) needs `Worlds` with at least one world whose registry has a `Sandbox` context variable; it works in world 0 only.

**Choosing an animal** (`pick`, `sandbox_watch.cpp:28`): candidates are the entities of world 0 with `SandboxAnimal` (not `dead`) and `AnimalBot`, sorted by entity id. The first pick scores 3 for the requested `species` id (`Sandbox::species[i].life.id`), 2 for a predator when no species was asked for (`life.predator`), 1 otherwise; ties keep the first. In tour mode a later pick prefers the nearest animal to the current focus (horizontal distance) of a **different species** from the last target (-1e6 penalty for the same species), avoiding the last 6 visited (-1e4) and never the current target.

**When to change**: when the target is lost (invalid entity, no `SandboxAnimal`, or `dead`), or in tour mode after `stay` seconds of close-up. With no candidate while lost it returns without moving the camera. In tour mode a change starts a **flight** lasting `clamp(distance / 10, 1.5, 4)` s.

**Camera** (`sandbox_watch.cpp:90`): the target's trunk position `AnimalBot::position[0]`; the orbit radius is `distance * max(body length, body height)` and the height `height * body height - stand_height` above the trunk. Outside flights the focus eases toward the animal (rate 4/s, 8/s in tour mode) so falls and blows do not shake the view. During a flight (smoothstep over time) the focus slides from the old to the new animal, the look-at point turns toward the new animal earlier (1.8x faster), and radius and height bulge by `sin(pi t)` times up to 6 m and 4 m by how far it is; the orbit slows to 30% mid-flight. The orbit angle advances by `orbit` deg/s. The camera is placed on the circle (`y >= 0.4`), and yaw/pitch aim at the look point.

## Lifecycle

### `tick`

Picks/keeps a target animal in world 0, updates focus/flight, writes the camera pose.

## Expected behaviour

- The camera follows the same animal while it lives (outside tour mode).
- In tour mode, consecutive targets alternate species when possible and avoid the last 6 visited.
- Camera height never goes below 0.4 m (world y).

## Ordering

After `PlayerControl` and `WorldStepper` in the scene, so its camera wins and sees this frame's ticks. Only in `sandbox_view`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SandboxAnimal`](../components/SandboxAnimal.md) | **R** (read) | view, get, try_get | World 0: `dead`, `species` index. |
| [`AnimalBot`](../components/AnimalBot.md) | **R** (read) | view, get | World 0 (component on each animal): `position[0]` (trunk), `body->length`, `body->height`, `body->stand_height`. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | World 0's registry. |
| [`Sandbox`](../components/Sandbox.md) | **R** (read) | find, get | World 0 context: `species[i].life.id`, `life.predator`. |
| [`Camera`](../components/Camera.md) | **W** (write) | get | Position, yaw, pitch. |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `sandbox_view` | host.pre |

## See also

- [docs/action-agents.md](../../../docs/action-agents.md)

