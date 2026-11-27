# FixedCamera

| | |
|---|---|
| Class | `dy::FixedCameraSys` (`src/view/fixed_camera.h`, `src/view/fixed_camera.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `pos` ([x, y, z], default (0, 10, 20)): camera position; `look_at` ([x, y, z], default (0, 0, 0)): point looked at |
| Runs | host pre, after `PlayerControl` (its init would overwrite the camera otherwise) |

## Purpose

Places the desktop camera once at init. Used by `test_boxes_view`.

## Behaviour

- **Constructor**: reads `pos` and `look_at` when present (`params["pos"][i].get<float>()`; a malformed array throws).
- **init**: `Camera::position = pos`; direction `normalize(look_at - pos)`; `pitch = asin(dir.y)`, `yaw = atan2(-dir.x, -dir.z)`.
  `pos == look_at` gives NaN angles.
- **tick**: nothing. `PlayerControl` may move the camera afterwards.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Camera` | context | W | `ctx().get` in init |

## Side effects

None.

## Interactions

- After `PlayerControl` in the scene (its preinit creates `Camera`, its init sets the spawn camera). Capture shots with
  a camera override it.

## Tests and scenes

"V2.1 test_boxes_view at frame 300 matches its golden" runs the scene (the shots set their own cameras).
