# GeneCoder

[![Documentation](https://img.shields.io/badge/docs-online-blue)](https://d0ttino.github.io/GeneCoder/)
[![Coverage Status](coverage.svg)](https://codecov.io/gh/d0tTino/GeneCoder)

GeneCoder is an educational toolkit for exploring DNA-based data storage. It provides a command line interface and a GUI for encoding and decoding files into simulated DNA sequences.

## Reproduce the storage experiment

From this checkout, install GeneCoder in a fresh Python 3.12 virtual environment and run the verifier against the installed CLI:

```sh
python -m pip install .
python scripts/verify_storage_experiment.py experiment-output
```

Choose a new output directory. The verifier keeps the input, configuration, encoded and received FASTA, CLI logs, decoder output or failure record, and a compact observations file. It uses the standard library to check the saved artifacts independently of GeneCoder’s metrics.

For the supplied 64-byte payload and seed, uncoded and Reed–Solomon trials changed the same two payload positions. The uncoded result differed from the input. The protected trial recovered every byte. A second protected run reproduced the received sequence. The suite also exercises rejection under severe damage, deletion, insertion and a zero-event draw.

[Experiment protocol, measured results and limits](docs/storage_experiment.md) · [Reference observations](artifacts/experiments/base4-rs/observations.json)

## Other workflows

The `genecli` and `genecoder` commands share an entry point. Bundles accept YAML or JSON. Each invocation creates a fresh run under the directory supplied to `--cache-dir`. A successful decoder can produce incorrect bytes. For completed bundles, inspect `metrics.recovery.exact` in the decoded file’s JSON sidecar.

`configs/gold.yaml` and `configs/fountain_nanopore_pipeline.yaml` are experimental named-channel configurations. Their channels can produce reads that the decoder rejects. Optional simulators can use fallback implementations. Neither preset establishes performance on a physical sequencer. The verified experiment above uses the explicitly seeded probability channel.

Additional material covers the [CLI and GUI](docs/usage.md), [bundles](docs/bundles.md), [plugins](docs/plugins.md), [deployment](docs/deployment.md) and [roadmap](docs/product_strategy.md).

### Selecting Illumina profiles

The Illumina simulator ships with platform-aware presets covering MiSeq V3, HiSeq high-coverage runs and NovaSeq S4 throughput. Pick a profile on the command line with `--illumina-profile`:

```bash
# Drive the built-in simulator with NovaSeq-scale coverage
genecli decode --simulator illumina --illumina-profile novaseq_s4 \
  --input-file encoded/message.fasta --output-file simulated.fasta

# Override a channel config without editing YAML
genecli channel run configs/illumina_profile.yaml --illumina-profile hiseq_high_coverage
```

Bundle configurations can also lock the preset under `pipeline.illumina_profile` so sweeps stay reproducible. For example, `configs/illumina_profile.yaml` now demonstrates the higher-coverage HiSeq preset alongside the quality distribution hook.

See [docs/channel_profiles.md](docs/channel_profiles.md) for a full summary of built-in Illumina and Nanopore presets, their error rates, and usage examples.

## Introductory notebooks

Introductory Jupyter notebooks with encoding and decoding examples are available in the [notebooks/](notebooks) directory. A small series of lessons covers the basics:

- [1_encoding_basics.ipynb](notebooks/lessons/1_encoding_basics.ipynb) – introduction to encoding and decoding
- [2_fec_basics.ipynb](notebooks/lessons/2_fec_basics.ipynb) – fundamentals of forward error correction
- [3_running_simulators.ipynb](notebooks/lessons/3_running_simulators.ipynb) – running simple simulators

Launch Jupyter with:

```bash
scripts/launch_jupyter.sh
```

GeneCoder's long-term goal is to provide an integrated research platform that
bridges encoding algorithms with sequencing and synthesis simulations while
remaining easy to extend. The guiding ideas are summarized in
[docs/DEVELOPMENT_VISION.md](docs/DEVELOPMENT_VISION.md).

### Disclaimer

GeneCoder is intended for educational simulations only. It should not be used to
handle personal or medical DNA data.

## Features

- Experimental Gold preset at `configs/gold.yaml` for exploring a named channel.
- Rich SequenceBatch manifests and oligo metadata for every encode step.
- One-click HTML manifest export for dashboards, notebooks and quick-sharing demos.
- Flet-based GUI with analysis plots and an enhanced 3D helix viewer.
- Base5 and base6 alphabet options for alternative nucleotide letters. These
  modes remap the standard ACGT symbols but **do not increase capacity**.
- Chamaeleo-backed codecs (GC, Fountain, Goldman, Church, Grass, Blawat) available
  via an optional extra for reproducing published DNA storage schemes.
- External read simulators can be invoked with ``--simulator``.
  Extra parameters may be supplied via ``--d2sim-options``,
  ``--dnarsim-options`` or ``--squigulator-options``. The same values can be
  provided using the environment variables ``GENECODER_D2SIM_OPTIONS``,
  ``GENECODER_DNARSIM_OPTIONS`` and ``GENECODER_SQUIGULATOR_OPTIONS``.

### Experimental / Extras

> These integrations rely on optional extras and are still stabilising, so expect API shifts between releases.

- Advanced FEC modules such as LDPC, Fountain and RaptorQ (install via Poetry extras).
- AI-assisted decoding through DNAformer and DeepDNA plugins.
- MPI-based pipeline distribution as documented in [docs/mpi.md](docs/mpi.md).

## Usage Metrics

GeneCoder tracks how many oligos are simulated each ISO week. The aggregated
count is stored as ``oligos_per_week`` and serves as the project's key usage
metric. See [docs/metrics.md](docs/metrics.md) for more details.

## Quick Start

GeneCoder requires **Python 3.11+** and uses
[Poetry](https://python-poetry.org/) for dependency management. Review the
[reproducibility guide](docs/reproducibility.md) for recommended OS specs and
seeding tips, then install the dependencies with:

```bash
poetry install --no-interaction
```

GUI and web features are optional. Install their dependencies with:

```bash
poetry install --with gui,web --no-interaction
```

Additional plugins such as DNAformer can be installed via
Poetry's ``--extras`` flag:

```bash
poetry install --extras dnaformer --no-interaction
```

Install the Chamaeleo-backed codecs to try the historical schemes referenced in
the documentation:

```bash
poetry install --extras chamaeleo --no-interaction
```

GeneCoder now uses a single `poetry.lock` across Linux, macOS and Windows.
Previous OS-specific lock files have been removed and the unified lock file
should be used on all platforms.

### Extras Required for the Full Test Suite

Install the following extras to enable all optional features exercised by the
test suite:

| Extras        | Provides                                        |
|---------------|-------------------------------------------------|
| `gui`         | Flet GUI and helix viewer dependencies          |
| `web`         | FastAPI server for the web dashboard            |
| `dev`         | Pytest, Ruff, MyPy, types-PyYAML and Playwright tools |
| `ldpc`        | Low-density parity-check codes                  |
| `fountain`    | Fountain code support                           |
| `bch`         | BCH error-correcting codes                      |
| `raptorq`     | RaptorQ FEC algorithms                          |
| `chamaeleo`   | Chamaeleo-backed codecs (GC, Fountain, Goldman, Church, Grass, Blawat) |
| `dnaformer`   | DNAformer AI codec                              |
| `deepdna`     | DeepDNA FEC plugin                              |

> **FrameD removal notice:** GeneCoder 0.2.0 and later no longer ship the
> FrameD wrapper because the upstream library fell out of maintenance. The LDPC,
> Fountain and RaptorQ extras cover the advanced FEC use cases previously
> handled by FrameD.

Install all groups required for development and testing with:

```bash
poetry install --with gui,web,dev \
  --extras ldpc --extras fountain --extras bch \
  --extras raptorq --extras dnaformer \
  --extras deepdna --no-interaction
```

Installing all extras downloads many large packages such as Flet and
framework backends. Expect the installation to consume around **2&nbsp;GB** of
disk space and take roughly **10&nbsp;minutes** on a typical broadband
connection. FrameD support has been removed because the upstream LGPL bundle is
no longer maintained; use the LDPC, Fountain or RaptorQ extras when you need
advanced forward-error-correction.

For running GeneCoder without any network access see the [offline usage guide](docs/offline_usage.md) and the [offline setup notes](docs/installation.md#offline-setup).


Desktop packages are available on the [releases page](https://github.com/d0tTino/GeneCoder/releases).
Download the `.msix` file for Windows or the `.dmg` for macOS and follow your
platform's standard installation prompts.


See [docs/installation.md](docs/installation.md) for detailed setup and testing instructions, including the [mamba-based setup](docs/installation.md#mamba-based-setup) and the [Windows Quick Start](docs/installation.md#windows-quick-start).
- For a quick end-to-end demo see [docs/vertical_slice.md](docs/vertical_slice.md).
- For working inside the VS Code Dev Container see [docs/installation.md#using-the-dev-container](docs/installation.md#using-the-dev-container).

## Development Setup

Install the project in editable mode with development tools:

```bash
poetry install --with gui,web,dev --no-interaction
```

You can also run the helper script to install all optional extras
required by the full test suite:

```bash
scripts/install_extras.sh
```

## Running Tests

Install the development dependencies before executing the test suite:

```bash
poetry install --with dev --no-interaction
poetry run pytest -q
```

Run MyPy after installing the same `dev` extras so stub packages like
`types-PyYAML` are available:

```bash
python -m pip install -e .[dev]
mypy --config-file pyproject.toml --show-error-codes
```


The helper script above installs every extras group, enabling the
full test matrix.

## Parallel Execution

`ChannelPipeline` can execute steps concurrently. Set
`parallel=True` in `ChannelConfig` and choose a `workers` count. Adding
`use_mpi=True` enables distributed runs. See
[docs/parallel.md](docs/parallel.md) for more options and CLI tips. Multi‑node
instructions live in [docs/mpi.md](docs/mpi.md). MPI support requires the
`mpi4py` package and an MPI implementation (MPICH or OpenMPI) but is optional
for local or offline use.


## Continuous Integration

GitHub Actions run linting and tests whenever source code changes. Documentation
or comment-only updates skip the heavy jobs, keeping CI usage efficient.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

GeneCoder is released under the [MIT License](LICENSE).

See [CITATION.cff](CITATION.cff) for citation information.

### Plugins

GeneCoder can be extended through plugins discovered via the
`genecoder.plugins`, `genecoder.fec` and `genecoder.simulators` entry points.
Sample implementations include
[`src/plugins/reverse_codec.py`](src/plugins/reverse_codec.py) and
[`src/plugins/helix_visualizer.py`](src/plugins/helix_visualizer.py).
See the step-by-step
[codec](docs/plugins.md#codec-plugin-walkthrough),
[FEC](docs/plugins.md#fec-plugin-walkthrough) and
[simulator](docs/plugins.md#simulator-plugin-walkthrough) examples in
[docs/plugins.md](docs/plugins.md) for interface expectations and details on
writing and registering new codecs, FEC back-ends or simulators. Minimal
templates live in `plugins-examples/encoder_template` and
`plugins-examples/channel_template`. Plugins are automatically loaded when
using the CLI or GUI. When using GeneCoder as a library call
``genecoder.plugins.load_plugins()`` first to populate the registries.
GeneCoder follows an offline-first design: without a registry URL only plugins
already installed in the environment are loaded. See the [offline usage guide](docs/offline_usage.md) for environment flags and registry opt-in details.

Remote plugin sources can be configured via the environment variables
``GENECODER_PLUGIN_REGISTRY_URL`` and ``GENECODER_PLUGIN_CATALOG_URL``. Set
``GENECODER_PLUGIN_REGISTRY_URL`` to a YAML file with package names to install
via the ``genecli plugin install-registry`` command (or the
:func:`genecoder.plugins.install_registry_plugins` function) and ``GENECODER_PLUGIN_CATALOG_URL`` to a JSON or YAML catalog
used by the ``genecli plugin`` commands. The catalog URL may be an HTTP(S)
address or a local file via ``file://``.

```bash
export GENECODER_PLUGIN_REGISTRY_URL=https://example.com/registry.yaml
export GENECODER_PLUGIN_CATALOG_URL=https://example.com/catalog.yaml
```

GeneCoder works fully offline unless these variables are set. Plugins are loaded
from packages already installed in the current Python environment. No network
requests are made by the plugin manager when the registry and catalog URLs are
unset. For air‑gapped deployments set them to empty strings to disable remote
lookups entirely:

```bash
export GENECODER_PLUGIN_REGISTRY_URL=
export GENECODER_PLUGIN_CATALOG_URL=
```

Install registry packages with:

```bash
genecli plugin install-registry --allow-registry
```

The `--allow-registry` flag is required to opt in to downloading and
executing third-party code. Only use registries from trusted sources.
Every registry entry must include either a `checksum` or a `signature`
which is verified during installation. Set `GENECODER_PLUGIN_PUBLIC_KEY`
to the public key path when using signatures.

For details on submitting scores to the plugin challenge and viewing the
leaderboard interface see the
[Challenge Scoreboard](docs/plugins.md#challenge-scoreboard) section.

### Web Server Environment Variables

Several environment variables control optional behaviour of the FastAPI server:

- `GENECODER_REDIS_URL` – URL to a Redis instance used for request rate
  limiting. When set, the server initializes `fastapi-limiter` with this Redis
  backend and enforces a basic limit of 5 requests per second on chunk upload
  and download endpoints. If unset, no rate limiting is applied.
- `GENECODER_RATINGS_PATH` – file path for storing plugin rating information.
  Ratings submitted via the `/plugins/rate` endpoint are loaded from and written
  back to this JSON file on server shutdown, letting ratings persist between
  restarts. Ratings can be fetched with `GET /plugins/rate`.
- `GENECODER_CORS_ORIGINS` – comma-separated list of allowed origins for
  Cross-Origin Resource Sharing (CORS). The default `*` permits requests from any
  origin. Restrict this variable to limit which web clients may call the API.
- `GENECODER_DATA_DIR` – directory used to cache simulator profiles
  (default `~/.genecoder/data`).
- `GENECODER_PROFILE_DIR` – optional path with pre-downloaded profiles for
  running simulators offline.
