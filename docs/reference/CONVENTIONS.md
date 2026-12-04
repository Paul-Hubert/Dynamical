# Reference docs: conventions

How `docs/reference/` is written and kept up to date. Plain GitHub-flavoured Markdown with relative links only, so the tree exports as is (GitHub, MkDocs, Pandoc, a zip).

## Layout

| Path | Written by | Content |
|---|---|---|
| `README.md` | generator | entry point, indexes of systems, components and folders |
| `systems/<RegistryName>.md` | hand | one page per system (registry name as scenes write it: `Physics`, `AnimalDrive`) |
| `components/<Type>.md` | generator | one page per component / context variable: definition + every system or pass that touches it |
| `folders/<src path>/README.md` | hand | one page per source folder (`folders/src/logic/agents/README.md`) |
| `access-matrix.md` | generator | system x component table |
| `_data/<area>.json` | hand | the machine-readable facts the generator turns into component pages and indexes |

Regenerate with `python3 tools/gen_reference.py` (checks the data, rewrites the generated pages; `--check` fails when they are stale).

## Access words

Per system and per component or context variable, one or more of:

- `read`: reads, never changes (views, `get` used as const, `try_get` to test)
- `write`: assigns without reading what was there (overwrites the whole value, `emplace_or_replace` of a fresh value)
- `readwrite`: reads and changes (`patch`, `get` then modify a field)
- `create`: adds the component / emplaces the context variable (`emplace`, `emplace_or_replace`, `ctx().emplace`)
- `remove`: removes the component / erases the context variable
- `destroy`: destroys entities that carry it
- `observe`: reacts to construct / destroy / update signals (`on_construct`, `on_destroy`, observers)

Combine them: `["create", "readwrite", "remove"]`.

## `_data/<area>.json` schema

```json
{
  "area": "agents-human",
  "folders": ["src/logic/agents"],
  "systems": [
    {
      "name": "Physics",                     // registry name (registerSystem), or the class name if it is not registered
      "class": "PhysicsSys",
      "file": "src/physics/physics_sys.cpp",  // where tick() lives
      "header": "src/physics/physics_sys.h",
      "scope": "Host",                       // Host | World | Both, from registerSystem; "unregistered" otherwise
      "needs_renderer": false,
      "params": ["exit"],                     // scene parameters it reads, [] if none
      "summary": "one sentence",
      "components": [
        { "name": "Transform", "access": ["readwrite"], "when": "tick", "note": "dynamic bodies: interpolated pose written back" }
      ],
      "context": [
        { "name": "PhysicsWorld", "access": ["create", "readwrite"], "when": "init", "note": "" }
      ],
      "side_effects": ["Adds and removes Jolt bodies", "Writes files under ..."],
      "doc": "systems/Physics.md"
    }
  ],
  "consumers": [
    { "name": "ModelPass", "kind": "render pass", "file": "src/renderer/passes/model_pass.cpp",
      "summary": "...", "components": [ ... same shape ... ], "context": [ ... ], "side_effects": [] }
  ],
  "components": [
    {
      "name": "Transform",
      "kind": "component",                   // component | context | tag | signal
      "file": "src/logic/components/transform.h",
      "scene_name": "Transform",             // registerComponent name, null if scenes cannot declare it
      "summary": "one or two sentences",
      "fields": [ { "name": "position", "type": "glm::vec3", "doc": "world position, metres" } ],
      "notes": "lifetime, invariants, who owns it"
    }
  ]
}
```

`when` is one of `preinit`, `init`, `tick`, `finish`, `fixed` (a `FixedSteps` step at the physics rate), `signal`, or a combination like `init,tick`. A component is documented in the area whose folder defines it; other areas only list it in their systems' `components`.

## System page template (`systems/<Name>.md`)

```markdown
# <Name>

`<Class>` · [`file`](../../../src/...) · scope Host/World/Both · renderer yes/no · folder [<folder>](../folders/<folder>/README.md)

<What it is for, in two or three sentences.>

## Behaviour
<Full functionality: what preinit / init / tick / finish each do, in order; the algorithm; what it expects of the scene; the edge cases; what happens with no entity / no context variable.>

## Parameters
| Param | Default | Meaning |

## Components
| Component | Access | When | What for |
(links to ../components/<Type>.md)

## Context variables
| Variable | Access | When | What for |

## Side effects
<everything beyond the components above: entities created or destroyed, physics bodies, GPU uploads, files read or written, network, log lines that matter, processes ended, threads/tasks spawned, randomness>

## Order and dependencies
<Which systems must run before / after, what it relies on them for; scenes that use it.>

## Tests
<Tests that cover it.>
```

## Folder page template (`folders/<path>/README.md`)

Purpose of the folder, a table of its files (one line each), the systems and components it defines (links), how it fits with the folders around it, links to the design docs in `docs/`.
