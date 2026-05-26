# ghz-example

Multi-qubit entanglement on [QDevOps](https://qdevops.io). Submits an
n-qubit GHZ state — the natural generalisation of the Bell pair —
runs it on the simulator, prints the counts + fidelity.

> Infrastructure trust comes from examples. If this repo's CI is green,
> the SDK, the API, the dispatcher, the worker, and the simulator are
> all healthy end-to-end on the GHZ circuit family.

## What it does

1. Submits the built-in `ghz` circuit to `simulator` with
   `params: {shots: 4096, nQubits: 3}`.
2. Polls until the run reaches a terminal state.
3. Prints the top counts and the **fidelity** — the fraction of shots
   that landed on `|00…0>` or `|11…1>`.
4. Exits non-zero on the simulator if fidelity < 0.95.

For `nQubits=3`, a noiseless simulator returns ~50/50 `000`/`111` and
fidelity ~1.0. As you raise `nQubits` the entanglement gets harder to
prepare on noisy backends but the simulator stays at ~1.0.

## Run it

You need a [QDevOps account](https://qdevops.io), a project, and a PAT
with the `runs:rw` scope.

```bash
pip install -r requirements.txt

export QDEVOPS_API_TOKEN=qass_pat_...
export QDEVOPS_PROJECT_ID=42

python ghz.py
```

| Variable           | Default                | Meaning                                        |
| ------------------ | ---------------------- | ---------------------------------------------- |
| `QDEVOPS_BACKEND`  | `simulator`            | `simulator`, `ibm`, or `braket`                |
| `QDEVOPS_SHOTS`    | `4096`                 | Number of shots                                |
| `QDEVOPS_NQUBITS`  | `3`                    | GHZ width; clamped to `[2, 12]`                |
| `QDEVOPS_BASE_URL` | `https://qdevops.io`   | Override for self-hosted / staging deployments |

## Expected output

```
ghz-example: submitting ghz on simulator (nQubits=3, shots=4096, project=42)
ghz-example: queued runId=123456 — waiting…
ghz-example: counts (top 4) = {'000': 2031, '111': 2065, '001': 0, '010': 0}
ghz-example: fidelity = 1.0000 (min on simulator: 0.95)
ghz-example: duration = 47 ms
```

## CI

`.github/workflows/run.yml` runs this example against the simulator on
every push, every PR, and weekly via cron. Secrets needed (org-level
or repo-level):

- `QDEVOPS_API_TOKEN`
- `QDEVOPS_PROJECT_ID`

CI cleanly skips the live run if either secret is missing (forks stay
green), but emits a `::notice` annotation so the absence is visible
in the workflow summary.

## See also

- [bell-example](https://github.com/qdevops-io/bell-example) — 2-qubit minimal entanglement
- [vqe-example](https://github.com/qdevops-io/vqe-example) — variational quantum eigensolver
- [compare-example](https://github.com/qdevops-io/compare-example) — side-by-side error mitigation
- [reproducibility-example](https://github.com/qdevops-io/reproducibility-example) — pinned environments
- [rerun-example](https://github.com/qdevops-io/rerun-example) — re-execute a previous run
- [qdevops-python-sdk](https://github.com/qdevops-io/qdevops-python-sdk) — the SDK itself

## License

Apache-2.0 — see [LICENSE](./LICENSE).
