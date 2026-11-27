# Verified storage experiment

A 64-byte input, two encodings, and the same two observed substitutions in the payload give a small controlled test of error correction. The input is the integer sequence 0 through 63 stored as bytes. Direct base-4 encoding produces 256 symbols. Reed–Solomon adds ten parity bytes, producing 296 symbols. In the recorded trial with global seed 40 and substitution probability 0.01, both payload regions changed at zero-based positions 132 and 251. The additional 40 symbols incurred no edits in this draw. The uncoded decoder returned different bytes. The protected decoder returned the original 64 bytes.

## Reproduce from the checkout

Run these commands in a new Python 3.12 virtual environment. The verifier uses the installed CLI from PATH. These shell commands deliberately run it outside the checkout.

```sh
root=$(pwd)
work=$(mktemp -d)
python -m pip wheel --no-deps . -w "$work/wheels"
python -m pip install "$work"/wheels/genecoder-*.whl
cd "$work"
python "$root/scripts/verify_storage_experiment.py" trial
cmp trial/observations.json "$root/artifacts/experiments/base4-rs/observations.json"
cmp trial/paired-records.json "$root/artifacts/experiments/base4-rs/paired-records.json"
```

Each case preserves its configuration, CLI log, single input FASTA to each stage, and decoded file or failure record. The verifier reads the artifacts using the Python standard library. It constructs the base-4 payload independently, counts changed positions, checks insertion or deletion length accounting, compares the actual output bytes, and checks GeneCoder's recorded hashes. The replay compares sequence contents and outcomes. Run directory names vary. The checked-in reference was reproduced on Linux, CPython 3.12.14, with reedsolo 1.7.0 and PyYAML 6.0.4 in the wheel environment.

## Observations

| Case | Observed edits | Decoder outcome |
| --- | --- | --- |
| Clean, uncoded | 0 | Exact |
| Substitutions, uncoded | 2 of 256 bases | Returned 64 bytes with two incorrect byte positions |
| Substitutions, protected | 2 of 296 bases | Exact |
| Independent execution, same seed and protection | Same positions and received sequence hash | Exact |
| Every protected base substituted | 296 of 296 | Decoder rejected the codeword |
| Rare deletion, probability 1e-12, uncoded | 0 of 256 | Exact |
| Deletion probability 0.01, uncoded | 3 of 256 | Decoder rejected the 253-base record |
| Insertion after every uncoded base | 256 additional bases | Returned a different payload |

The insertion test also verifies that removing the interleaved additions gives back the original sequence. A zero-edit result is admissible at any nonzero probability below one. The extreme cases exercise the limits of the software model.

## Inspect the paired result without GeneCoder

From the checkout, the following reads the saved pair using only Python:

```python
import json
from pathlib import Path
r = json.loads(Path("artifacts/experiments/base4-rs/paired-records.json").read_text())
source = bytes.fromhex(r["payload_hex"])
for name, trial in r["trials"].items():
    edits = [i for i, (a, b) in enumerate(zip(trial["encoded"], trial["received"], strict=True)) if a != b]
    recovered = bytes.fromhex(trial["decoded_hex"])
    print(name, edits, len(recovered), recovered == source)
```

Expected output is `uncoded [132, 251] 64 False` and `protected [132, 251] 64 True`. The complete [observations](../artifacts/experiments/base4-rs/observations.json) include SHA-256 hashes for the encoded sequence, received sequence, and returned bytes when present.

## Changes affecting interpretation

- Each bundle invocation has a fresh directory, even after interruption or a changed input. Decode consumes the actual FASTA handed off by the prior stage. Missing output, unavailable FEC, and a failed channel propagate errors. On decoder exit, the bundle preserves the decoder input hash in failure.json.
- The probability channel makes one draw per opportunity. It counts events as they occur. It previously retried and sometimes forced edits until a length change appeared. Constraint assessment no longer rewrites a damaged read between measurement and decode.
- A completed bundle exposes exact byte equality and both payload hashes. A nonzero decoder exit identifies a failed software stage. Interpreting the cause requires the log and intermediate sequence.
- The installed wheel includes its bundle schema. Source and wheel runs use the declared YAML parser. Legacy named simulators can be constructed through their registry adapters. The Python mutation implementation accepts seeded random generators without relying on incompatible JIT compilation.
- The separate benchmark harness now rejects unsupported insertion, deletion and dropout scenarios. Its canned matrix covers identity controls and base-4 substitutions. Its gates reject empty, partial, duplicate and unrecognized profile sets.

## Boundaries of the evidence

One payload and one matched error pattern establish a working demonstration. They give no estimate of population recovery probability. A broader comparison needs predeclared payloads and seeds, strand counts, redundancy overhead, and all failures in the denominator.

The Gold and Fountain/Nanopore presets are development workloads. Named backends may fall back to simpler implementations, and their aggregate mutation metrics may be inferred from reads. GC-balanced FASTA can include codec markers in the body. Platform accuracy, physical aging, cross-laboratory recovery and general insertion/deletion correction are unvalidated. The direct-probability single-record experiment avoids those dependencies. The historical dashboards, GUI, streaming paths and external tools were outside this verification.

The next experiment should vary payload and seed on this same observed channel, record every trial, and plot exact-recovery fractions against redundancy. Physical validity would require held-out empirical reads and independently documented ground truth.

## Broader regression check

The following selection had 101 passes, two failures, and three skips on this branch. The two integration failures require exact recovery from the RS/Illumina and Fountain/Nanopore fixtures. Their received artifacts could not be decoded under those settings. The three skipped constraint-metrics cases passed an invalid null FEC value in their setup. None of those five cases counts as evidence for preset reliability. The full suite and remote CI were not part of the local experiment.

```sh
python -m pytest -q tests/test_bundle.py tests/test_rs_illumina_pipeline.py \
  tests/test_acceptance_benchmark_depth_and_parity.py tests/test_encoders.py \
  tests/test_fountain_codec.py tests/test_reed_solomon_codec.py \
  tests/test_cli_channel.py tests/test_bundle_cli_integration.py \
  tests/test_channel_sim.py tests/test_channel_run.py tests/test_channel_batch.py \
  tests/test_channel_options_validation.py tests/test_channel_decay_config.py \
  tests/test_preset_constraint_metrics.py
```
