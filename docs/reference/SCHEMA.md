# Reference data schema

The reference (`docs/reference/`) is generated: `python3 tools/gen_reference.py` reads the JSON files of
`docs/reference/data/` and writes every Markdown page and `docs/reference/index.json`. Edit the JSON, never the
generated pages (each starts with a `generated` front matter key).

```
docs/reference/data/
  meta.json                     commit the data was last checked against
  systems/<Name>.json           one per registered system (registry name) or render pass ("pass:<name>")
  components/<Type>.json        one per component or context variable type (bare C++ type name)
  folders/<path with / as __>.json   one per source folder, e.g. src__logic__agents.json
```

All prose fields are Markdown. Paths are relative to the repository root. Names are bare C++ type names
(`Transform`, not `dy::Transform`; `ThreadSafe<Foo>` is written `Foo`; `std::shared_ptr<ForestField>` is `ForestField`).

## systems/<Name>.json

```json
{
  "name": "ChunkManager",                     // registry name used in scenes (pass:<name> for render passes)
  "kind": "system",                           // "system" | "pass" | "renderer" (renderer-side code reading the registry)
  "class": "ChunkManagerSys",
  "sources": ["src/logic/systems/chunk_systems.h:20", "src/logic/systems/chunk_systems.cpp:40"],
  "scope": "Host",                            // Host | World | Both (from registerSystem); "" for passes
  "needs_renderer": false,
  "params": [ { "name": "seed", "type": "int", "default": "1", "description": "..." } ],
  "summary": "One sentence.",
  "functionality": "Full description, several paragraphs: what it computes and how.",
  "lifecycle": { "preinit": "...", "init": "...", "tick": "...", "finish": "..." },   // omit stages it does not override
  "expected_behavior": ["Invariants and observable behaviour a test or user can rely on."],
  "ordering": "What must run before / after it and why (\"\" if nothing).",
  "components": [
    { "name": "Transform", "access": "read",          // read | write | readwrite
      "ops": ["view", "get"],                          // any of: view, get, try_get, all_of, emplace, emplace_or_replace,
                                                       // patch, replace, remove, erase, destroy_entity, create_entity, on_construct, on_destroy, sort
      "notes": "position of the camera to stream around" }
  ],
  "context": [
    { "name": "ChunkMap", "access": "readwrite", "ops": ["emplace", "get"], "notes": "..." }
  ],
  "side_effects": ["Creates chunk entities (ChunkVolume, ...)", "Schedules taskflow jobs", "GPU uploads", "Writes files", "Logs"],
  "tests": ["TERRAIN.* tests/unit/terrain_normals.cpp"],
  "docs": ["docs/ground.md"]
}
```

`access`: `read` = only reads the data; `write` = only writes (creates, assigns, removes, destroys) without depending on the previous
value; `readwrite` = reads and changes it. Removing a component or destroying an entity that holds it is a write.
A system that only uses a type as a filter in a view (`entt::exclude`, a tag) reads it.

## components/<Type>.json

```json
{
  "name": "Transform",
  "kind": "component",                // component | tag | context (a reg.ctx() variable) | event
  "header": "src/logic/components/transform.h:10",
  "registered_as": "Transform",       // name in registerComponent (scenes), "" if not
  "summary": "One sentence.",
  "description": "What it means, units, frames, invariants.",
  "fields": [ { "name": "position", "type": "glm::vec3", "default": "0", "description": "world, metres" } ],
  "lifecycle": "Who creates it, who removes it, what happens with the entity.",
  "other_accessors": [ { "where": "src/renderer/passes/model_pass.cpp:120", "access": "read", "notes": "..." } ]   // non-system code
}
```

The systems that touch a component are not listed here: the generator gathers them from the system files.

## folders/<path>.json

```json
{
  "path": "src/logic/agents",
  "summary": "One paragraph.",
  "details": "Markdown: how the parts fit together, data flow, entry points.",
  "files": [ { "file": "gait.cpp", "role": "procedural gait systems" } ]
}
```
