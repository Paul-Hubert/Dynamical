# WalkerView

| | |
|---|---|
| Class | `dy::WalkerViewSys` (`src/view/walker_view.h`, `src/view/walker_view.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `world` (int, 0); `distance` (4 m); `height` (1.2 m); `side` (1: side of the camera, ±); `azimuth` (75°, on a ground field); `camera` (true) |
| Runs | host pre, after `WorldStepper`; scenes `walker_view`, `walker_terrain_view`, `devita_view`, `rig_anim` |

## Purpose

The viewer of the physical human walker: a camera following the walker of one world and a "Walker" panel
(tick, decisions, target speed, speed, head height, reward, slope).

## Behaviour

- **tick** (returns without `Worlds`, out of range, or without a built `HumanBot` context variable in the world):
  1. Pelvis = `bot->state.position[body->spine]`; heading toward `bot->target` horizontally.
  2. The focus snaps to the pelvis on the first frame and when more than 6 m away (new episode elsewhere), else eases
     (6 /s).
  3. With `camera` and a ground field (`bot->ground`): as `GaitView` — the view heading eases toward the heading (1 /s);
     nine candidate places (each side, higher, more turned) at `distance`, kept 0.4 m over the ground; the first place
     from which 16 samples of the lines to both feet and to the focus stay above the ground is kept while it sees them
     (the preferred place is retaken as soon as it is clear); the eye eases toward it (2.5 /s, snaps when far); looks
     0.25 m under the focus.
     With `camera` and no ground field: a fixed side offset `(distance * side, height, 0.35 distance)` from the focus.
     Writes `Camera`.
  4. Panel "Walker"; with a ground field, the slope along and across the heading under the pelvis.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `HumanBot` | context | R | world `ctx().find`: state, body, target, ground, stats |
| `AgentIO` | context | R | world `ctx().get`: reward (must exist) |
| `Camera` | context | W | `ctx().get` |

## Side effects

- One ImGui window.

## Interactions

- After `WorldStepper`. `WorldView` draws the walker's bodies.

## Tests and scenes

`TW.*` (`tests/unit/terrain_walker.cpp`) and the humanbot tests cover the walker, not the view.
`tests/capture/rig_walk.capture.json` captures `rig_anim`.
