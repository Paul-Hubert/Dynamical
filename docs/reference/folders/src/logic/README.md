# src/logic

The simulation: the ECS components and systems both executables share (library `dynamical_sim`). No Vulkan, SDL or OpenXR here; what needs a window is in [src/view](../view/README.md), what draws in [src/renderer](../renderer/README.md). Systems derive from `System` ([systems](systems/README.md)) and are registered by name in `registerSimSystems` ([src/scene](../scene/README.md)).

| Folder | What it holds |
|---|---|
| [agents](agents/README.md) | physical human walker (`HumanBot`), sphere roller, IK (FABRIK) and the kinematic gait, ragdoll building, `AgentIO`, ground fields, walk routes, pursuit fixture |
| [animals](animals/README.md) | animal library and animation, herds, procedural walk (`analyseGait`, `proceduralWalk`), physical animal bodies and agents (`AnimalBot`), steering |
| [components](components/README.md) | components and context variables used across areas: `Transform`, `Camera`, `RigidBody`, `RenderSettings`, `VRRig`, `VRInput`, `FrameClock`, `LightingStats`, `PointLight`, `ModelRef` |
| [grass](grass/README.md) | grass rays baking (`bakeGrass`), blade and plant models, species and height fields, grass textures |
| [lighting](lighting/README.md) | probe volume logic (bricks of probes, L1 light, ray budget) |
| [player](player/README.md) | physical players: input interface, body, legs, hands, grab, hold, body drives, riding |
| [sandbox](sandbox/README.md) | action agents' world: rules of life, reward expressions, the sandbox systems |
| [settings](settings/README.md) | `Settings` (`config.7.json` and `key=value` arguments) and graphics levels (`resources/graphics.json`) |
| [sky](sky/README.md) | sun, moon, sky colours and ambient light from the time of day (`Sky`) |
| [systems](systems/README.md) | `System`, `SystemSet`, chunk streaming and generation systems, `BoxDrop` |
| [terrain](terrain/README.md) | chunks, `TerrainGenerator` (FastNoise2), CPU marching cubes, soil field, ground curve and relief |
| [vegetation](vegetation/README.md) | SpeedTree species library, plants, forests (`ForestField`), scatter and lineup |
