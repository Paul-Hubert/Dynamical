# FixedCamera

`FixedCameraSys` · [`src/view/fixed_camera.cpp`](../../../src/view/fixed_camera.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

Places the desktop camera once, at init, at a position looking at a point. PlayerControl can fly it from there.

## Behaviour

**Constructor**: reads `pos` and `look_at` (arrays of three numbers, no validation: a malformed value throws from nlohmann::json).

**init**: `Camera::position = pos`; pitch and yaw from the normalised direction to `look_at` (`pitch = asin(d.y)`, `yaw = atan2(-d.x, -d.z)`). `pos == look_at` gives NaN angles.

**tick**: nothing.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `pos` | [0, 10, 20] | camera position |
| `look_at` | [0, 0, 0] | point looked at |

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Camera](../components/Camera.md) | write | init | position, yaw, pitch |

## Side effects

None.

## Order and dependencies

After `PlayerControl` in the list: its init must run after PlayerControl's init, which places the spawn camera. Scene: test_boxes_view (pos [0, 38, 50], look_at [0, -2, 2]).

## Tests

Stubbed in `tests/support/test_systems.cpp`. The golden "V2.1 test_boxes_view at frame 300" (`tests/capture/worlds_boxes.capture.json`) is shot from its camera unless the shot sets one.
