# MouseKeyboardInput

| | |
|---|---|
| Class | `dy::MouseKeyboardInputSys` (`src/view/player_input.h`, `src/view/player_input.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `Input` and `UI`, before the player systems that ask `playerInput()` (`PlayerView`, `PlayerLegs`, `Holder`...); scenes `player_fps`, `player_horse`, `player_deer` |

## Purpose

The viewer's side of the physical players (docs/players.md): copies the keyboard and mouse state of `Input` into the
`MouseKeyboardInput` component of each `DesktopView` player, and owns mouse capture (relative mode). What the keys
mean is the component's (`getMovementAxis`, `getViewAxis`...).

## Behaviour

- **tick**:
  1. `time += dt`. On `Input::on[CURSOR]` (left Alt): clears the bit and toggles `captured` (starts captured).
  2. `SDL_SetRelativeMouseMode(captured)`; while captured, ImGui gets `ImGuiConfigFlags_NoMouse` (the menus do not get
     the clicks), otherwise the flag is removed.
  3. For each entity with `DesktopView` + `MouseKeyboardInput`: `keys` reset, then, unless ImGui wants the keyboard,
     W/S/D/A/Space/LeftShift/E from FORWARD/BACKWARD/RIGHT/LEFT/UP/SPRINT/INTERACT (by scancode: the place on the
     keyboard); `captured`; `mouse` = `Input::mouseDelta`; `left` / `right` = the raw `mouseLeft` / `mouseRight`
     (not the UI-filtered `leftDown`); `wheel` = `mouseWheel.y`; `last_action = time` when a key is down, or, while
     captured, the mouse moved, a button is down or the wheel turned (`playerInput()` picks the device used last).
- **finish**: removes `ImGuiConfigFlags_NoMouse`, relative mouse mode off.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Input` | context | RW | `ctx().get`; reads keys, mouse; clears CURSOR |
| `DesktopView` | tag | R | `view` |
| `MouseKeyboardInput` | component | W | `view`; all fields written |

## Side effects

- SDL relative mouse mode; ImGui config flags.

## Interactions

- Before the player systems (`logic/player/`), which read the component through `playerInput(reg, entity)`.
- `PlayerControl` stands down while a `DesktopView` exists, so the two do not fight over relative mode.

## Tests and scenes

`PLAYER.*` (`tests/unit/player.cpp`) use `ScriptedInput` instead; captures `tests/capture/player_fps.capture.json`,
`player_horse.capture.json`, `player_deer.capture.json` drive it with scripted keys.
