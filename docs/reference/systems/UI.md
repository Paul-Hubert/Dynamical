# UI

| | |
|---|---|
| Class | `dy::UISys` (`src/view/systems/ui.h`, `src/view/systems/ui.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, right after `Input` and before every system that draws ImGui windows |

## Purpose

Starts the ImGui frame of the host: feeds ImGui the mouse, text, keys, display size and time step from `Input`, calls
`ImGui::NewFrame()`, and hides mouse buttons from the 3D systems when ImGui wants the mouse.

## Behaviour

- **Constructor**: creates the eight SDL system cursors (`g_MouseCursors`; they are never set as the cursor nor
  freed). Creates the ImGui context with the dark style only if none exists (normally the renderer's `UIPass`
  already made it to build the font atlas).
- **tick**:
  1. `io.MouseDown[0..2]` from `Input::mouseLeft/Right/Middle`.
  2. If `Input::text` holds text: `io.AddInputCharactersUTF8`, then `Input::text = nullopt` (consumed).
  3. `io.AddKeyEvent` for Backspace and Tab from `on[BACKSPACE]`, `on[TAB]`.
  4. `io.MousePos` from `Input::mousePos` while the window is focused (a capture script sets `MousePos` itself before
     the frame).
  5. `io.DisplaySize` from `Input::screenSize`.
  6. `io.DeltaTime` from `SDL_GetPerformanceCounter` since the last tick (1/60 the first time); replaced by the
     frame's `dt` when `RunArgs::deterministic()` (captures and probes), so the UI is reproducible.
  7. `ImGui::NewFrame()`.
  8. If `io.WantCaptureMouse`: clears `Input::leftClick/rightClick/middleClick` and `leftDown/rightDown/middleDown`.
     Otherwise copies `mouseLeft/Right/Middle` into `leftDown/rightDown/middleDown`. `mouseLeft...` (raw state) are
     never touched.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Input` | context | RW | `ctx().get`; reads the device state, clears `text` and, over a window, the clicks and `*Down` |
| `RunArgs` | context | R | `ctx().find`: `deterministic()` |

## Side effects

- Global ImGui state: creates the context if missing; one `NewFrame()` per tick (the renderer's `UIPass` ends the
  frame and draws it).
- Creates SDL cursors (leaked at exit).

## Interactions

- After `Input`. Every system calling `ImGui::Begin` must run after it in the same frame (`Time`, `DebugMenu`,
  `WorldStepper`, the `*View` systems...).
- Systems that should not react to clicks on a window read `leftClick` / `leftDown` (cleared here) or
  `ImGui::GetIO().WantCaptureMouse`; `MouseKeyboardInput` reads the raw `mouseLeft` on purpose.

## Tests and scenes

No unit test. Exercised by the scripted-input capture checks (`tests/capture/base_interactive.capture.json`,
`tests/capture/worlds_stepper.capture.json`: clicks on the `Worlds` panel).
