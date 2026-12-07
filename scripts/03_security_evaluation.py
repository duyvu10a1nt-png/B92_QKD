# scripts/03_security_evaluation.py
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath("."))
from src.qkd_core import simulate_b92, simulate_bb84

os.makedirs("outputs", exist_ok=True)
QBER_THRESHOLD = 5.0


def run_intercept_resend_experiment(n_qubits: int = 2000):
    f_values = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    b92_qber, bb84_qber = [], []
    b92_sift, bb84_sift = [], []

    print("=== 1. TẤN CÔNG INTERCEPT-RESEND (N = 2000) ===")
    print(f"{'f':>4} | {'B92 Sift':>9} | {'B92 QBER':>9} | {'BB84 Sift':>9} | {'BB84 QBER':>9}")
    print("-" * 52)
    for idx, f in enumerate(f_values):
        r_b92 = simulate_b92(n_qubits, f_eve=f, seed=300 + idx)
        r_bb84 = simulate_bb84(n_qubits, f_eve=f, seed=400 + idx)
        b92_qber.append(r_b92["qber"])
        bb84_qber.append(r_bb84["qber"])
        b92_sift.append(r_b92["sift_rate"])
        bb84_sift.append(r_bb84["sift_rate"])
        print(
            f"{f:>4.1f} | {r_b92['sift_rate']:>8.2f}% | {r_b92['qber']:>8.2f}% | "
            f"{r_bb84['sift_rate']:>8.2f}% | {r_bb84['qber']:>8.2f}%"
        )

    f_smooth = np.linspace(0, 1, 100)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    # Hình (a): Đường cong QBER
    ax1.plot(f_values, b92_qber, "o-", color="#1f77b4", label="B92 Thực nghiệm")
    ax1.plot(f_smooth, (f_smooth / (2 + f_smooth)) * 100, "--", color="#1f77b4", alpha=0.75, label="B92 Lý thuyết: f/(2+f)")
    ax1.plot(f_values, bb84_qber, "s-", color="#ff7f0e", label="BB84 Thực nghiệm")
    ax1.plot(f_smooth, (f_smooth / 4.0) * 100, "--", color="#ff7f0e", alpha=0.75, label="BB84 Lý thuyết: f/4")
    ax1.axhline(QBER_THRESHOLD, color="#d62728", linestyle=":", lw=1.8, label=f"Ngưỡng cảnh báo ({QBER_THRESHOLD}%)")
    ax1.set_xlabel("Tỷ lệ chặn nghe lén của Eve (f)")
    ax1.set_ylabel("QBER (%)")
    ax1.set_title("(a) Đường cong tăng trưởng QBER theo f")
    ax1.set_ylim(0, 40)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend()

    # Hình (b): Dị thường Sift Rate trên B92
    ax2.plot(f_values, b92_sift, "o-", color="#1f77b4", label="B92 Sift Rate (Thực nghiệm)")
    ax2.plot(f_smooth, ((2 + f_smooth) / 8.0) * 100, "--", color="#1f77b4", alpha=0.75, label="B92 Lý thuyết: (2+f)/8")
    ax2.plot(f_values, bb84_sift, "s-", color="#ff7f0e", label="BB84 Sift Rate (Thực nghiệm)")
    ax2.axhline(50.0, color="#ff7f0e", linestyle="--", alpha=0.75, label="BB84 Lý thuyết (50%)")
    ax2.set_xlabel("Tỷ lệ chặn nghe lén của Eve (f)")
    ax2.set_ylabel("Sift Rate (%)")
    ax2.set_title("(b) Hiện tượng tăng Sift Rate bất thường trên B92")
    ax2.set_ylim(15, 60)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend()

    plt.tight_layout()
    fig.savefig("outputs/03_intercept_resend_analysis.png", dpi=200)
    plt.close(fig)


def run_depolarizing_noise_experiment(n_qubits: int = 2000):
    p_values = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10]
    b92_qber, bb84_qber = [], []

    print("\n=== 2. ẢNH HƯỞNG NHIỄU KHỬ PHÂN CỰC (DEPOLARIZING NOISE) ===")
    print(f"{'p':>5} | {'B92 QBER (TN)':>13} | {'B92 (LT)':>9} | {'BB84 QBER (TN)':>14} | {'BB84 (LT)':>9}")
    print("-" * 62)
    for idx, p in enumerate(p_values):
        r_b92 = simulate_b92(n_qubits, p_depol=p, seed=500 + idx)
        r_bb84 = simulate_bb84(n_qubits, p_depol=p, seed=600 + idx)
        b92_qber.append(r_b92["qber"])
        bb84_qber.append(r_bb84["qber"])
        print(
            f"{p:>5.2f} | {r_b92['qber']:>12.2f}% | {(p/(1+p))*100:>8.2f}% | "
            f"{r_bb84['qber']:>13.2f}% | {(p/2)*100:>8.2f}%"
        )

    p_smooth = np.linspace(0, 0.10, 100)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.plot(p_values, b92_qber, "o-", color="#1f77b4", label="B92 Thực nghiệm")
    ax.plot(p_smooth, (p_smooth / (1 + p_smooth)) * 100, "--", color="#1f77b4", alpha=0.75, label="B92 Lý thuyết: p/(1+p)")
    ax.plot(p_values, bb84_qber, "s-", color="#ff7f0e", label="BB84 Thực nghiệm")
    ax.plot(p_smooth, (p_smooth / 2.0) * 100, "--", color="#ff7f0e", alpha=0.75, label="BB84 Lý thuyết: p/2")
    ax.axhline(QBER_THRESHOLD, color="#d62728", linestyle=":", lw=1.8, label=f"Ngưỡng cảnh báo ({QBER_THRESHOLD}%)")
    ax.set_xlabel("Xác suất nhiễu khử phân cực (p)")
    ax.set_ylabel("QBER (%)")
    ax.set_title("So sánh khả năng chịu nhiễu khử phân cực: B92 vs BB84")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()
    plt.tight_layout()
    fig.savefig("outputs/03_depolarizing_noise.png", dpi=200)
    plt.close(fig)


def run_usd_and_loss_analysis():
    """Phân tích giới hạn tấn công USD theo góc Bloch và chiều dài cáp quang (Bennett 1992)."""
    alpha_db = 0.2  # dB/km cho sợi quang chuẩn 1550 nm
    theta_deg = np.linspace(10, 170, 200)  # Góc Bloch giữa |psi0> và |psi1>
    overlap = np.cos(np.radians(theta_deg) / 2.0)  # |<psi0|psi1>|
    p_usd = 1.0 - overlap  # Xác suất phân biệt không sai số tối đa (giới hạn IDP)
    # Ngưỡng suy hao tối đa trước khi B92 (không xung tham chiếu) bị bẻ gãy hoàn toàn bởi USD
    max_loss_db = -10.0 * np.log10(p_usd)
    max_dist_km = max_loss_db / alpha_db

    # Điểm chuẩn B92: theta = 90 độ (|0> và |+>)
    p_usd_90 = 1.0 - 1.0 / np.sqrt(2.0)
    dist_90 = (-10.0 * np.log10(p_usd_90)) / alpha_db
    print("\n=== 3. PHÂN TÍCH TẤN CÔNG USD (PAPER BENNETT 1992) ===")
    print(f"Tại góc chuẩn |0>, |+> (Bloch 90°): P_USD = {p_usd_90*100:.2f}%")
    print(f"Suy hao tới hạn không xung tham chiếu: {-10*np.log10(p_usd_90):.2f} dB (~{dist_90:.2f} km cáp 0.2 dB/km)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    ax1.plot(theta_deg, p_usd * 100, color="#2ca02c", lw=2, label="Giới hạn IDP: P_USD = 1 - cos(θ/2)")
    ax1.scatter([90], [p_usd_90 * 100], color="red", zorder=5, label=f"B92 chuẩn (|0>,|+>): {p_usd_90*100:.2f}%")
    ax1.set_xlabel("Góc trên mặt cầu Bloch θ (độ)")
    ax1.set_ylabel("Xác suất phân biệt không sai số P_USD (%)")
    ax1.set_title("(a) Xác suất tấn công USD theo góc không trực giao")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend()

    ax2.plot(theta_deg, max_dist_km, color="#9467bd", lw=2, label="Cự ly tới hạn L_USD (α = 0.2 dB/km)")
    ax2.scatter([90], [dist_90], color="red", zorder=5, label=f"B92 chuẩn (θ=90°): L ≈ {dist_90:.1f} km")
    ax2.set_xlabel("Góc trên mặt cầu Bloch θ (độ)")
    ax2.set_ylabel("Cự ly tới hạn không xung tham chiếu (km)")
    ax2.set_title("(b) Cự ly an toàn trước tấn công USD thuần túy")
    ax2.set_ylim(0, 100)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend()

    plt.tight_layout()
    fig.savefig("outputs/03_usd_bennett1992_analysis.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    run_intercept_resend_experiment()
    run_depolarizing_noise_experiment()
    run_usd_and_loss_analysis()
    print("\nĐã lưu toàn bộ biểu đồ đánh giá bảo mật vào outputs/.")