# Input

`InputSys` · [`src/view/systems/input.cpp`](../../../src/view/systems/input.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Turns the SDL event queue into the [Input](../components/Input.md) context variable once a frame. It is the only reader of SDL events in `dynamical`: every other desktop system (camera, UI, box thrower, physical players) reads `Input`, not SDL.

## Behaviour

**Constructor** (when the scene's system list is built, before any preinit): emplaces `Input`. `Game` reads `Input` with `get` every frame, so a scene run by `dynamical` must list `Input` (all do, through `common/desktop.json`).

**tick**:
1. Clears the per-frame fields: `leftClick`, `rightClick`, `middleClick`, `mouseWheel`, `mouseDelta`.
2. Polls every pending SDL event:
   - window resized: sets `Input::RESIZE` (nothing in `src` reads or clears it);
   - focus gained / lost: `focused`;
   - restored / minimised: `window_showing` (ClassicRender skips the desktop frame while it is false);
   - `SDL_QUIT` or Escape down: sets `Input::EXIT`;
   - other keys: the scancode table below sets the action bit on key down and clears it on key up;
   - mouse buttons: `mouseLeft/Right/Middle` and `leftDown/rightDown/middleDown` follow the button, a press sets the matching `*Click`;
   - mouse motion: adds `xrel, yrel` to `mouseDelta`;
   - wheel: `mouseWheel` = the last wheel event's x, y (not summed);
   - text input: `text` = the event's 32 bytes.
3. `screenSize` = `SDL_GetWindowSize` of the renderer's window (`Context::win`).
4. While `focused`: `mousePos` = `SDL_GetMouseState`.

| Key | Action |
|---|---|
| W A S D | FORWARD, LEFT, BACKWARD, RIGHT |
| Space / Left Ctrl | UP / DOWN |
| Left Shift | SPRINT |
| P | PAUSE |
| R | VR_RIG |
| E | INTERACT |
| Left Alt | CURSOR |
| M / K | MENU / DEBUG |
| Backspace / Tab | BACKSPACE / TAB |
| arrows | ROTATE_LEFT, ROTATE_RIGHT, ANGLE_UP, ANGLE_DOWN |

Bits are levels (held keys), except the ones a consumer clears after acting: `EXIT` (Game), `PAUSE` (Time), `VR_RIG` (PlayerControl), `CURSOR` (MouseKeyboardInput). `MENU`, `DEBUG`, `RESIZE` and the arrow actions are read by nothing in `src`.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Input](../components/Input.md) | create | constructor | the frame's input state |
| [Input](../components/Input.md) | readwrite | tick | filled from SDL events |
| [Context](../components/Context.md) | read | tick | held as `Context*`: the SDL window |

## Side effects

- Drains SDL's event queue (`SDL_PollEvent`): later code sees no SDL event. Capture scripts push their scripted events into this queue before the systems tick, so they arrive here like real input.
- Escape or closing the window sets `Input::EXIT`; `Game` stops its loop at the start of the next frame.

## Order and dependencies

First in the host pre list (`common/desktop.json`: `Input`, `UI`, `PlayerControl`, `DebugMenu`). `UI` must follow it in the same frame (it turns `mouseLeft` into `leftDown` and drops clicks over ImGui). Needs the renderer (`Context*`). Scenes: every scene with a renderer block (base, forest*, tautavel_walk*, player_*, *_view, ik_walk_*, vr_roller, animals_*, vegetation_test, ...).

## Tests

No unit test (tests register a stub under this name, `tests/support/test_systems.cpp`). Exercised by the GPU capture scripts with scripted input: `tests/capture/base_interactive.capture.json` (W key, left clicks) and `worlds_stepper.capture.json`.
