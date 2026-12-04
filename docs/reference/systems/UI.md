# UI

`UISys` · [`src/view/systems/ui.cpp`](../../../src/view/systems/ui.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Starts the ImGui frame: copies the [Input](../components/Input.md) state into ImGui's IO and calls `ImGui::NewFrame()`. Then hides the mouse buttons from the rest of the scene while ImGui wants the mouse, so clicking a window does not throw a box or turn the camera.

## Behaviour

**Constructor**: creates eight SDL system cursors (arrow, I-beam, resize, hand) into a member array that is never used nor freed. Creates the ImGui context with the dark style if there is none yet (the renderer's `UIPass` usually made it already, to build the font atlas).

**tick**:
1. `io.MouseDown[0..2]` from `mouseLeft`, `mouseRight`, `mouseMiddle`.
2. Pending `Input::text` goes to `io.AddInputCharactersUTF8` and is cleared.
3. `ImGuiKey_Backspace` and `ImGuiKey_Tab` from the `BACKSPACE` and `TAB` bits.
4. `io.MousePos` from `mousePos` while the window has focus; `io.DisplaySize` from `screenSize`.
5. `io.DeltaTime` from SDL's performance counter (1/60 the first frame); under a fixed frame clock (`RunArgs::deterministic()`, captures and probes) it is the frame `dt`, so ImGui animations are reproducible.
6. `ImGui::NewFrame()`.
7. If `io.WantCaptureMouse`: clears `leftClick`, `rightClick`, `middleClick`, `leftDown`, `rightDown`, `middleDown`. Otherwise copies `mouseLeft/Right/Middle` into `leftDown/rightDown/middleDown`.

The frame is ended and drawn by the renderer's `UIPass` (`ImGui::Render`).

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Input](../components/Input.md) | readwrite | tick | read for ImGui; text consumed; clicks and `*Down` cleared over ImGui |
| [RunArgs](../components/RunArgs.md) | read | tick | optional: fixed DeltaTime under a fixed frame clock |

## Side effects

- `ImGui::NewFrame()` every tick: every system that draws an ImGui window (Time, DebugMenu, WorldStepper, SphereView, GaitView, ...) must run after `UI` in the same frame.
- May create the ImGui context. Creates SDL cursors it never frees.

## Order and dependencies

Right after `Input` (`common/desktop.json`). The scene needs the `ui` pass for anything to show; without it `NewFrame` is still called. Scenes: every scene that includes `common/desktop.json`.

## Tests

No unit test (stubbed in `tests/support/test_systems.cpp`). The capture `tests/capture/worlds_stepper.capture.json` clicks ImGui buttons through it; `base_interactive.capture.json` toggles the grass checkbox of DebugMenu.
