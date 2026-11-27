# GaitChecks

| | |
|---|---|
| Class | `dy::GaitChecksSys` (`src/logic/agents/gait.h`, `src/logic/agents/gait.cpp`) |
| Registered | `src/logic/agents/gait.cpp` — scope World, needs renderer no |
| Params | none (`GaitReport::settle`, 2 s) |
| Runs | world fixed lane, every tick, after `BodySync` (measures the bodies after the step) |

## Purpose

Measures the kinematic walk's bodies against the ground, the footprints, the palm prints and the joint limits, and keeps
this tick's values and the worst since the settle time in `GaitReport`. What the tests and `ik_check` read.

## Behaviour

Returns until the feet are set up or without a built `HumanBot`. From `HumanBot::state`:
1. Per sole corner: penetration under the ground; for planted corners (Flat: all, Heel: heel ones, Toe: toe ones) contact
   error and slip since planting (re-planted at each strike); sole angle against the print when flat; `steps` counted at
   strikes; the largest print gap in stance. A ground version change forgets the planted points.
2. Per joint: how far the bodies' relative rotation is outside the IK limits and the body file's limits; worst joint.
3. Legs' IK residuals in stance and in swing, limit excess; capture error at a strike.
4. Hands: palm contact error, penetration, slip, arm IK residuals, planted ticks and holds, arm limit excess.
5. `ticks++`; after `settle` seconds of gait time the maxima, `yielded` ticks, centre of mass error, outside distance,
   lateral margin, lowest hip height, `max_low`, and the mean centre of mass speed since settling.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | find; segment state |
| `HumanBotSpawn` | component | R | ensureRig |
| `Rig`, `RigPose` | component | RW | ensureRig emplace (first call only); model read |
| `GaitCommand`, `GaitParams` | component | RW | get_or_emplace (gaitRig) |
| `GaitState` | component | R | get_or_emplace; read |
| `GaitReport` | component | RW | get_or_emplace |
| `BalanceState` | component | R | try_get |
| `IKChain` | component | R | get |
| `GroundField` | context | RW | groundField() |

## Side effects

None outside the registry.

## Interactions

After `BodySync`. `GaitRoutes` resets `is_planted` and `settle_time` at a route start.

## Tests and scenes

`tests/unit/ik_gait.cpp` (GAIT.* bounds on every field), `tests/unit/terrain_walker.cpp` (TW.9, TW.10); scenes `ik_check`,
`ik_check_terrain`.
