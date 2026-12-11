---
title: "src/mlagents/proto/mlagents_envs"
kind: folder
generated: tools/gen_reference.py
---
# `src/mlagents/proto/mlagents_envs/`

Package folder of the vendored protos, mirroring `mlagents_envs` of the Python trainer so the import paths match.

## How it fits together

Contains only `communicator_objects/`; it exists so the protos' `import "mlagents_envs/communicator_objects/..."` statements resolve with `src/mlagents/proto` as the import root.

## Files

| File | Role |
|---|---|
| [`communicator_objects`](../../../src/mlagents/proto/mlagents_envs/communicator_objects) | The ML-Agents communicator message and service definitions |

## Subfolders

- [`communicator_objects/`](src__mlagents__proto__mlagents_envs__communicator_objects.md): The ML-Agents communicator protobuf definitions (package `communicator_objects`), vendored unchanged; compiled to C++ messages and a gRPC stub for `UnityToExternalProto`.

