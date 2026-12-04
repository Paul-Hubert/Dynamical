# GaitView

`GaitViewSys` · [`src/view/gait_view.cpp`](../../../src/view/gait_view.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The view of the kinematic walk scenes (docs/physical-agents/ik-gait.md): a camera that follows one world's walker from where the ground does not hide its feet, markers of what the gait does, and a "Gait" panel to command the walker, tilt the test plane, tune the gait and read its checks.

## Behaviour

**tick**: marker entities are reused in the order they are placed each frame; at the end, the ones not used this frame get scale 0 (also when the frame stops early).
1. Nothing (markers hidden) without `Worlds`, with `world` out of range, without an entity with `GaitState` and `GaitCommand` in the world (the first one is used), or before `GaitState::started`.
2. Ground = `groundField(world registry)`: the world's `std::shared_ptr<GroundField>`, emplaced as a flat `PlaneField` when the world has none. A `PlaneField` enables the plane markers and sliders.
3. Body point: `BalanceState::com` when valid, else the gait centre + 1 m. The focus jumps there on the first frame, then eases (5/s); the view heading eases after `GaitState::heading` (1.5/s).
4. With `camera`: nine candidate places as WalkerView's (each side at `azimuth`, higher, further round, behind); a place is clear when the lines to both feet (12 cm up, once the feet are ready) and to the focus stay above the ground; the current one is kept while clear, the first is taken back as soon as it is clear. Eye lifted 0.4 m over the ground, eased (2.5/s), jumping when far; looks 25 cm under the focus.
5. With `markers`:
   - on a plane: a 24 m square of it under the walker and a grid of lines every metre fixed in the world (darker every 5 m);
   - feet (when ready): the sole's print coloured by contact (orange heel, green flat, blue toe, grey swing), the planned landing print in light grey while swinging, the foot's `IKTarget` as a yellow sphere;
   - hands (when ready, scrambling): palm print green when planted, grey when reaching; the arm's enabled `IKTarget`;
   - balance (when valid): the centre of mass (red sphere), a red bar down to its ground point and a red square, the extrapolated centre of mass (magenta) on the ground, and the outline of the support polygon (white bars).
6. With `panel`, window "Gait": `GaitCommand::speed` (0 to 2.2 m/s) and `heading` sliders; plane pitch and roll (calls `PlaneField::setTilt`); "follow camera" and "markers" checkboxes, camera side and distance; the gait state (speed, wanted speed, heading, step, stride, stance share, phase, slope, lean, sole contacts and angles, trunk and hands when scrambling); balance numbers; the `GaitReport` (now / worst: contact error, penetration, slip, stance IK error, limit corrections, body limit excess, steps, palm contact); and with `GaitParams`: heel strike and toe-off angles, step width, slope slowdown, lean per slope, `yield_limits`, `scramble` and its five settings.

**finish**: destroys every marker entity.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world shown |
| `distance` | 3.4 | metres from the walker |
| `height` | 1.3 | metres up (minus 1, plus each place's lift) |
| `azimuth` | 75 | degrees from behind the walker |
| `camera` | true | follow with the desktop camera (panel checkbox) |
| `markers` | true | draw the markers (panel checkbox) |
| `panel` | true | show the "Gait" window |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, write | tick | host markers |
| [ModelRenderable](../components/ModelRenderable.md) | create, write | tick | host markers: box or sphere, tint |
| [GaitState](../components/GaitState.md) | read | tick | world: feet, hands, heading, numbers |
| [GaitCommand](../components/GaitCommand.md) | readwrite | tick | world: speed and heading from the panel |
| [BalanceState](../components/BalanceState.md) | read | tick | world, optional |
| [GaitReport](../components/GaitReport.md) | read | tick | world, optional |
| [GaitParams](../components/GaitParams.md) | readwrite | tick | world, optional: tuning from the panel |
| [IKTarget](../components/IKTarget.md) | read | tick | world: the limbs' targets |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Worlds](../components/Worlds.md) | read | tick | |
| [GroundField](../components/GroundField.md) | create, readwrite | tick | world, `std::shared_ptr`: created flat if missing; tilted from the panel |
| [Camera](../components/Camera.md) | write | tick | with camera |
| [ModelManager](../components/ModelManager.md) | readwrite | tick | box and sphere primitives |

## Side effects

- ImGui window "Gait".
- Host marker entities, grown as needed, destroyed at finish.
- The panel changes the simulation: walker command, gait parameters and the plane's tilt.

## Order and dependencies

After `WorldStepper` (this frame's gait) and `PlayerControl`; `WorldView` (post) draws the bodies. Scenes: ik_walk_slope, ik_walk_terrain, walker_demo_terrain_view.

## Tests

GPU captures `tests/capture/ik_walk.capture.json` and `ik_scramble.capture.json` (scene ik_walk_slope) show its markers. The gait itself: `IK.*`, `GAIT.*` in `tests/unit/ik_gait.cpp`.
