---
title: "TrackActions"
kind: system
generated: tools/gen_reference.py
class: "TrackActionsSys"
scope: "World"
---
# TrackActions
Plays a baked pose track (retargeted Unity clip) on the kinematic HumanBot's bodies, one frame per physics tick.
| | |
|---|---|
| Kind | system |
| Class | `TrackActionsSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:416`](../../../src/logic/agents/humanbot.h#L416), [`src/logic/agents/humanbot.cpp:917`](../../../src/logic/agents/humanbot.cpp#L917), [`src/logic/agents/humanbot.cpp:932`](../../../src/logic/agents/humanbot.cpp#L932) |

## Functionality

`init`: for each `PoseTrackPlayer` entity, loads the track (`loadTrack(resourceFile(track))`, a JSON header + binary frames of position and rotation per segment), checks it was baked for the HumanBot's body (throws `AssetError` otherwise) and at the world's dt (relative difference < 1e-4, else throws), and teleports every body to frame 0.

`tick`: for each playing player, the next frame (wrapping to 0 when `loop`, else holding the last) is applied to every body with `MoveKinematic` over h (so Jolt gives the bodies the frame-to-frame velocity), or teleported (`SetPositionAndRotation`) when `teleport` or when the loop wraps; `frame` advances.

## Lifecycle

### `init`

Loads and validates tracks, teleports to frame 0.

### `tick`

Moves the kinematic bodies to the next frame.

## Expected behaviour

- Requires a kinematic HumanBot (`motion: kinematic`).
- The observations of the rig world are demonstrations of the track.

## Ordering

After `AgentFactory` (needs the bodies) and before `PhysicsStep`. Template `rig_world`: rig_anim, rig_check, walker_demo (template `rig_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PoseTrackPlayer`](../components/PoseTrackPlayer.md) | **RW** (readwrite) | view | loads `data` in init; advances `frame` |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find, get | body name and body ids |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | dt check |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `SetPositionAndRotation`, `MoveKinematic` |

## Side effects

- Reads `resources/agents/tracks/*.track.json` (+ binary).
- Throws AssetError on a mismatched track.

## Scenes

| Scene | Lane |
|---|---|
| `rig_anim` | world |
| `rig_check` | world |
| `walker_demo` | world |

## Tests

- S5.*, S7.5, S8.4, T9.2 tests/unit/humanbot_rig.cpp

## See also

- [docs/physical-agents/rig-animation.md](../../../docs/physical-agents/rig-animation.md)
- [docs/physical-agents/inference-and-replay.md](../../../docs/physical-agents/inference-and-replay.md)

