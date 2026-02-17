from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer, AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit.visualization import plot_histogram
from qiskit.quantum_info import Statevector
import matplotlib.pyplot as plt
import io
import base64


# ----------------------------------
# Execute Quantum Circuit
# ----------------------------------
def execute_circuit(qc, mode="ideal"):

    # ---------------------------
    # Choose Simulator Mode
    # ---------------------------
    if mode == "ideal":
        simulator = Aer.get_backend("aer_simulator")

    elif mode == "noisy":
        noise_model = NoiseModel()
        simulator = AerSimulator(noise_model=noise_model)

    else:
        simulator = Aer.get_backend("aer_simulator")

    # ---------------------------
    # Transpile
    # ---------------------------
    compiled = transpile(qc, simulator)

    # ---------------------------
    # Run Simulation
    # ---------------------------
    job = simulator.run(compiled, shots=1024)
    result = job.result()
    counts = result.get_counts()

    # ---------------------------
    # Metrics
    # ---------------------------
    depth = qc.depth()
    gate_count = qc.size()

    # ---------------------------
    # Statevector (JSON Safe)
    # ---------------------------
    statevector_data = None

    if mode == "ideal":
        try:
            qc_no_measure = qc.remove_final_measurements(inplace=False)
            state = Statevector.from_instruction(qc_no_measure)

            # Convert complex numbers into JSON-safe format
            statevector_data = [
                {
                    "real": float(ampl.real),
                    "imag": float(ampl.imag)
                }
                for ampl in state.data
            ]

        except Exception as e:
            print("Statevector generation failed:", e)
            statevector_data = None

    # ---------------------------
    # Histogram Image
    # ---------------------------
    fig1 = plot_histogram(counts)
    buf1 = io.BytesIO()
    fig1.savefig(buf1, format="png")
    plt.close(fig1)
    buf1.seek(0)
    histogram_base64 = base64.b64encode(buf1.read()).decode("utf-8")

    # ---------------------------
    # Circuit Diagram Image
    # ---------------------------
    fig2 = qc.draw(output="mpl")
    buf2 = io.BytesIO()
    fig2.savefig(buf2, format="png")
    plt.close(fig2)
    buf2.seek(0)
    circuit_base64 = base64.b64encode(buf2.read()).decode("utf-8")

    # ---------------------------
    # Return Structured Data
    # ---------------------------
    return {
        "counts": counts,
        "histogram": histogram_base64,
        "circuit": circuit_base64,
        "depth": depth,
        "gate_count": gate_count,
        "statevector": statevector_data
    }


# ----------------------------------
# Build Circuit Dynamically from AI
# ----------------------------------
def build_dynamic_circuit(ai_output):

    qubits = ai_output["qubits"]
    gates = ai_output["gates"]

    qc = QuantumCircuit(qubits, qubits)

    for g in gates:

        if g["target"] >= qubits:
            raise ValueError("Invalid qubit index")

        if g["gate"] == "H":
            qc.h(g["target"])

        elif g["gate"] == "X":
            qc.x(g["target"])

        elif g["gate"] == "CX":
            qc.cx(g["control"], g["target"])

    qc.measure(range(qubits), range(qubits))

    return qc
