# GaitFootIK

`GaitFootIKSys` · [`src/logic/agents/gait.cpp`](../../../src/logic/agents/gait.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Plants the feet of the kinematic walker on the world's ground field. It decides where each foot lands (the capture rule), moves the foot through heel strike, flat stance, toe-off and a swing arc that clears the ground, keeps the ankle inside its limits by raising the heel, and hands the result to the IK as one `IKTarget` per leg.

## Behaviour

Only `tick`. It runs `gaitRig()` (see [GaitBase](GaitBase.md)) and returns until `GaitState::started` is set by `GaitBase`.

**First tick (`feet_ready` false).** For each foot:
- The print `current` = `next` = `fitFootprint` at the reference point offset by ± `step_width`/2 to the side, toes along heading + the sole's rest toe-out, searched from 1.5 m above.
- Creates an entity with an [IKChain](../components/IKChain.md): rig = the rig entity, name `"left leg"` / `"right leg"`, joints hip, knee, ankle, `pole_rest` = −z.
- Resets the ankle's IK limits on the shared `RigModel` to the body file's and enlarges them by `ankle_roll_extra` and `ankle_yaw_extra` (swing y and z).
- Creates an entity with an [IKTarget](../components/IKTarget.md) on that chain, owner `"GaitFootIK"`.
- Records `GroundField::version`.

**`fitFootprint`** (also used by `GaitHandIK` for palms). Starts level at the ground height under the centre, then twice: samples the ground below the sole's four corners, takes the normal of the diagonals, limits it to `max_tilt` from vertical (a wall is stood on at that tilt, facing the same way), and moves the plane through the corners' mean. Finally it samples the four corners, the centre and the four edge midpoints and lifts the sole onto the highest of them; `gap` = highest − lowest (how far the ground is from flat). `footPose` puts the foot segment on a print, turned by a pitch about the heel edge (positive) or the toe edge (negative).

**Ground changed.** If `GroundField::version` differs from the recorded one (a test plane was tilted), both current prints are refitted in place, keeping their yaw, and landings are replanned.

**Trial poses.** It copies the `RigPose` with the hips moved by `BalanceState::offset` from the last tick (where `GaitBalance` put them). A second copy, moved only horizontally, gives the hip joint positions "if the hips need not crouch". Two helpers solve the leg on the trial pose with `solveChain` (limits off): `swingOver` measures how far the ankle is outside its swing cone (0 inside), `flexionOverAt` how far the ankle's twist is past its dorsiflexion stop (positive) or plantarflexion stop (negative), keeping `ankle_margin` from each.

**Per foot, each tick** (foot phase = stride phase, +0.5 for the right; share = `stance_share`):
1. **Transitions.** A stance foot whose phase reaches the share does toe-off: its pose from the stance rocker becomes the swing's start, `planned` is cleared, contact `None`. A swing foot whose phase wraps below the share lands: `current` = `next`, `landed` = true (heel strike on this tick), the toe-off pitch is unlatched, the extra heel rise is cleared.
2. **Stance.** When the walker is not moving, the rocker angles decay with a 0.2 s time constant so the soles settle flat. The stride's sole pitch at stance share u:
   - u < `flat_start`: heel rocker, pitch = strike × (1 − smoothstep(u / flat_start)), pivoting on the heel edge;
   - u < `heel_off`: flat;
   - after: toe rocker to −toe, where toe = `toe_angle` × amplitude is latched at the start of the rocker, pivoting on the toe edge.
   `footPose` puts the foot segment on its print at that pitch; contact is `Heel`, `Flat` or `Toe` by the pitch's sign.
   - **Reach relief.** For a foot behind its hip (weight smoothstep(distance behind / 0.2 m)) whose ankle would be further than `reach` from the hip, the heel rises: a 14-step bisection on the pitch (down to −`max_heel_rise`) finds the rise that brings the ankle into reach; if no rise is enough, a 24-step ternary search finds the closest (the hips crouch for the rest in `GaitBalance`). The rise is then cut back (8-step bisection) where it would push the ankle outside its swing cone (side slopes). `reach_relief` records the rise.
   - **Ankle stop relief.** Up to 4 passes: the pitch is lowered by `flexionOver` (an ankle at its dorsiflexion stop lifts the heel; at its plantarflexion stop the heel comes down). `relief` records it.
   - **Gentle heel drop.** A heel raised more than the stride asks may come down by at most `heel_drop_rate` × dt per tick; `extra` holds the excess.
   - A heel never rises past `max_heel_rise` + 0.7 rad.
3. **Swing.** sw = share of the swing done.
   - **Planning** (when not yet planned, and again every tick while sw < `replan_until`): the heel lands `capture_offset` behind where the extrapolated centre of mass will be. Remaining time = (1 − phase) × stride_time; lead = `BalanceState::lead` (or speed/omega) clamped to 0..1.5 × speed/omega + 0.05; the heading at landing turns toward the command at `turn_rate`; the reference point is carried along the mean heading. Heel = centre then + heading × (lead − capture_offset) + side × step_width/2; the print centre is half a sole ahead of the heel, yaw = heading + toe-out, fitted with `fitFootprint` from above both feet + 2 m + `max_print_rise`.
   - If the landing is more than `max_print_rise` above or below the other foot's print, an 8-step bisection pulls it back toward where the foot left until the rise fits (edge of a drop, foot of a wall).
   - Strike angle = `strike_angle` × amplitude − uphill slope pitch, clamped to 0..1.25 × `strike_angle`; then up to 3 passes lower it (down to −`max_heel_rise`, landing on the toe edge) while the ankle would be past its stop under the hips as they will be at landing.
   - Lift = `swing_lift` × clamp(amplitude, 0.3, 1), raised until the sole's four corners clear the ground by `swing_clearance` at sw = 2/8 .. 6/8 (lift scaled by sin(π·sw)).
   - **Pose.** Position: smoothstep blend from the toe-off pose to the landing pose (on `next` at the strike pitch), plus lift × sin(π·sw) upward. Rotation: slerp, done by `swing_level` of the swing (toes come up early).
   - **Ankle limits in the air.** Up to 3 passes pitch the foot toes-down by `flexionOver`. Then the leg is solved with limits on a trial pose; if the foot's rotation is out of reach of the ankle, it takes the rotation the ankle allows and blends back to its landing rotation over sw 0.6..0.95. If any of this changed the foot, it is raised so its lowest corner keeps `swing_clearance` × sin(π·sw) over the ground.
4. **Output.** Knee pole = `kneePole`: between the rest forward and the toes carried by the foot (`knee_out`), then between the walker's forward and that (`knee_follow`). The chain's `yield` = `yield_limits`. The target gets position = the ankle anchor of the foot pose, rotation = the foot segment's rotation, the pole, and `enabled` = true.

## Parameters

No system parameters. `GaitParams` fields used (defaults): `step_width` 0.14, `flat_start` 0.16, `heel_off` 0.5, `strike_angle` 0.26, `toe_angle` 1.05, `swing_lift` 0.03, `swing_clearance` 0.025, `swing_level` 0.6, `replan_until` 0.6, `max_heel_rise` 1.4, `heel_drop_rate` 2.5, `ankle_margin` 0.035, `knee_follow` 0.5, `knee_out` 0.5, `ankle_roll_extra` 0, `ankle_yaw_extra` 0, `yield_limits` true, `turn_rate` 0.7, `max_print_rise` 0.5, `max_print_tilt` 1.31. See [GaitParams](../components/GaitParams.md).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig` |
| [Rig](../components/Rig.md) | create, readwrite | tick | first tick: the ankles' IK limits on the shared `RigModel` are reset and enlarged |
| [RigPose](../components/RigPose.md) | create, read | tick | copied into trial poses for reach and limit tests; never written |
| [GaitCommand](../components/GaitCommand.md) | create, read | tick | heading the landing turns toward |
| [GaitParams](../components/GaitParams.md) | create, read | tick | foot laws |
| [GaitState](../components/GaitState.md) | create, readwrite | tick | `foot[]`, `feet_ready`, `ground_version`; reads phase, laws, centre, heading, slope |
| [BalanceState](../components/BalanceState.md) | read | tick | `offset` (hips last tick), `lead` (extrapolated centre of mass) |
| [IKChain](../components/IKChain.md) | create, readwrite | tick | one per leg; `yield` every tick |
| [IKTarget](../components/IKTarget.md) | create, write | tick | one per leg; position, rotation, pole, enabled |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `ensureRig` |
| [GroundField](../components/GroundField.md) | create, read | tick | prints (`fitFootprint`), swing clearance, `version`; `groundField()` emplaces a level plane if none |

## Side effects

- Creates four entities per walker on its first tick (an `IKChain` and an `IKTarget` per leg). It never destroys them; `GaitRoutes` destroys them when it restarts the gait.
- Changes the shared `RigModel::limits` of both ankles once.

## Order and dependencies

After [GaitBase](GaitBase.md) (phase, laws, reference point, pelvis), before [GaitHandIK](GaitHandIK.md), [GaitBalance](GaitBalance.md) (which reads the leg targets) and [Fabrik](Fabrik.md) (which solves them). Uses `BalanceState` from the previous tick. Scenes: templates `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`).

## Tests

`tests/unit/ik_gait.cpp`: IK.7 (`fitFootprint` and `footPose` on a tilted plane), GAIT.1 to GAIT.14 (contact error, penetration, slip, sole angle, capture error, yielded limits). `tests/unit/terrain_walker.cpp`: TW.9, TW.10.
