# src/mlagents

The engine side of the ML-Agents protocol (communication version 1.5.0, package 4.0.0), as Unity's `RpcCommunicator`
speaks it. Python (`mlagents-learn`) is the gRPC server on `localhost:<port>`; the engine is the client and calls
`UnityToExternalProto.Exchange` repeatedly. Built as the static library `dynamical_mlagents` (with gRPC and protobuf) when
`DYNAMICAL_TRAIN` is on; used by `src/train`. It defines no registry components or systems. See
docs/physical-agents/mlagents-bridge.md.

## Files

| File | What |
|---|---|
| `client.h`, `client.cpp` | `MlAgentsClient`: an insecure channel without message size limits; `initialize()` sends the initialisation output and gets the initialisation input (60 s connect timeout), then sends an empty message whose answer is the first command; `exchange()` sends a `UnityOutputProto` and returns the next `UnityInputProto`. Each call is asynchronous and awaited in 1 s slices so a stop request cancels it within a second; status `Ok`, `Closed` (header other than 200, 400 on close), `Stopped`, `Failed` (gRPC error, `error` says which) |
| `side_channels.h`, `side_channels.cpp` | Side channel payloads: `[16-byte id][int32 length][bytes]` little endian, ids in `bytes_le` order (`ChannelId`); the channels of the fork: environment parameters (`readEnvParam`: FLOAT or SAMPLER with uniform / gaussian / multi-range arguments), engine configuration (`readEngineConfig`, accepted and ignored), stats (`writeStat` with `StatAggregation` Average, MostRecent, Sum, Histogram); `MessageReader`, `MessageWriter`; truncated payloads are refused |
| `proto/VERSION` | Where the protos come from: vendored unchanged from the trainer's fork of ML-Agents (commit recorded there) |
| `proto/mlagents_envs/communicator_objects/*.proto` | The protocol messages, compiled by `protobuf_generate` (C++ and gRPC) into the build tree |

### The protos

| Proto | Holds |
|---|---|
| `unity_to_external.proto` | The service `UnityToExternalProto` with its one rpc `Exchange(UnityMessageProto) returns (UnityMessageProto)` |
| `unity_message.proto` | `UnityMessageProto`: a header, a `UnityOutputProto` and a `UnityInputProto` |
| `header.proto` | `HeaderProto`: status (200, 400 on close) and message |
| `unity_output.proto`, `unity_input.proto` | Engine to trainer (`rl_output`, `rl_initialization_output`) and trainer to engine (`rl_input`, `rl_initialization_input`) |
| `unity_rl_output.proto` | `UnityRLOutputProto`: agent infos per behaviour, side channel bytes |
| `unity_rl_input.proto` | `UnityRLInputProto`: actions per behaviour, the command, side channel bytes |
| `unity_rl_initialization_output.proto`, `unity_rl_initialization_input.proto` | Handshake: name, versions, log path, capabilities, brain parameters; seed, versions, capabilities, number of areas |
| `agent_info.proto` | `AgentInfoProto`: reward, done, max step reached, id, action mask, observations, group id and reward |
| `observation.proto` | `ObservationProto`: shape, compression, float data or compressed bytes, dimension properties, observation type, name |
| `agent_action.proto` | `AgentActionProto`: continuous and discrete actions |
| `brain_parameters.proto` | `BrainParametersProto` and `ActionSpecProto`: continuous count, discrete branch sizes, training flag |
| `capabilities.proto` | `UnityRLCapabilitiesProto`: base RL, concatenated PNG observations, compressed channel mapping, hybrid actions, training analytics, variable length observations, multi-agent groups |
| `command.proto` | `CommandProto`: STEP, RESET, QUIT |
| `space_type.proto` | Legacy discrete / continuous space types |
| `agent_info_action_pair.proto`, `demonstration_meta.proto` | Records of a `.demo` file (written by `TrainHost::recordDemo`) and its metadata |
| `custom_reset_parameters.proto`, `engine_configuration.proto` | An empty legacy reset parameters message; a legacy engine configuration (size, quality, time scale, frame rate) |
| `training_analytics.proto` | Analytics the trainer sends (`TrainingEnvironmentInitialized`, `TrainingBehaviorInitialized`) |

## Main types and entry points

`dy::mlagents::MlAgentsClient`, `ChannelId`, `ChannelMessage`, `readChannelMessages` / `writeChannelMessages`,
`EnvParamMessage`, `EngineConfigMessage`, `writeStat`; namespace alias `mlagents::co` = `communicator_objects`.

## Systems

None.

Tests: `tests/protocol/side_channels.cpp` (P3.2: decodes blobs captured from Python and re-encodes them byte for byte;
truncated payloads refused), and through `src/train` the protocol tests with the `MockTrainer`.
