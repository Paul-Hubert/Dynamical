# src/train

The headless training host: the code of `dynamical_train` (`TrainingEnv.exe`, built with `DYNAMICAL_TRAIN=ON`; library
`dynamical_train_core`, entry point `src/train_main.cpp`). It has no Vulkan, SDL or OpenXR, no frame loop: the scene's worlds
step as fast as the CPU allows, and it talks to the ML-Agents trainer (`mlagents-learn`, the fork's Python) through
`src/mlagents`. Protocol and launch conventions: docs/physical-agents/mlagents-bridge.md, docs/physical-agents/simulation.md.
It defines no registry components or systems; it pushes the `AgentEnvParams` context variable into every world and reads
`AgentIO` (context variable or components), `AgentsReset`, `WorldClock`, and the `Sandbox` / `AnimalBot` / `HumanBot` contexts
for evaluations.

## Files

| File | What |
|---|---|
| `environment.h` | `TrainerEnvironment`: the interface served after the handshake (`reset`, `step(input)`, `write(output)`) |
| `train_host.h` | `TrainHost`: the modes, the trainer loop, environment parameters |
| `train_host.cpp` | `run()` (mode dispatch), `serve()` (handshake and RESET / STEP / QUIT loop), `agents()` (mode=train), `null()`, `bench()`, `recordDemo()` (a `.demo` file in demo_loader.py's layout), `eval()` (HumanBot policy evaluation with ONNX), env params loading, writing and pushing |
| `animal_host.cpp` | The animal side: `animalWorlds()`, `animalDemoProblem()`, `recordAnimalReplay()`, `writeAnimalChecks()`, `evalAnimals()` (an `AnimalBot` policy over var.episodes, summary JSON, replay) |
| `sandbox_host.cpp` | The sandbox side: `sandboxWorlds()`, `signals()` (mode=signals), `evalSandbox()` (var.seconds of the worlds, a summary JSON, a series every 10 s, a top-down replay at 10 Hz) |
| `worlds_env.h`, `worlds_env.cpp` | `WorldsEnvironment`: mode=train over the scene's agent worlds, several behaviours, agents born and ending at their own rate |
| `null_env.h`, `null_env.cpp` | `NullEnvironment`: mode=null, N agents of one behaviour with zero observations and truncated episodes, to measure the trainer's own ceiling |
| `env_params.h`, `env_params.cpp` | `EnvParamStore`: environment parameters by source, `-set:` > the trainer's live value > the `-envParams=` file |
| `env_params_file.h`, `env_params_file.cpp` | `envparams.txt` writer (Unity's format, header with run, behaviour, steps, sha; values in ordinal order, round-trip floats; written to a temp file and renamed) |
| `train_args.h`, `train_args.cpp` | `parseTrainArgs`: the Unity-style flags (`-nographics`, `-batchmode`, `--mlagents-port`, `-logFile`, `-envParamsOut=`, `-envParams=`, `-gitSha=`, `-set:<name>=<value>`); the rest are `key=value` run arguments |
| `process_control.h`, `process_control.cpp` | The stop flag: on Windows a console handler for CTRL_C / CTRL_BREAK / CTRL_CLOSE; loops poll `stopRequested()` and exit 0 |

## The training executable

`src/train_main.cpp`: installs the stop handler, parses the trainer flags then the run arguments (`parseRunArgs`; any error
exits 1), opens the log file the trainer passes, starts Tracy with `profile=true`, initialises Jolt, registers the
simulation systems (and the ONNX policy systems when built with it), loads the scene from `resources/` next to the executable
(no renderer allowed; default scene `walker_train`, or `null` for mode=null), writes `scene.resolved.json` next to the log,
and runs `TrainHost::run()`. It never changes the working directory and never writes `config.7.json`.

`TrainHost::run()` picks the mode (`mode=`, default `train`): for train, the envparams header names the first behaviour of
the scene; it loads `-envParams=` and `-set:` (a missing file exits 1) and writes `-envParamsOut=` once; then `bench`,
`null`, `train` (`agents()`), `record-demo`, `signals`, or `eval` (sandbox worlds, animal worlds, or the HumanBot eval).
Exit codes: 0 on QUIT, header 400 or a stop signal; 1 on bad arguments; 2 on a lost connection or a malformed STEP.

## The ML-Agents bridge (`serve`)

1. `MlAgentsClient` connects to the trainer's gRPC server on `localhost:<port>` (the engine is the client, as Unity).
2. Initialisation: sends `UnityRLInitializationOutputProto` (name `Dynamical`, communication 1.5.0, package 4.0.0,
   capabilities incl. hybrid actions, variable length observations, multi-agent groups), receives the seed and the first
   command. The environment is created from the seed (`agents()`: `runner.restart(seed)`, `pushEnvParams()`, a new
   `WorldsEnvironment` with `threads=` workers).
3. Loop: side channel messages of the input are read: float environment parameters go to `EnvParamStore::setLive` (then
   `envparams.txt` is rewritten when values changed and the values pushed to every world's `AgentEnvParams`); samplers and the
   engine configuration are logged and ignored. QUIT exits 0; RESET calls `env->reset()`; STEP calls `env->step()` (an error
   exits 2). Then `env->write(output)` and `client.exchange(output, input)`.

## How WorldsEnvironment gathers agents

- An agent is either the world's `AgentIO` context variable (one agent per world: sphere roll, walkers; its id is the world's
  index, it is gathered every window) or any entity with an `AgentIO` component (pursuit, the sandbox; ids from `worldCount()`
  upward, given the first time, kept across episodes).
- `check()` (before serving): the scene has worlds, each has an agent (or `AgentsReset`), every agent has a behaviour, agents
  of a behaviour share one layout (observation size, sensors, actions, branches), all worlds share the decision period.
- `gather()`: per world, the context agent, then the components that are `requested` or `done`, sorted by entity (a view's
  order changes when components are removed); `requested` is cleared and the slot (world, entity) is appended to its
  behaviour's `pending`. The first agent of a behaviour fixes its layout; a different one later is an error.
- `step(input)`: for each behaviour, the number of actions must equal the agents of the last output that were not done;
  actions are copied in output order into `AgentIO::action` / `discrete` (sizes and branch ranges checked); done agents get
  zeros. Then `runner.step(period, executor)` window after window until some agent is pending (at most 100000 windows).
- `write(output)`: per behaviour, an `AgentInfoProto` per pending agent (id, reward, done, max_step_reached = done and
  truncated, the vector observation under `sensor_name`, then each sensor; a buffer sensor has shape [rows, size] with
  dimension properties 4, 1), recorded as `sent`. The brain parameters of a behaviour go out with its first output. Stats of
  all agents are averaged per key and sent once per window on the stats side channel with their aggregation; a component's
  stats are cleared after sending, a context agent rewrites its own.
- `reset()`: clears the groups, sets `reset_requested` on the context agent and `AgentsReset::requested`, runs only the
  observe lane of every world (`fixed_observe_only`) and gathers.

## Main types and entry points

`TrainHost`, `TrainerEnvironment`, `WorldsEnvironment` (with its private `Slot` (world, entity) and `Group` (layout,
pending, sent, done, brain_sent)), `NullEnvironment` (`Config`: behaviour `HeidelBotBehavior`, 25 agents, 1000 decisions,
138 x 2 observations, 120 actions), `EnvParamStore`, `EnvParamsFile`, `TrainArgs`.

## Systems

None are registered here.

Tests: `tests/protocol/null_env.cpp` (P3.1, P3.3, P3.5, env params precedence), `tests/protocol/ctrl_c.cpp` (P3.4),
`tests/protocol/multi_env.cpp` (MA.1 to MA.5), `tests/protocol/sphere_env.cpp` (SR.9, SR.10), with the `MockTrainer`
(`tests/support/mock_trainer.*`); the slow L3.1 runs the real trainer against mode=null.
