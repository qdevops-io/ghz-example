"""GHZ-state example — multi-qubit entanglement on QDevOps.

Submits an n-qubit GHZ state (|0…0> + |1…1>) to the simulator backend,
waits for the result, and prints both the shot counts and the
fidelity (fraction of shots that landed on the two all-equal basis
states).

A noiseless simulator produces ~50/50 |00…0>/|11…1> and a fidelity of
1.0. Increase `QDEVOPS_NQUBITS` to stress the simulator with wider
entanglement (the example refuses values > 12 because the all-zero
and all-ones strings get vanishingly rare for shot-bounded counts).
"""

from __future__ import annotations

import os
import sys
from typing import Any

from qdevops import APIError, Client

MIN_FIDELITY = 0.95


def ghz_fidelity(result: dict[str, Any], n_qubits: int) -> float:
    """Fraction of shots that landed on |0…0> or |1…1>."""
    counts = result.get("counts") or {}
    total = sum(int(v) for v in counts.values())
    if total == 0:
        raise ValueError("run returned zero shots")
    all_zero = "0" * n_qubits
    all_one = "1" * n_qubits
    good = int(counts.get(all_zero, 0)) + int(counts.get(all_one, 0))
    return good / total


def required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        print(f"ghz-example: missing env var {name}", file=sys.stderr)
        sys.exit(2)
    return value


def main() -> int:
    project_id = int(required_env("QDEVOPS_PROJECT_ID"))
    client = Client(
        api_token=required_env("QDEVOPS_API_TOKEN"),
        base_url=os.environ.get("QDEVOPS_BASE_URL") or "https://qdevops.io",
    )
    backend = os.environ.get("QDEVOPS_BACKEND", "simulator")
    shots = int(os.environ.get("QDEVOPS_SHOTS", "4096"))
    n_qubits = int(os.environ.get("QDEVOPS_NQUBITS", "3"))
    if n_qubits < 2 or n_qubits > 12:
        print(
            f"ghz-example: nQubits={n_qubits} outside supported range [2, 12]",
            file=sys.stderr,
        )
        return 2

    print(
        f"ghz-example: submitting ghz on {backend} "
        f"(nQubits={n_qubits}, shots={shots}, project={project_id})"
    )
    try:
        submission = client.submit_run(
            project_id=project_id,
            circuit="ghz",
            backend=backend,
            params={"shots": shots, "nQubits": n_qubits},
        )
    except APIError as exc:
        print(
            f"ghz-example: submit failed: HTTP {exc.status_code} — {exc.message}",
            file=sys.stderr,
        )
        return 1

    print(f"ghz-example: queued runId={submission.run_id} — waiting…")
    try:
        full = client.wait_for_run(submission.run_id, timeout=300.0, poll_interval=2)
    except Exception as exc:
        print(f"ghz-example: wait failed: {exc}", file=sys.stderr)
        return 1

    if full.status != "succeeded" or full.result is None:
        reason = full.failure_reason or f"run terminated as {full.status}"
        print(f"ghz-example: run did not succeed — {reason}", file=sys.stderr)
        return 1

    fidelity = ghz_fidelity(full.result, n_qubits)
    counts = full.result.get("counts") or {}
    top4 = dict(sorted(counts.items(), key=lambda kv: -int(kv[1]))[:4])
    print(f"ghz-example: counts (top 4) = {top4}")
    print(f"ghz-example: fidelity = {fidelity:.4f} (min on simulator: {MIN_FIDELITY})")
    print(f"ghz-example: duration = {full.duration_ms} ms")

    if backend == "simulator" and fidelity < MIN_FIDELITY:
        print(
            f"ghz-example: fidelity {fidelity:.4f} < {MIN_FIDELITY} on simulator — failing.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
