# TrackActions

| | |
|---|---|
| Class | `dy::TrackActionsSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none (the `PoseTrackPlayer` component) |
| Runs | world fixed lane, every tick, after `AgentFactory`, before `PhysicsStep` (`rig_world`) |

## Purpose

Plays a recorded pose track (Unity's walk exported per segment) on the kinematic ragdoll: rig_anim and the track demo
recorder.

## Behaviour

**init**: for each `PoseTrackPlayer`, loads its track (`loadTrack`). Throws `AssetError` when the track is for another
body than the HumanBot's or its dt differs from the world's by more than 1e-4 relative. Teleports every segment body to
frame 0.

**tick**: returns when not built. For each playing player: next frame = frame + 1, wrapping to 0 when `loop` (else held on
the last). Each segment body is moved with `MoveKinematic` toward the next frame's pose over `h`, or set directly when
`teleport` or on the wrap to frame 0. `frame = next`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | find in init, get in tick: body name, body ids |
| `PoseTrackPlayer` | component | RW | view; data and frame |
| `WorldClock` | context | R | dt check |
| `PhysicsWorld` | context | RW | SetPositionAndRotation, MoveKinematic |

## Side effects

Reads the track file; moves the ragdoll's Jolt bodies. Exceptions abort world creation on a wrong track.

## Interactions

Needs a kinematic walker (`motion: kinematic` on `HumanBotSpawn`). `BodySync` reads the moved bodies after the step.

## Tests and scenes

`tests/unit/humanbot_rig.cpp` (S5.1 a track for another body is refused, S5.2 to S5.5 the walk track on the kinematic rig,
T9.2, T9.4), `tests/capture/rig_walk.capture.json`.
