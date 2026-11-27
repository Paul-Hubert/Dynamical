# GaitBase

| | |
|---|---|
| Class | `dy::GaitBaseSys` (`src/logic/agents/gait.h`, `src/logic/agents/gait.cpp`) |
| Registered | `src/logic/agents/gait.cpp` (`registerGait`) — scope World, needs renderer no |
| Params | none (the `GaitCommand` and `GaitParams` components of the rig entity) |
| Runs | world fixed lane, every tick; first of the kinematic walk: (`GaitRoutes`), `GaitBase`, `GaitFootIK`, `GaitHandIK`, `GaitBalance`, `Fabrik`, `RigPoseApply`, `PhysicsStep`, `BodySync`, `GaitChecks`. Needs `AgentFactory` before it |

## Purpose

The clock and base animation of the procedural walk (docs/physical-agents/ik-gait.md): follows the command, advances the
stride phase and the walker's reference point on the ground, and writes the pelvis, trunk, head and arms into the
`RigPose`. The legs are left to `GaitFootIK` and the IK, the pelvis height and horizontal place to `GaitBalance`.

## Behaviour

`gaitRig()`: `ensureRig` (Rig and RigPose on the `HumanBotSpawn` entity), `get_or_emplace` of `GaitCommand`, `GaitParams`,
`GaitState`. Returns without a rig.

1. **First tick**: the two `FootGeometry`s (sole of the foot box), leg length (hip to sole), reach (`leg_extension` x thigh +
   shank), fold (hip to ankle with the knee at its stop), the hip pivot in the pelvis frame; heading from the command;
   reference point = `start` dropped onto the ground; phase in the middle of a double support; `pose.teleport = true`.
2. **Speed**: steepness = tan of the slope under the feet, and the ground's rise at 0.5 and 1 x `look_ahead` ahead;
   wanted = command x max(exp(-slope_slowdown x steepness), slope_speed_floor), capped so a step climbs at most
   `step_rise`; zero under `min_speed`. Speed approaches it at `acceleration` / `braking`; heading turns at `turn_rate`.
3. **Gait laws**: step length / leg = `step_factor` x Froude^`step_exponent`; stride time capped at `max_stride_time`;
   stance share by speed (0.55 to 0.72); amplitude relative to reference speed; omega = sqrt(g / centre of mass height
   from the last `BalanceState`); capture offset from the step time.
4. **Clock**: the phase advances unless the walker is stopped with both feet down side by side (a stopping walker takes the
   step that brings its feet together). The reference point moves along the heading and is put on the ground.
5. **Slope**: from the two prints' normals (or the ground below), smoothed pitch and roll along and across the heading;
   lean = `lean` x speed share + `lean_slope_gain` x pitch.
6. **Scrambling** (`scramble`): `low` from 0 at `scramble_from` to 1 at `scramble_full` slope; uphill direction. The trunk
   tilt toward the slope is searched by bisection until the shoulders are `scramble_shoulder` from the ground (no further
   than `scramble_past` beyond lying along the slope, at most `scramble_lean`); still too far, the centre of mass target
   moves up the slope (`forward`, up to `scramble_forward`).
7. **Pose**: pelvis level to gravity, yawed and listed with the stride; hip centre = reference point + sway (inverted
   pendulum) + height (`hip_height` x reach + ankle height - bob - scramble drop); centre of mass target. The spine (two
   joints) leans, undoes the list and counter-rotates the shoulders, the head keeps a level gaze; scrambling, the spine
   bends up to `scramble_spine` each and the pelvis tips for the rest. Arms swing against the legs (`arm_swing`,
   `elbow`, ...), hanging with gravity under a tilted trunk. Every joint is clamped to the IK limits.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | find (ensureRig) |
| `HumanBotSpawn` | component | R | view (ensureRig) |
| `Rig` | component | RW | emplace once (ensureRig), get |
| `RigPose` | component | RW | root pose, spine, head, arms; teleport |
| `GaitCommand` | component | RW | get_or_emplace; read |
| `GaitParams` | component | RW | get_or_emplace; read |
| `GaitState` | component | RW | get_or_emplace |
| `BalanceState` | component | R | try_get (last tick) |
| `GroundField` | context | RW | groundField(): emplaces a level PlaneField when none |

## Side effects

Ground queries (a `TerrainField` meshes and caches 4^3-cube blocks on first use).

## Interactions

`GaitFootIK` plans the feet from the phase, speed and capture offset; `GaitBalance` moves the pelvis from `hip_centre` and
`com_target`; `GaitRoutes` restarts it by replacing `GaitState`.

## Tests and scenes

`tests/unit/ik_gait.cpp` (GAIT.1 to GAIT.14), `tests/unit/terrain_walker.cpp` (TW.7, TW.9, TW.10),
`tests/capture/ik_walk.capture.json`, `tests/capture/ik_scramble.capture.json`.
