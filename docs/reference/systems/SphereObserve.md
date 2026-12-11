---
title: "SphereObserve"
kind: system
generated: tools/gen_reference.py
class: "SphereObserveSys"
scope: "World"
---
# SphereObserve
Sphere roller, Observe phase: the window's mean reward and end of episode, then the 16-float observation in the goal frame of the live target, which becomes the decision target of the next window.
| | |
|---|---|
| Kind | system |
| Class | `SphereObserveSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/sphere_roller.h:124`](../../../src/logic/agents/sphere_roller.h#L124), [`src/logic/agents/sphere_roller.cpp:273`](../../../src/logic/agents/sphere_roller.cpp#L273) |

## Functionality

Listed as `SphereObserve@observe`: runs on the last tick of each decision window, and alone on a trainer RESET.

* When the host asked for a reset (`AgentIO::reset_requested`), clears it and calls `resetSphereEpisode`; with `stagger` the decision counter starts at a random point in `[0, max_decisions)` so that worlds do not all end (and rebuild their ground) together.
* Otherwise, unless a reset is already pending: `AgentIO::reward` = mean per-tick reward over the window, stat `Sphere/Speed error` (mean horizontal speed error); `decisions++`, and the episode ends when not `steered` and `decisions >= max_decisions`. Every end is a limit (time or bounds), so `done` and `truncated` are both set to `ended`; on an end adds stat `Sphere/Out of bounds`, sets `pending_reset` (the reset happens at the next window, in `SphereControl`) and un-parks the world. The sums are cleared.

Then the observation of the live target (`SphereObs`, all vectors in the goal frame of the live heading): ground normals below the sphere, `probe_distance` ahead along the horizontal velocity (or the target direction when slower than 0.05 m/s), and `probe_distance` ahead along the target direction (ray casts from `radius + 2 m` above, zero without ground); linear velocity; angular velocity; target speed. `decision_target` / `decision_heading` take the live target, and `has_decision` = not ended.

## Lifecycle

### `tick`

Reset or reward / end; then observation.

## Expected behaviour

- `done` implies `truncated`: the sphere has no terminal state, only limits.
- After a terminal step the next window starts a new episode (via `pending_reset`).
- The observation always has 16 finite floats; normals are zero where no ground is found.

## Ordering

Observe phase, after `SphereTask`. The host reads the AgentIO after it.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **RW** (readwrite) | view, get | decisions, ended, pending_reset, sums, decision target |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, get | position for the probes; written by a reset |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | body id and radius |
| [`PhysicsPose`](../components/PhysicsPose.md) | **W** (write) | try_get | through `resetSphereEpisode` |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | the world's one agent (context variable, `agentIO(reg)`) |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get | velocities, ground probes; body reset on RESET |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | stagger and reset draws |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | through `resetSphereEpisode` |
| [`WorldInfo`](../components/WorldInfo.md) | **R** (read) | find | through `resetSphereEpisode` |
| [`TerrainColliders`](../components/TerrainColliders.md) | **RW** (readwrite) | find | through `resetSphereEpisode` |
| [`Parked`](../components/Parked.md) | **W** (write) | find | un-parked when the end is reported |

## Side effects

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

## Scenes

| Scene | Lane |
|---|---|
| `sphere_roll` | world@observe |
| `sphere_roll_hills` | world@observe |
| `sphere_view` | world@observe |
| `sphere_view_heuristic` | world@observe |
| `vr_roller` | world@observe |
| `wheel_roll` | world@observe |
| `wheel_view` | world@observe |

## Tests

- SR.* tests/unit/sphere_roller.cpp
- SR.9, SR.10 tests/protocol/sphere_env.cpp

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)
- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)

