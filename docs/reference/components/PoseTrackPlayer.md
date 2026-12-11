---
title: "PoseTrackPlayer"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/humanbot.h:407"
registered_as: "PoseTrackPlayer"
---
# PoseTrackPlayer

Plays a baked pose track on the kinematic HumanBot's bodies (rig_anim, the track demo recorder).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/humanbot.h:407`](../../../src/logic/agents/humanbot.h#L407) |
| Scene name | `PoseTrackPlayer` |

## Description

Scene JSON: `{ "track": <file>, "loop", "teleport" }` (track required). The track (`PoseTrack`, humanbot_assets.h:92) holds per-tick world poses of every segment baked from a retargeted Unity clip at the world's dt.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `track` | `std::string` | "" | track JSON under resources/, e.g. agents/tracks/heidelbot_notoes__BasicMotions@Walk.track.json |
| `loop` | `bool` | false | wrap to frame 0 (teleported) at the end; else hold the last frame |
| `teleport` | `bool` | false | set the bodies each frame instead of MoveKinematic |
| `playing` | `bool` | true | not from JSON |
| `frame` | `int` | 0 | current frame |
| `data` | `std::shared_ptr<const PoseTrack>` | null | loaded by TrackActions::init |

## Lifecycle

Created by the scene loader (template `rig_world`); TrackActions loads `data` in init and advances `frame` every tick.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [TrackActions](../systems/TrackActions.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [TrackActions](../systems/TrackActions.md) | system | World | **RW** | view | loads `data` in init; advances `frame` |

## Side effects of those systems

### [TrackActions](../systems/TrackActions.md)

- Reads `resources/agents/tracks/*.track.json` (+ binary).
- Throws AssetError on a mismatched track.

