# src/logic

The simulation library's game logic (`dynamical_sim`): no file sits at this level, everything is in subfolders.

## Subfolders

| Folder | What |
|---|---|
| `systems/` | `System`, `SystemSet` (pre, post and fixed lanes with phases), the chunk streaming systems, `BoxDrop` ([doc](src-logic-systems.md)) |
| `components/` | plain data shared by everything: `Transform`, `RigidBody`, `Ground`, `HeightField`, `Camera`, `VRRig`, `VRInput`, `RenderSettings`, `FrameClock`, `LightingStats`, `ModelRef`, `PointLight` ([doc](src-logic-components.md)) |
| `terrain/` | chunks, the density function, CPU marching cubes, ground curvature, soil patches, ground relief ([doc](src-logic-terrain.md)) |
| `sky/` | time of day, sun and moon, the `Sky` and `Torch` systems ([doc](src-logic-sky.md)) |
| `lighting/` | the CPU part of the irradiance probes ([doc](src-logic-lighting.md)) |
| `vegetation/` | the vegetation library, forests, test scattering ([doc](src-logic-vegetation.md)) |
| `grass/` | grass tiles, the baked rays, height and species fields, texture packing ([doc](src-logic-grass.md)) |
| `settings/` | `Settings` (config file) and graphics levels ([doc](src-logic-settings.md)) |
| `agents/`, `animals/`, `player/`, `sandbox/` | documented by their own groups |

## Systems defined here

None at this level; see the subfolders.
