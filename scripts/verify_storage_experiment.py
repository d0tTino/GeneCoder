"""Exercise an installed genecli with ordinary files; verify its saved artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_sequence(path: Path) -> str:
    lines = path.read_text().splitlines()
    check(bool(lines) and lines[0].startswith(">"), f"Missing header: {path}")
    sequence = "".join(lines[1:])
    check(set(sequence) <= set("ACGT"), f"Expected one base4 record: {path}")
    return sequence


def measure(directory: Path, payload: Path, fec: bool, rates: dict, seed: int) -> dict:
    directory.mkdir()
    config = {
        "encode": {"input_files": [str(payload)], "method": "base4_direct"},
        "simulate": {"seed": seed, **rates},
        "decode": {"method": "base4_direct"},
    }
    if fec:
        config["encode"]["fec"] = "reed_solomon"
    cfg = directory / "config.json"
    cfg.write_text(json.dumps(config, indent=2))
    cache = directory / "runs"
    with (directory / "cli.log").open("w") as log:
        run = subprocess.run(["genecli", "bundle", "run", str(cfg), "--cache-dir", str(cache)],
                             stdout=log, stderr=subprocess.STDOUT)
    original = payload.read_bytes()
    encoded_files = list(cache.glob("*/*/encoded/*.fasta"))
    check(len(encoded_files) == 1, f"Expected one encoded artifact. Inspect {directory / 'cli.log'}")
    encoded, = encoded_files
    simulated, = cache.glob("*/*/simulated/*.fasta")
    before, after = read_sequence(encoded), read_sequence(simulated)
    reference = "".join("ACGT"[(byte >> shift) & 3] for byte in original for shift in (6, 4, 2, 0))
    check(before.startswith(reference) if fec else before == reference, "Unexpected payload mapping")
    if rates.get("ins_prob") == 1.0:
        check(after[::2] == before, "Original bases missing between insertions")
    if rates.get("del_prob"):
        survivors = iter(before)
        check(all(base in survivors for base in after), "Deletion-only channel introduced a base")
    manifest = json.loads(simulated.with_suffix(".manifest.json").read_text())
    events = {k: manifest["metrics"][k] for k in ("substitutions", "insertions", "deletions")}
    check(len(after) - len(before) == events["insertions"] - events["deletions"], "Length accounting")
    if not rates.get("ins_prob") and not rates.get("del_prob"):
        check(events["substitutions"] == sum(x != y for x, y in zip(before, after, strict=True)),
              "Substitution count disagrees with saved records")
    changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
    decoded = list(cache.glob("*/*/decoded/*_decoded.bin"))
    result = decoded[0].read_bytes() if decoded else None
    check(len(decoded) <= 1 and (run.returncode == 0) == bool(decoded), "Exit/output disagree")
    if result is not None:
        metrics = json.loads(Path(str(decoded[0]) + ".json").read_text())["metrics"]
        check(metrics["recovery"] == {
            "exact": result == original, "input_sha256": digest(original),
            "decoded_sha256": digest(result), "decoder_input_sha256": digest(simulated.read_bytes()),
        }, "Recovery record disagrees with independent hashes")
    else:
        failure = json.loads((simulated.parents[1] / "failure.json").read_text())
        check(failure["stage"] == "decode" and failure["exit_code"] == run.returncode
              and failure["decoder_input_sha256"] == digest(simulated.read_bytes()), "Failure provenance")
    return {
        "seed": seed, "fec": fec, "rates": rates, "events": events,
        "payload_substitution_positions": [i for i in changed if i < len(reference)]
        if not rates.get("ins_prob") and not rates.get("del_prob") and rates.get("sub_prob", 0) < 1 else None,
        "encoded_nt": len(before), "received_nt": len(after),
        "encoded_sequence_sha256": digest(before.encode()), "received_sequence_sha256": digest(after.encode()),
        "decoded_sha256": digest(result) if result is not None else None,
        "outcome": "exact" if result == original else "different" if result is not None else "decoder_failed",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Fresh directory for inputs, logs and evidence")
    root = parser.parse_args().directory.resolve()
    root.mkdir(parents=True, exist_ok=False)
    payload = root / "payload.bin"
    payload.write_bytes(bytes(range(64)))
    cases = [
        ("clean", False, {"sub_prob": 0.0}, "exact"),
        ("uncoded", False, {"sub_prob": 0.01}, "different"),
        ("protected", True, {"sub_prob": 0.01}, "exact"),
        ("replay", True, {"sub_prob": 0.01}, "exact"),
        ("overload", True, {"sub_prob": 1.0}, "decoder_failed"),
        ("rare_deletion", False, {"del_prob": 1e-12}, "exact"),
        ("deletion", False, {"del_prob": 0.01}, "decoder_failed"),
        ("insert_all", False, {"ins_prob": 1.0}, "different"),
    ]
    rows = {}
    for name, fec, rates, expected in cases:
        row = measure(root / name, payload, fec, rates, seed=40)
        rows[name] = row
        check(row["outcome"] == expected, f"{name}: {row}")
    check(rows["uncoded"]["payload_substitution_positions"] == rows["protected"]["payload_substitution_positions"],
          "Controls experienced different payload damage")
    check(rows["protected"] == rows["replay"], "Seeded replay diverged")
    check(rows["protected"]["events"]["substitutions"] > 0, "Protected trial had no damage")
    check(rows["rare_deletion"]["events"]["deletions"] == 0, "Unexpected deletion")
    check(rows["insert_all"]["events"]["insertions"] == rows["insert_all"]["encoded_nt"], "Insertion count")
    # Preserve both sides of the comparison in a compact, independently readable fixture.
    records = {"payload_hex": payload.read_bytes().hex(), "trials": {}}
    for name in ("uncoded", "protected"):
        runs = root / name / "runs"
        encoded, = runs.glob("*/*/encoded/*.fasta")
        received, = runs.glob("*/*/simulated/*.fasta")
        decoded, = runs.glob("*/*/decoded/*_decoded.bin")
        records["trials"][name] = {
            "encoded": read_sequence(encoded), "received": read_sequence(received),
            "decoded_hex": decoded.read_bytes().hex(),
        }
    (root / "paired-records.json").write_text(json.dumps(records, indent=2) + "\n")
    evidence = {"payload_sha256": digest(payload.read_bytes()), "cases": rows}
    (root / "observations.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(root / "observations.json")


if __name__ == "__main__":
    main()
