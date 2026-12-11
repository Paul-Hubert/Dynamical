---
title: "src/mlagents/proto"
kind: folder
generated: tools/gen_reference.py
---
# `src/mlagents/proto/`

Root of the vendored ML-Agents protobuf definitions, used as protoc's import directory (`IMPORT_DIRS`) so generated headers are included as `mlagents_envs/communicator_objects/*.pb.h`.

## How it fits together

The `.proto` files are copied unchanged from the ML-Agents fork the trainer uses; `VERSION` records where they come from (fork commit, path in the fork) and the protocol they implement: communication version 1.5.0, package version 4.0.0. CMake globs `mlagents_envs/communicator_objects/*.proto` into `dynamical_mlagents` and generates C++ and gRPC sources into the build tree.

## Files

| File | Role |
|---|---|
| [`VERSION`](../../../src/mlagents/proto/VERSION) | Provenance of the vendored protos (fork commit and path) and the protocol versions |
| `mlagents_envs` | Package folder mirroring the Python package layout (holds communicator_objects) _(not on disk any more)_ |

## Subfolders

- [`mlagents_envs/`](src__mlagents__proto__mlagents_envs.md): Package folder of the vendored protos, mirroring `mlagents_envs` of the Python trainer so the import paths match.

