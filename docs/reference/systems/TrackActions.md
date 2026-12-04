# TrackActions

`TrackActionsSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Plays a baked pose track (per-tick world poses of every segment, retargeted from a Unity clip) on the kinematic HumanBot rig: the track demo recorder and `rig_anim` (docs/physical-agents/rig-animation.md).

## Behaviour

**init.** For every [`PoseTrackPlayer`](../components/PoseTrackPlayer.md): loads `resourceFile(track)` (`loadTrack`: the JSON and its binary data). Throws `AssetError` when the track is for another body than the walker's, or its `dt` differs from the world clock's by more than 1e-4 relative. With a `HumanBot`, every segment body is teleported to frame 0 (`SetPositionAndRotation`, activated).

**tick.** Every physics tick, after returning when the walker is not built. For each player with data that is `playing`: next = frame + 1; at the end it wraps to 0 with `loop`, else stays on the last frame. Each segment body goes to the next frame's pose: `SetPositionAndRotation` with `teleport` or on a loop wrap to 0, else `MoveKinematic` over h. `frame = next`.

## Parameters

None. The component carries `track`, `loop` and `teleport`.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [PoseTrackPlayer](../components/PoseTrackPlayer.md) | readwrite | init, tick | `data` loaded; `frame` advanced |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | init, tick | body name and body ids (`find` in init, `get` in tick) |
| [WorldClock](../components/WorldClock.md) | read | init | dt check |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | init, tick | `SetPositionAndRotation`, `MoveKinematic` |

## Side effects

Reads the track files; throws on a mismatch; moves the 16 kinematic bodies every tick.

## Order and dependencies

After `AgentFactory` (motion `kinematic`), before `PhysicsStep`. Scenes: `rig_world` template (rig_anim, rig_check, walker_demo).

## Tests

[tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S5.1 (a track for another body is refused), S5.2 to S5.5 (the walk track on the rig), T9.2/T9.4; capture [tests/capture/rig_walk.capture.json](../../../tests/capture/rig_walk.capture.json).
