# src/qkd_core.py
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error


def get_channel_simulator(p_depol: float = 0.0) -> AerSimulator:
    """Tạo bộ giả lập kênh lượng tử với nhiễu khử phân cực (Depolarizing Noise)."""
    if p_depol <= 0.0:
        return AerSimulator()
    noise_model = NoiseModel()
    noise_model.add_all_qubit_quantum_error(depolarizing_error(p_depol, 1), ["id"])
    return AerSimulator(noise_model=noise_model)


def _extract_single_shot_outcomes(results, count: int) -> list[int]:
    """Trích xuất kết quả đo shots=1 từ đối tượng Result của Qiskit."""
    return [int(next(iter(results.get_counts(i)))) for i in range(count)]


def simulate_b92(
    num_bits: int = 1000,
    f_eve: float = 0.0,
    p_depol: float = 0.0,
    seed: int | None = None,
) -> dict:
    """
    Mô phỏng giao thức B92 (trạng thái |0> và |+>) trên Qiskit.
    - f_eve: Tỷ lệ photon bị Eve chặn theo chiến lược Intercept-Resend (0.0 -> 1.0).
    - p_depol: Xác suất nhiễu khử phân cực của kênh truyền (0.0 -> 1.0).
    """
    rng = np.random.default_rng(seed)
    alice_bits = rng.integers(0, 2, size=num_bits)
    bob_bases = rng.integers(0, 2, size=num_bits)  # 0: cơ sở Z, 1: cơ sở X

    ideal_sim = AerSimulator()
    channel_sim = get_channel_simulator(p_depol)

    # --- PHA 1: EVE CHẶN VÀ ĐO (nếu f_eve > 0) ---
    eve_mask = rng.random(num_bits) < f_eve
    eve_indices = np.where(eve_mask)[0]
    eve_resent: dict[int, tuple[int, int]] = {}

    if len(eve_indices) > 0:
        eve_bases = rng.integers(0, 2, size=len(eve_indices))
        eve_circuits = []
        for idx, e_basis in zip(eve_indices, eve_bases):
            qc_e = QuantumCircuit(1, 1)
            if alice_bits[idx] == 1:
                qc_e.h(0)  # Alice mã hóa bit 1 -> |+>
            if e_basis == 1:
                qc_e.h(0)  # Eve đo trong cơ sở X
            qc_e.measure(0, 0)
            eve_circuits.append(qc_e)

        eve_res = ideal_sim.run(eve_circuits, shots=1).result()
        eve_outcomes = _extract_single_shot_outcomes(eve_res, len(eve_indices))
        for idx, e_basis, e_out in zip(eve_indices, eve_bases, eve_outcomes):
            eve_resent[int(idx)] = (int(e_basis), int(e_out))

    # --- PHA 2: TRUYỀN QUA KÊNH LƯỢNG TỬ & BOB ĐO ---
    bob_circuits = []
    for i in range(num_bits):
        qc = QuantumCircuit(1, 1)
        if i in eve_resent:
            # Eve tái tạo đúng trạng thái sụp đổ sau phép đo
            e_basis, e_out = eve_resent[i]
            if e_out == 1:
                qc.x(0)
            if e_basis == 1:
                qc.h(0)
        else:
            # Trạng thái gốc của Alice: 0 -> |0>, 1 -> |+>
            if alice_bits[i] == 1:
                qc.h(0)

        # Kênh truyền lượng tử (gắn barrier để giữ nguyên cổng id cho NoiseModel)
        if p_depol > 0.0:
            qc.barrier()
            qc.id(0)
            qc.barrier()

        # Phép đo của Bob: basis 0 -> Z, basis 1 -> X
        if bob_bases[i] == 1:
            qc.h(0)
        qc.measure(0, 0)
        bob_circuits.append(qc)

    bob_res = channel_sim.run(bob_circuits, shots=1).result()
    bob_outcomes = _extract_single_shot_outcomes(bob_res, num_bits)

    # --- PHA 3: SÀNG LỌC KHÓA (SIFTING) ---
    # Chỉ giữ lại kết quả đo = 1 (Conclusive):
    # - Đo cơ sở Z ra 1 (|1>) => chắc chắn không phải |0> => Alice gửi |+> (bit 1)
    # - Đo cơ sở X ra 1 (|->) => chắc chắn không phải |+> => Alice gửi |0> (bit 0)
    alice_sifted, bob_sifted = [], []
    for i in range(num_bits):
        if bob_outcomes[i] == 1:
            alice_sifted.append(int(alice_bits[i]))
            bob_sifted.append(1 if bob_bases[i] == 0 else 0)

    sift_len = len(alice_sifted)
    errors = sum(a != b for a, b in zip(alice_sifted, bob_sifted))
    sift_rate = (sift_len / num_bits) * 100.0
    qber = (errors / sift_len) * 100.0 if sift_len > 0 else 0.0

    return {
        "alice_key": alice_sifted,
        "bob_key": bob_sifted,
        "sift_len": sift_len,
        "errors": errors,
        "sift_rate": sift_rate,
        "qber": qber,
    }


def simulate_bb84(
    num_bits: int = 1000,
    f_eve: float = 0.0,
    p_depol: float = 0.0,
    seed: int | None = None,
) -> dict:
    """Mô phỏng giao thức BB84 (4 trạng thái |0>, |1>, |+>, |->) để đối sánh."""
    rng = np.random.default_rng(seed)
    alice_bits = rng.integers(0, 2, size=num_bits)
    alice_bases = rng.integers(0, 2, size=num_bits)
    bob_bases = rng.integers(0, 2, size=num_bits)

    ideal_sim = AerSimulator()
    channel_sim = get_channel_simulator(p_depol)

    eve_mask = rng.random(num_bits) < f_eve
    eve_indices = np.where(eve_mask)[0]
    eve_resent: dict[int, tuple[int, int]] = {}

    if len(eve_indices) > 0:
        eve_bases = rng.integers(0, 2, size=len(eve_indices))
        eve_circuits = []
        for idx, e_basis in zip(eve_indices, eve_bases):
            qc_e = QuantumCircuit(1, 1)
            if alice_bits[idx] == 1:
                qc_e.x(0)
            if alice_bases[idx] == 1:
                qc_e.h(0)
            if e_basis == 1:
                qc_e.h(0)
            qc_e.measure(0, 0)
            eve_circuits.append(qc_e)

        eve_res = ideal_sim.run(eve_circuits, shots=1).result()
        eve_outcomes = _extract_single_shot_outcomes(eve_res, len(eve_indices))
        for idx, e_basis, e_out in zip(eve_indices, eve_bases, eve_outcomes):
            eve_resent[int(idx)] = (int(e_basis), int(e_out))

    bob_circuits = []
    for i in range(num_bits):
        qc = QuantumCircuit(1, 1)
        if i in eve_resent:
            e_basis, e_out = eve_resent[i]
            if e_out == 1:
                qc.x(0)
            if e_basis == 1:
                qc.h(0)
        else:
            if alice_bits[i] == 1:
                qc.x(0)
            if alice_bases[i] == 1:
                qc.h(0)

        if p_depol > 0.0:
            qc.barrier()
            qc.id(0)
            qc.barrier()

        if bob_bases[i] == 1:
            qc.h(0)
        qc.measure(0, 0)
        bob_circuits.append(qc)

    bob_res = channel_sim.run(bob_circuits, shots=1).result()
    bob_outcomes = _extract_single_shot_outcomes(bob_res, num_bits)

    alice_sifted, bob_sifted = [], []
    for i in range(num_bits):
        if alice_bases[i] == bob_bases[i]:
            alice_sifted.append(int(alice_bits[i]))
            bob_sifted.append(int(bob_outcomes[i]))

    sift_len = len(alice_sifted)
    errors = sum(a != b for a, b in zip(alice_sifted, bob_sifted))
    sift_rate = (sift_len / num_bits) * 100.0
    qber = (errors / sift_len) * 100.0 if sift_len > 0 else 0.0

    return {
        "alice_key": alice_sifted,
        "bob_key": bob_sifted,
        "sift_len": sift_len,
        "errors": errors,
        "sift_rate": sift_rate,
        "qber": qber,
    }