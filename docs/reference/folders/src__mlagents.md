---
title: "src/mlagents"
kind: folder
generated: tools/gen_reference.py
---
# `src/mlagents/`

The engine side of the ML-Agents protocol 1.5.0 (docs/physical-agents/mlagents-bridge.md): a gRPC client of the trainer's `UnityToExternalProto.Exchange` service and the side-channel codecs. Built as `dynamical_mlagents` with the vendored protos compiled by protoc / grpc_cpp_plugin.

## How it fits together

`MlAgentsClient` (client.h) connects to `localhost:<port>` (Python is the server), waits for it to be ready, and issues each `Exchange` once, awaiting it in 1 s slices so a stop request is noticed within a second without resending a message; `initialize` performs Unity's two-call initialisation (init output -> init input, then an empty message -> the first command, with a 60 s connect timeout); `exchange` sends a `UnityOutputProto` and returns the next `UnityInputProto`. Status `Closed` when the trainer answers with a header other than 200 (400 on close), `Stopped` on CTRL_C, `Failed` with `error` on gRPC errors.

`side_channels.h` encodes and decodes side-channel payloads ([16-byte channel id in bytes_le order][int32 length][bytes]): the environment parameters channel (float values and samplers), the engine configuration channel (read and ignored), and the stats channel (engine -> trainer, `writeStat` with Average / MostRecent / Sum / Histogram aggregation). Used by `TrainHost::serve` and `WorldsEnvironment::write` in src/train.

## Files

| File | Role |
|---|---|
| [`client.cpp`](../../../src/mlagents/client.cpp) | gRPC channel (unlimited message sizes), async Exchange with 1 s waits, cancellation on stop, header status checks, the initialisation sequence |
| [`client.h`](../../../src/mlagents/client.h) | `MlAgentsClient`: initialise and exchange over gRPC, Status |
| [`side_channels.cpp`](../../../src/mlagents/side_channels.cpp) | UUID parsing to bytes_le, payload split / join, little-endian field codecs, the message readers and `writeStat` |
| [`side_channels.h`](../../../src/mlagents/side_channels.h) | Channel ids, message reader / writer, env-param, engine-config and stats message types |
| `proto` | Vendored ML-Agents protobuf definitions (see src/mlagents/proto) _(not on disk any more)_ |

## Subfolders

- [`proto/`](src__mlagents__proto.md): Root of the vendored ML-Agents protobuf definitions, used as protoc's import directory (`IMPORT_DIRS`) so generated headers are included as `mlagents_envs/communicator_objects/*.pb.h`.

