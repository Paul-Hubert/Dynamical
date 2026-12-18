---
title: "FixedCamera"
kind: system
generated: tools/gen_reference.py
class: "FixedCameraSys"
scope: "Host"
---
# FixedCamera

Places the desktop camera once at init at `pos`, looking at `look_at`.

| | |
|---|---|
| Kind | system |
| Class | `FixedCameraSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/fixed_camera.h:12`](../../../src/view/fixed_camera.h#L12), [`src/view/fixed_camera.cpp:9`](../../../src/view/fixed_camera.cpp#L9), [`src/view/fixed_camera.cpp:14`](../../../src/view/fixed_camera.cpp#L14) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `pos` | vec3 | [0, 10, 20] | Camera position (m, world). |
| `look_at` | vec3 | [0, 0, 0] | Point the camera looks at. |

## Functionality

The constructor (`fixed_camera.cpp:9`) reads `pos` and `look_at` (3-element arrays). `init` (`fixed_camera.cpp:14`) sets `Camera::position = pos`, and pitch/yaw from the normalized direction to `look_at` (`pitch = asin(dir.y)`, `yaw = atan2(-dir.x, -dir.z)`, the engine's -Z-forward convention). `tick` does nothing, so PlayerControl can fly the camera afterwards and captures can still override it.

## Lifecycle

### `init`

Sets the camera pose.

## Expected behaviour

- After init the camera is at `pos` and looks toward `look_at`.

## Ordering

After `PlayerControl`, whose init places the spawn camera first (init runs in list order). Only in `test_boxes_view` (`pos` [0, 38, 50], `look_at` [0, -2, 2]).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Camera`](../components/Camera.md) | **W** (write) | get | Position, yaw and pitch at init. |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `test_boxes_view` | host.pre |

## Tests

- `tests/capture/worlds_boxes.capture.json`, `worlds_stepper.capture.json` (scene `test_boxes_view`)

