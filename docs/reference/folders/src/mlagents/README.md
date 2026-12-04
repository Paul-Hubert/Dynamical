# src/mlagents

The engine side of the ML-Agents protocol, communication version 1.5.0, package 4.0.0 ([docs/physical-agents/mlagents-bridge.md](../../../../physical-agents/mlagents-bridge.md)). Python `mlagents-learn` is the gRPC server on `localhost:<port>`, and the engine is the client that calls `UnityToExternalProto.Exchange` again and again. Built as `dynamical_mlagents` (with `DYNAMICAL_TRAIN`), linked by `dynamical_train_core` and the protocol tests. It has no systems and no components.

## Files

| File | Content |
|---|---|
| [`client.h`](../../../../../src/mlagents/client.h) / [`client.cpp`](../../../../../src/mlagents/client.cpp) | `MlAgentsClient`: `initialize` (the init output, then an empty message whose answer is the first command), `exchange`. Each call is issued once (`wait_for_ready`) and awaited in 1 s slices on a completion queue, so a stop request cancels it within a second. `Status`: `Ok`, `Closed` (header other than 200), `Stopped`, `Failed` |
| [`side_channels.h`](../../../../../src/mlagents/side_channels.h) / [`side_channels.cpp`](../../../../../src/mlagents/side_channels.cpp) | Side channel payloads (`[16-byte id][int32 length][bytes]`, ids in `bytes_le` order), `MessageReader` / `MessageWriter`, the environment parameters channel (float and sampler messages), the engine configuration channel (read, ignored) and the stats channel (`writeStat` with Average, MostRecent, Sum, Histogram) |
| `proto/` | The fork's `.proto` files (`mlagents_envs/communicator_objects/*.proto`) vendored unchanged, and `VERSION` naming the fork commit. CMake compiles them with `protoc` and `grpc_cpp_plugin` into the build directory (`build/proto`). Not documented here |

## Around it

- [src/train](../train/README.md) uses it: `TrainHost::serve` holds the client, and `WorldsEnvironment` / `NullEnvironment` fill `UnityOutputProto` and read `UnityRLInputProto`. Stats from the agents' `AgentIO::stats` go out through `writeStat`. Environment parameters come in through `readEnvParam`.
- Network: one insecure gRPC channel to `localhost:<port>`, with no size limits on messages. Nothing else.

## Tests

- [tests/protocol/side_channels.cpp](../../../../../tests/protocol/side_channels.cpp): `P3.2` (decodes blobs captured from Python and re-encodes them byte for byte), and truncated payloads are refused.
- [tests/protocol/null_env.cpp](../../../../../tests/protocol/null_env.cpp): `P3.1` (the whole exchange against `MockTrainer`, [tests/support/mock_trainer.cpp](../../../../../tests/support/mock_trainer.cpp)).
- [tests/protocol/ctrl_c.cpp](../../../../../tests/protocol/ctrl_c.cpp): `P3.4`.
