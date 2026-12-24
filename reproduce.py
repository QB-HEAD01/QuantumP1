"""QB-SIM01 local simulator reproduction."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from importlib.metadata import version
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

QUBITS = 3
ITERATIONS = 2
TARGETS = tuple(f"{index:03b}" for index in range(8))
IDEAL_PROBABILITY = 121 / 128
SEED = 20261022
SHOTS = 4096
TOLERANCE = 0.02
HISTOGRAM_TARGET = "011"
RESULTS_DIR = Path(__file__).resolve().parent / "results"
RESULTS_FILE = RESULTS_DIR / "measurement-results.json"
HISTOGRAM_FILE = RESULTS_DIR / "QB-HEAD01_Grover_Lab01_Target011_REPRO.png"


def project_relative(path: Path) -> str:
    """Return a stable project-relative display path without personal directories."""
    project_root = Path(__file__).resolve().parent
    return path.resolve().relative_to(project_root).as_posix()


def phase_oracle(target: str) -> QuantumCircuit:
    """Return the original three-qubit phase oracle for a displayed bitstring."""
    if len(target) != QUBITS or any(bit not in "01" for bit in target):
        raise ValueError("Target must be a 3-bit binary string.")
    circuit = QuantumCircuit(QUBITS, name=f"Oracle_{target}")
    for qubit, bit in enumerate(reversed(target)):
        if bit == "0":
            circuit.x(qubit)
    circuit.h(2)
    circuit.mcx([0, 1], 2)
    circuit.h(2)
    for qubit, bit in enumerate(reversed(target)):
        if bit == "0":
            circuit.x(qubit)
    return circuit


def diffuser() -> QuantumCircuit:
    """Return the original three-qubit Grover diffuser."""
    circuit = QuantumCircuit(QUBITS, name="Diffuser")
    circuit.h(range(QUBITS))
    circuit.x(range(QUBITS))
    circuit.h(2)
    circuit.mcx([0, 1], 2)
    circuit.h(2)
    circuit.x(range(QUBITS))
    circuit.h(range(QUBITS))
    return circuit


def grover_circuit(target: str) -> QuantumCircuit:
    """Build the original two-iteration Grover circuit."""
    circuit = QuantumCircuit(QUBITS, name="Grover")
    circuit.h(range(QUBITS))
    for _ in range(ITERATIONS):
        circuit.append(phase_oracle(target).to_instruction(), range(QUBITS))
        circuit.append(diffuser().to_instruction(), range(QUBITS))
    return circuit


def show_environment() -> None:
    """Checkpoint 1: display environment only; no circuit is built or executed."""
    print("Environment type: project-local virtual environment (.venv)")
    print(f"Operating system: {platform.platform()}")
    print(f"Python: {platform.python_version()}")
    for package in ("qiskit", "qiskit-aer", "numpy", "matplotlib"):
        print(f"{package}: {version(package)}")


def run_verification() -> None:
    """Checkpoint 2: run deterministic checks and seeded local simulation."""
    oracle_passes = 0
    for target in TARGETS:
        for basis in TARGETS:
            actual = Statevector.from_label(basis).evolve(phase_oracle(target)).data
            expected = np.zeros(2**QUBITS, dtype=complex)
            expected[int(basis, 2)] = -1.0 if basis == target else 1.0
            assert np.allclose(actual, expected, atol=1e-10)
            oracle_passes += 1

    statevector_results = {}
    for target in TARGETS:
        probability = Statevector.from_instruction(
            grover_circuit(target)
        ).probabilities_dict().get(target, 0.0)
        assert np.isclose(probability, IDEAL_PROBABILITY, atol=1e-10)
        statevector_results[target] = probability

    simulator = AerSimulator()
    measurements = {}
    for index, target in enumerate(TARGETS):
        circuit = grover_circuit(target)
        circuit.measure_all()
        compiled = transpile(circuit, simulator, seed_transpiler=SEED)
        counts = simulator.run(
            compiled, shots=SHOTS, seed_simulator=SEED + index
        ).result().get_counts()
        hits = counts.get(target, 0)
        probability = hits / SHOTS
        assert abs(probability - IDEAL_PROBABILITY) <= TOLERANCE
        measurements[target] = {
            "seed": SEED + index,
            "hits": hits,
            "probability": probability,
            "counts": counts,
        }

    evidence = {
        "classification": "independent local simulator reproduction",
        "configuration": {
            "qubits": QUBITS,
            "iterations": ITERATIONS,
            "shots_per_target": SHOTS,
            "seed": SEED,
            "tolerance": TOLERANCE,
            "ideal_probability": IDEAL_PROBABILITY,
            "bit_order": "Qiskit display order q2 q1 q0",
        },
        "oracle_passes": oracle_passes,
        "statevector_probabilities": statevector_results,
        "measurements": measurements,
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    print(f"Oracle: {oracle_passes}/64 PASS")
    print(f"Statevector: {len(statevector_results)}/8 PASS")
    for target, result in measurements.items():
        print(f"Simulation {target}: {result['hits']}/{SHOTS} ({result['probability']:.4%}) PASS")
    print(f"Machine-readable evidence: {project_relative(RESULTS_FILE)}")


def generate_results() -> None:
    """Checkpoint 3: render fresh saved results; never executes a circuit."""
    if not RESULTS_FILE.exists():
        raise SystemExit("Checkpoint 2 evidence is absent; run `python reproduce.py verify` first.")
    evidence = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
    record = evidence["measurements"][HISTOGRAM_TARGET]
    counts = record["counts"]
    values = [counts.get(state, 0) for state in TARGETS]
    assert sum(values) == SHOTS
    colors = ["#22c55e" if state == HISTOGRAM_TARGET else "#64748b" for state in TARGETS]
    figure, axis = plt.subplots(figsize=(10, 5.5))
    bars = axis.bar(TARGETS, values, color=colors, edgecolor="#334155")
    axis.bar_label(bars, padding=4)
    axis.set(title="QB-SIM01 Local Reproduction — Target 011", xlabel="Measured state", ylabel="Count")
    axis.grid(axis="y", linestyle="--", alpha=0.25)
    figure.tight_layout()
    figure.savefig(HISTOGRAM_FILE, dpi=200, bbox_inches="tight")
    plt.close(figure)
    print(f"Fresh target 011: {record['hits']}/{SHOTS} ({record['probability']:.4%})")
    print(f"Theory: {IDEAL_PROBABILITY:.5%}")
    print(f"Fresh histogram: {project_relative(HISTOGRAM_FILE)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint", choices=("environment", "verify", "results"))
    checkpoint = parser.parse_args().checkpoint
    {"environment": show_environment, "verify": run_verification, "results": generate_results}[checkpoint]()


if __name__ == "__main__":
    main()
