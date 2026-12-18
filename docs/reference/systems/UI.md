---
title: "UI"
kind: system
generated: tools/gen_reference.py
class: "UISys"
scope: "Host"
---
# UI

Starts the ImGui frame from `Input` (mouse, text, Backspace/Tab, display size, delta time) and hides clicks that ImGui wants from the game.

| | |
|---|---|
| Kind | system |
| Class | `UISys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/ui.h:13`](../../../src/view/systems/ui.h#L13), [`src/view/systems/ui.cpp:14`](../../../src/view/systems/ui.cpp#L14), [`src/view/systems/ui.cpp:34`](../../../src/view/systems/ui.cpp#L34) |

## Functionality

`UISys` is the ImGui platform backend of `dynamical`. Its constructor (`ui.cpp:14`) creates SDL system cursors for ImGui's cursor kinds (kept in the system, not freed) and creates an ImGui context with the dark style only when none exists yet (normally the renderer's UI pass already made it to build the font atlas).

Every `tick` (`ui.cpp:34`):

1. copies the raw mouse buttons of `Input` to `io.MouseDown`, forwards pending text (`Input::text`, then clears it), Backspace and Tab key events, the mouse position when the window is focused, and `screenSize` as `io.DisplaySize`;
2. sets `io.DeltaTime` from SDL's performance counter (1/60 on the first frame), or to the frame `dt` when `RunArgs::deterministic()` (captures and probes, `ui.cpp:61`), so ImGui animations are reproducible;
3. calls `ImGui::NewFrame()`; every later system may emit ImGui windows this frame, and the `ui` render pass draws them;
4. if `io.WantCaptureMouse` (the cursor is over a window) it clears `leftClick`/`rightClick`/`middleClick` and `leftDown`/`rightDown`/`middleDown` in `Input`, so game systems do not react to clicks on menus; otherwise it copies the raw `mouseLeft/Right/Middle` to `leftDown/rightDown/middleDown`. The raw `mouse*` fields are left intact (MouseKeyboardInput reads them).

## Lifecycle

### `tick`

Feeds ImGui from `Input`, `ImGui::NewFrame()`, filters `Input`'s clicks/downs by `WantCaptureMouse`.

## Expected behaviour

- `ImGui::NewFrame()` is called exactly once a frame, before any system emits ImGui widgets.
- When the cursor is over an ImGui window, `Input::leftClick`/`leftDown` (and right/middle) are false for the systems after UI.
- Under `RunArgs::deterministic()` ImGui's delta time is the fixed frame dt.

## Ordering

Right after `Input` in `host.pre`; must precede every system that draws ImGui windows (Time, DebugMenu, WorldStepper, the view panels) or reads `leftDown`/`leftClick` (PlayerControl, BoxThrower).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Input`](../components/Input.md) | **RW** (readwrite) | get | Reads mouse, text, keys, focus, screen size; clears `text`; rewrites `leftDown/rightDown/middleDown` and the `*Click` flags. |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`: fixed ImGui delta time. |

## Side effects

- Creates SDL system cursors and possibly the global ImGui context (constructor).
- Begins the global ImGui frame (`ImGui::NewFrame`).

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `devita_view` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `rig_anim` | host.pre |
| `sandbox_view` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `test_boxes_view` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

