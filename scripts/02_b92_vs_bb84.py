# scripts/02_b92_vs_bb84.py
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath("."))
from src.qkd_core import simulate_b92, simulate_bb84

os.makedirs("outputs", exist_ok=True)


def main():
    n_values = [100, 500, 1000, 2000, 5000]
    b92_rates, bb84_rates = [], []

    print(f"{'N':>6} | {'B92 Sift (%)':>13} | {'B92 QBER':>9} | {'BB84 Sift (%)':>14} | {'BB84 QBER':>9}")
    print("-" * 62)

    for idx, n in enumerate(n_values):
        res_b92 = simulate_b92(num_bits=n, seed=100 + idx)
        res_bb84 = simulate_bb84(num_bits=n, seed=200 + idx)
        b92_rates.append(res_b92["sift_rate"])
        bb84_rates.append(res_bb84["sift_rate"])
        print(
            f"{n:>6} | {res_b92['sift_rate']:>12.2f}% | {res_b92['qber']:>8.2f}% | "
            f"{res_bb84['sift_rate']:>13.2f}% | {res_bb84['qber']:>8.2f}%"
        )

    # Vẽ biểu đồ đối sánh
    x = np.arange(len(n_values))
    width = 0.35
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(x - width / 2, b92_rates, width, label="B92 Thực nghiệm", color="#1f77b4")
    ax.bar(x + width / 2, bb84_rates, width, label="BB84 Thực nghiệm", color="#ff7f0e")
    ax.axhline(25.0, color="#1f77b4", linestyle="--", alpha=0.8, label="B92 Lý thuyết (25.0%)")
    ax.axhline(50.0, color="#ff7f0e", linestyle="--", alpha=0.8, label="BB84 Lý thuyết (50.0%)")

    ax.set_xticks(x)
    ax.set_xticklabels([str(n) for n in n_values])
    ax.set_xlabel("Số lượng Qubit truyền đi (N)")
    ax.set_ylabel("Tỷ lệ sàng lọc khóa - Sift Rate (%)")
    ax.set_title("So sánh hiệu suất Sift Rate giữa B92 và BB84 trên Qiskit")
    ax.set_ylim(0, 62)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend()
    plt.tight_layout()
    fig.savefig("outputs/02_b92_vs_bb84_sift_rate.png", dpi=200)
    plt.close(fig)
    print("\nĐã lưu biểu đồ: outputs/02_b92_vs_bb84_sift_rate.png")


if __name__ == "__main__":
    main()