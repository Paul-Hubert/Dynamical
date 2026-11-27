# GaitHandIK

| | |
|---|---|
| Class | `dy::GaitHandIKSys` (`src/logic/agents/gait.h`, `src/logic/agents/gait.cpp`) |
| Registered | `src/logic/agents/gait.cpp` — scope World, needs renderer no |
| Params | none (`GaitParams`: `scramble`, `hand_*`, `trunk_*`) |
| Runs | world fixed lane, every tick, between `GaitFootIK` and `GaitBalance` (`ik_world`) |

## Purpose

Scrambling (docs/physical-agents/ik-gait.md): on steep ground a hand that comes within reach of the ground lays its palm
flat on it, on a print fixed in the world, keeps it while the arm reaches, then moves on. Owns the arms' `IKChain` and
`IKTarget`.

## Behaviour

Returns until the gait started, and while `scramble` is off and the hands were never set up.

1. **First run with scramble**: per hand a `HandGeometry` (palm of the hand box, shoulder, elbow, wrist, arm reach, elbow
   pole), an `IKChain` (shoulder, elbow, wrist) and a disabled `IKTarget` (owner `GaitHandIK`).
2. The trunk where GaitBase put it, the hips moved by the last `BalanceState::offset`: shoulder positions and the free
   (swinging) hand poses.
3. `elbowPole`: of 12 directions around the shoulder-wrist line, the one where the arm is least outside its limits, near a
   relaxed elbow and near the last one. `findHold`: candidate points ahead of / beside the shoulder (furthest ahead while
   moving, nearest a relaxed arm when standing), the palm print fitted on the ground (tilt capped at `hand_max_tilt`),
   within `hand_plant_reach` of the arm, the palm facing the ground from the shoulder's side; the fingers then turned
   (inward mostly) to where the arm is least outside its limits.
4. State machine per hand:
   - Free / Releasing: with scramble on and no wait left, a found hold starts a reach;
   - Planted: held time grows; out of reach (the trunk's help counted: `deficit` from GaitBalance) or scramble off, it
     lets go (and waits 0.6 s when the hold lasted under 0.25 s) or reaches for another hold; while moving, after
     `hand_hold` s, behind its shoulder by `hand_behind` or with the arm more than `hand_over` outside its limits, it moves
     on to a hold ahead, one hand at a time;
   - Reaching: a hold that went out of reach on the way is replaced or abandoned; the hand moves in `hand_time` s on a
     smooth arc lifted by `hand_lift`, and plants (`planted_now`);
   - Releasing: back to the swing pose in `hand_time` s, then Free.
   `grip` approaches 1 planted, 0 otherwise, over 0.25 s.
5. Target enabled unless Free: position = the wrist anchor, rotation = the hand's, pole turned toward the best elbow pole
   no faster than an arm (time constant 0.12 s); `IKChain::yield = yield_limits`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot`, `HumanBotSpawn` | context, component | R | ensureRig |
| `Rig` | component | RW | ensureRig emplace; model read |
| `RigPose` | component | RW | ensureRig emplace; read (trial copies) |
| `GaitCommand`, `GaitParams` | component | RW | get_or_emplace; read |
| `GaitState` | component | RW | hand states |
| `IKChain` | component | RW | create_entity + emplace (once), get (yield) |
| `IKTarget` | component | W | create_entity + emplace, get |
| `BalanceState` | component | R | try_get |
| `GroundField` | context | RW | groundField() |

## Side effects

Creates 4 entities the first time it runs with scramble on. Ground queries.

## Interactions

`GaitBalance` solves the enabled arms with the legs, leans the trunk for them, moves the centre of mass toward planted
palms, and may release a palm that is out of reach; `Fabrik` solves the arms; `GaitChecks` measures the palms.

## Tests and scenes

`tests/unit/ik_gait.cpp` (GAIT.12 scrambling on steep ground, GAIT.13 nothing changes where it is not steep, GAIT.14 on the
marching cubes terrain), `tests/capture/ik_scramble.capture.json`.
