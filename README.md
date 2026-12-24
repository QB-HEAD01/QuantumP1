# QB-SIM01 Grover Search Lab

Ashley Brown's QB-SIM01 is a reproducible, local classical simulation of a three-qubit Grover search circuit.
It builds a phase oracle and diffuser, applies two Grover iterations, and verifies every one of the eight three-bit marked targets.

[Watch the 62-second simulation demo](https://github.com/QB-HEAD01/QuantumP1/releases/tag/qb-sim01-video-v1)

## Scientific result

The exact ideal statevector prediction is 121/128 = 94.53125% marked-state probability for each target.
This is a theoretical/statevector result, not a sampled or physical-hardware result.
Sampled Aer simulator measurements use seed 20261022, 4096 shots per target, and are recorded separately from the exact prediction.
The 0.02 tolerance means each sampled marked-state frequency may differ from 121/128 by at most 0.02 in absolute probability.

## Reproduce

Use Python 3.11 or later in an isolated environment:
`python -m venv .venv`
`.venv\Scripts\python -m pip install -r requirements.txt`
`.venv\Scripts\python reproduce.py verify`
`.venv\Scripts\python reproduce.py results`

To execute the notebook cleanly from the release directory:
`.venv\Scripts\jupyter nbconvert --to notebook --execute --inplace grover_lab_clean.ipynb`

Expected CLI output reports Oracle: 64/64 PASS and Statevector: 8/8 PASS, then eight sampled simulator lines.
Exact statevector verification covers all eight targets at 121/128; measurements are finite seeded samples and will not generally equal the exact value.

## Limitations

This release models an ideal circuit through local Qiskit Aer simulation; it is not an IBM Quantum hardware experiment and does not establish quantum advantage.
A broader quantum-engineering path may extend this work with explicitly separated noisy simulations and authorized hardware studies.

## Contents

- `grover_lab_clean.ipynb` - executable notebook.
- `reproduce.py` - deterministic verification and result-rendering CLI.
- `requirements.txt` - Python dependencies.
