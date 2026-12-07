# scripts/01_bloch_and_measurement.py
import os
import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, DensityMatrix
from qiskit.visualization import plot_bloch_multivector, plot_histogram
from qiskit_aer import AerSimulator

os.makedirs("outputs", exist_ok=True)


def visualize_bloch_spheres():
    # 1. Trạng thái chuẩn B92: |0> và |+> (góc Bloch = 90 độ, tích vô hướng = 1/sqrt(2))
    qc_0 = QuantumCircuit(1)
    qc_plus = QuantumCircuit(1)
    qc_plus.h(0)

    # 2. Trạng thái tổng quát theo Bennett (1992): |psi(theta)> = Ry(pi/3)|0> (góc Bloch = 60 độ)
    qc_gen = QuantumCircuit(1)
    qc_gen.ry(np.pi / 3, 0)

    sv_0 = Statevector(qc_0)
    sv_plus = Statevector(qc_plus)
    sv_gen = Statevector(qc_gen)

    print("=== THÔNG SỐ TOÁN HỌC TRẠNG THÁI B92 ===")
    print(f"|0>   Statevector: {np.round(sv_0.data, 4)}")
    print(f"|+>   Statevector: {np.round(sv_plus.data, 4)}")
    print(f"|<0|+>|          = {abs(sv_0.inner(sv_plus)):.4f} (Lý thuyết: {1/np.sqrt(2):.4f})")
    print(f"|<0|+>|^2        = {abs(sv_0.inner(sv_plus))**2:.4f}")
    print(f"Density Matrix |+><+|:\n{np.round(DensityMatrix(sv_plus).data.real, 4)}")
    print(f"|<0|psi(60°)>|   = {abs(sv_0.inner(sv_gen)):.4f} (Lý thuyết: cos(30°) = {np.cos(np.pi/6):.4f})")

    # Lưu các hình mặt cầu Bloch
    fig0 = plot_bloch_multivector(sv_0, title="B92: State |0> (Bit 0) - Bloch (0, 0, 1)")
    fig0.savefig("outputs/01_bloch_state0.png", dpi=200, bbox_inches="tight")
    plt.close(fig0)

    fig1 = plot_bloch_multivector(sv_plus, title="B92: State |+> (Bit 1) - Bloch (1, 0, 0)")
    fig1.savefig("outputs/01_bloch_state_plus.png", dpi=200, bbox_inches="tight")
    plt.close(fig1)

    fig_gen = plot_bloch_multivector(
        sv_gen, title="Bennett (1992) General Nonorthogonal State Ry(pi/3)|0>"
    )
    fig_gen.savefig("outputs/01_bloch_general_state.png", dpi=200, bbox_inches="tight")
    plt.close(fig_gen)


def visualize_circuit_and_measurements():
    # Vẽ mạch minh họa: Alice gửi Bit 1 (|+>), Bob đo ở cơ sở Z (ra |1> là Conclusive)
    qc_demo = QuantumCircuit(1, 1)
    qc_demo.h(0)          # Alice: Bit 1 -> |+>
    qc_demo.barrier(label="Quantum Channel")
    qc_demo.measure(0, 0) # Bob đo cơ sở Z
    fig_circ = qc_demo.draw("mpl")
    fig_circ.savefig("outputs/01_b92_circuit_example.png", dpi=200, bbox_inches="tight")
    plt.close(fig_circ)

    # Mô phỏng phân bố xác suất đo cho cả 4 trường hợp của B92
    sim = AerSimulator()
    cases = [
        (0, 0, "Alice: |0> (Bit 0) | Bob: Basis Z\n-> 100% '0' (Inconclusive)"),
        (0, 1, "Alice: |0> (Bit 0) | Bob: Basis X\n-> 50% '1' (Conclusive: Bit 0)"),
        (1, 0, "Alice: |+> (Bit 1) | Bob: Basis Z\n-> 50% '1' (Conclusive: Bit 1)"),
        (1, 1, "Alice: |+> (Bit 1) | Bob: Basis X\n-> 100% '0' (Inconclusive)"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, (a_bit, b_basis, title) in zip(axes.flat, cases):
        qc = QuantumCircuit(1, 1)
        if a_bit == 1:
            qc.h(0)
        if b_basis == 1:
            qc.h(0)
        qc.measure(0, 0)

        counts = sim.run(qc, shots=2048).result().get_counts()
        plot_histogram(counts, ax=ax, color="#1f77b4")
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_ylim(0, 2300)

    fig.suptitle(
        "Phân bố kết quả đo lường giao thức B92 trên Qiskit (2048 shots/trường hợp)",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout()
    fig.savefig("outputs/01_b92_measurement_histograms.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Đã xuất toàn bộ ảnh Bước 3 vào thư mục outputs/.")


if __name__ == "__main__":
    visualize_bloch_spheres()
    visualize_circuit_and_measurements()