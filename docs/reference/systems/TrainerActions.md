# TrainerActions

`TrainerActionsSys` · [`src/logic/agents/sphere_roller.h`](../../../src/logic/agents/sphere_roller.h) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The Act phase slot of the training templates. In training, the host writes `AgentIO::action` (and `discrete`) itself between decision windows, so this system does nothing. Viewer and eval scenes replace it with a system that computes actions.

## Behaviour

`tick` is empty. It has no preinit, init or finish. Its only role is to hold the place `TrainerActions@act` in a template's fixed list, so that a scene can swap it with `"systems": { "replace": { "TrainerActions@act": ... } }`:
- `Policy@act` (walker_view, walker_eval, walker_terrain_*, devita_view, sphere_view, vr_roller, wheel_view, the animal views and evals, player_deer),
- `Policies@act` (pursuit_eval, sandbox_eval, sandbox_view),
- `SphereHeuristic@act` (sphere_view_heuristic).

## Parameters

None.

## Components

None.

## Context variables

None.

## Side effects

None.

## Order and dependencies

First of the Act phase systems, before the systems that read the actions (`DriveTargets@act`, `SphereControl`, `Pursuit`, the animal drives). Templates: `humanbot_world`, `humanbot_terrain_world`, `sphere_world`, `sphere_world_hills`, `pursuit_world`, `animal_world`, `animal_terrain_world`, `animal_orders_world`, `sandbox_world`.

## Tests

Indirectly by every training-world test (the host's actions reach the world unchanged): [tests/protocol/sphere_env.cpp](../../../tests/protocol/sphere_env.cpp), [tests/protocol/multi_env.cpp](../../../tests/protocol/multi_env.cpp), [tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) S4.3.
