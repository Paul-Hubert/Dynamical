# Reference docs: how they are made

`docs/reference/` documents every system, every component (and context variable) and every source folder of the engine.
It is plain Markdown plus JSON so that it exports anywhere (a wiki, a static site, a PDF through pandoc: `ALL.md` is the whole
reference in one file).

| Path | Written by | What |
|---|---|---|
| `systems/<RegistryName>.md` | hand (from reading the code) | one per registered system, and one per render pass (`pass.<name>.md`) |
| `folders/<path with / as ->.md` | hand | one per folder of `src/`: what it holds, file by file |
| `data/<group>.json` | hand, next to the system docs | the access table: what each system reads and writes, and the components each folder defines |
| `components/<Type>.md` | `tools/gen_reference_docs.py` | one per component / context variable, from `data/*.json`: fields, and every system that touches it |
| `README.md`, `ALL.md`, `access.csv` | `tools/gen_reference_docs.py` | index, the whole reference in one file, the access matrix |

Run `python3 tools/gen_reference_docs.py` after changing anything in `data/` or `systems/`. Never edit generated files by hand.

## Updating

When a system changes, update its `systems/*.md` and its entry in `data/*.json` in the same commit, then regenerate.
`python3 tools/gen_reference_docs.py --check` lists registered systems (from `registerSystem("...")` in `src/`) that have no
doc or no access entry, and access entries naming systems that are no longer registered.

## System doc layout (`systems/<RegistryName>.md`)

```
# <RegistryName>

| | |
|---|---|
| Class | `dy::FooSys` (`src/path/foo.h`, `src/path/foo.cpp`) |
| Registered | `src/path/file.cpp` — scope Host / World / Both, needs renderer yes/no |
| Params | `name` (type, default): meaning … or none |
| Runs | host pre / host post / world fixed lane (Every, `@act`, `@observe`), before/after which systems and why |

## Purpose
## Behaviour            (preinit / init / tick / finish, step by step; the expected behaviour, invariants, edge cases)
## Components and context variables
| Name | Kind | Access | How |      (Kind: component / context / tag; Access: R, W, RW; How: view, get, emplace, remove, destroy …)
## Side effects         (entities created/destroyed, Jolt bodies, GPU work, files read/written, threads/tasks, logs, process exit, sockets)
## Interactions         (systems that must run before/after, what it hands over to whom)
## Tests and scenes     (tests that cover it; scenes are listed by the generator in the component docs and README)
```

## Access data (`data/<group>.json`)

```json
{
  "group": "agents",
  "systems": [
    {
      "name": "Fabrik",                       // registry name, exactly as in registerSystem
      "class": "dy::FabrikSys",
      "file": "src/logic/agents/ik.cpp",
      "scope": "World",                       // Host | World | Both | Pass (render pass)
      "summary": "one sentence",
      "access": [
        { "name": "IKChain",  "kind": "component", "access": "R",  "ops": ["view"],            "notes": "chains to solve" },
        { "name": "IKTarget", "kind": "component", "access": "R",  "ops": ["view"],            "notes": "targets posted by other systems" },
        { "name": "Executor", "kind": "context",   "access": "R",  "ops": ["ctx"] }
      ],
      "side_effects": ["writes the solved joint angles back into RigPose"]
    }
  ],
  "components": [
    {
      "name": "IKChain", "kind": "component",  // component | context | tag
      "file": "src/logic/agents/ik.h",
      "summary": "a chain of joints solved by FABRIK",
      "fields": [ { "name": "joints", "type": "std::vector<entt::entity>", "desc": "root first" } ],
      "lifecycle": "emplaced by AgentFactory; destroyed with the rig"
    }
  ]
}
```

`access`: `R` only reads, `W` only writes (or creates / removes), `RW` both. `ops` from: `view`, `get`, `try_get`, `ctx`,
`emplace`, `replace`, `patch`, `remove`, `create_entity`, `destroy_entity`, `observe` (signals / storage hooks), `dispatch`.
Names are the C++ type without namespace. Render passes are entries with `"scope": "Pass"` and `"name": "pass.<name>"`.
