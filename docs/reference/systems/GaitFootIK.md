# GaitFootIK

| | |
|---|---|
| Class | `dy::GaitFootIKSys` (`src/logic/agents/gait.h`, `src/logic/agents/gait.cpp`) |
| Registered | `src/logic/agents/gait.cpp` — scope World, needs renderer no |
| Params | none (`GaitParams`) |
| Runs | world fixed lane, every tick, after `GaitBase`, before `GaitHandIK`, `GaitBalance`, `Fabrik` |

## Purpose

Plants the feet of the kinematic walk on the ground field: footsteps where the balance rule wants them, heel strike, flat
stance and toe-off on prints fixed in the world, swing arcs over the ground. Owns the legs' `IKChain` and `IKTarget`.

## Behaviour

Returns until `GaitBase` started the gait.

1. **First tick**: each foot gets a print fitted on the ground half a step width beside the reference point (`fitFootprint`:
   the sole's corners on the ground, tilt capped at `max_print_tilt`), an `IKChain` entity (hip, knee, ankle; pole rest -z)
   and an `IKTarget` entity (owner `GaitFootIK`). The ankle's IK limits are reset to the body file's and widened by
   `ankle_roll_extra`, `ankle_yaw_extra`.
2. When `GroundField::version` changed (a tilted test plane), the prints are fitted again.
3. The hips are taken where GaitBase put them, moved by the last `BalanceState::offset`; helpers solve a leg on that trial
   pose to measure how far the ankle would be past its swing cone or its flexion stops.
4. Per foot, by its phase:
   - **toe-off** (stance ends): the swing starts from the rocker's pose;
   - **heel strike** (swing ends): the planned print becomes the current one, `landed = true`;
   - **stance**: soles settle flat when standing; the stride's pitch (heel rocker until `flat_start`, flat, toe rocker after
     `heel_off`); a trailing foot's heel rises (bisection) as soon as the leg would be too short for it, no further than
     the ankle's swing cone allows; the ankle's dorsiflexion / plantarflexion stop raises or lowers the heel (`relief`);
     a heel raised beyond the stride's pitch comes down at most `heel_drop_rate`; never past `max_heel_rise + 0.7`;
   - **swing**: until `replan_until` of the swing the landing is planned: heel at the extrapolated centre of mass (from
     `BalanceState::lead`) minus the capture offset, on the path turned toward the commanded heading, half a step width
     out, toes out; fitted on the ground; pulled back toward the last print while it is more than `max_print_rise` above
     or below the other foot; strike angle smaller uphill and no flatter than the ankle allows at landing; lift enough for
     `swing_clearance` along the arc. The swing pose blends from toe-off to the landing pose (toes up early), lifted by a
     sine; the ankle stop and swing cone are honoured in the air, the foot raised by what that costs in clearance.
5. Writes the target: position = the ankle anchor of the foot pose, rotation = the foot's, pole = the knee direction
   (between the pelvis's forward and the toes, `knee_follow`, `knee_out`), enabled; `IKChain::yield = yield_limits`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot`, `HumanBotSpawn` | context, component | R | ensureRig |
| `Rig` | component | RW | ankle IK limits widened on the first tick |
| `RigPose` | component | RW | ensureRig emplace; read (trial copies) |
| `GaitCommand`, `GaitParams` | component | RW | get_or_emplace; read |
| `GaitState` | component | RW | foot states |
| `IKChain` | component | RW | create_entity + emplace (first tick), get (yield) |
| `IKTarget` | component | W | create_entity + emplace, get (every tick) |
| `BalanceState` | component | R | try_get |
| `GroundField` | context | RW | groundField() |

## Side effects

Creates 4 entities on its first tick. Many ground queries per tick.

## Interactions

`GaitBalance` reads the leg targets and chains; `Fabrik` solves them; `GaitChecks` measures the planted soles against these
prints. `GaitRoutes` destroys the chain and target entities and replaces `GaitState`, so they are created again.

## Tests and scenes

`tests/unit/ik_gait.cpp` (IK.7 soles on a tilted plane, GAIT.1 to GAIT.11), `tests/unit/terrain_walker.cpp` (TW.9, TW.10).
