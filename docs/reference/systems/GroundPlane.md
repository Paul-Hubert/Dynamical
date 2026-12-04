# GroundPlane

`GroundPlaneSys` · [`src/logic/agents/ground_field.cpp`](../../../src/logic/agents/ground_field.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Makes a tilted plane the world's ground field: the `std::shared_ptr<GroundField>` context variable that the kinematic walk plants its feet on, and that agents measure heights from. No collider is involved; the physical ground of these worlds is a separate prefab.

## Behaviour

- **Constructor**: reads `pitch` and `roll` (degrees) from the system parameters.
- **preinit**: `insert_or_assign`s a new `PlaneField(pitch, roll)` through the origin, replacing any ground field already there.
- **tick**: nothing.

`PlaneField`: normal n = (−cos p · sin r, cos p · cos r, sin p). Positive pitch rises toward −z (uphill for a walker heading 0), positive roll rises toward +x (its right side). `density(p)` = n · (origin − p), positive under the plane. `below(from, distance)` and `top(x, z)` give the plane's height at (x, z) and its normal (`below` only when that is under `from` and within `distance`). `setTilt` changes the tilt at run time and increments `version`, which makes `GaitFootIK` refit planted prints (the `GaitView` viewer uses it).

Without this system (or `GroundTerrain`), `groundField()` emplaces a level `PlaneField` at y = 0 the first time a system asks.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `pitch` | 0 | degrees about +x; positive rises toward −z |
| `roll` | 0 | degrees about +z; positive rises toward +x |

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [GroundField](../components/GroundField.md) | create, write | preinit | the world's ground: a new `PlaneField` |

## Side effects

None.

## Order and dependencies

Its preinit must come before anything that reads the ground field (the gait systems, `AgentFactory`'s `HumanBot::ground`, `AnimalFactory`, `GaitRoutes`). Terrain variants of the scenes replace it with [GroundTerrain](GroundTerrain.md) (`"systems": { "replace": { "GroundPlane": ... } }`).

Scenes: templates `ik_world` (`ik_check`, `ik_walk_slope`; scene variables `pitch`, `roll`), `ik_demo_world` (`walker_demo_gait`) and `animal_demo_world` (`animal_demo`, `animal_demo_view`).

## Tests

`tests/unit/ik_gait.cpp`: IK.7 (soles fitted on a tilted plane), GAIT.2 (slopes up, down and across), GAIT.7, GAIT.10, GAIT.12 (steep planes). `tests/unit/terrain_walker.cpp`: TW.1, TW.2 (routes on planes), TW.4, TW.7.
