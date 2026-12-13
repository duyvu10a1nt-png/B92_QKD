# scripts/04_postprocessing_otp.py
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.abspath("."))
from src.qkd_core import simulate_b92


def error_estimation(alice_sift: list[int], bob_sift: list[int], sample_ratio: float = 0.15, seed: int = 42):
    """Công khai và HỦY ngẫu nhiên một phần khóa sàng lọc để ước lượng QBER."""
    rng = np.random.default_rng(seed)
    n = len(alice_sift)
    k = max(20, int(n * sample_ratio))
    sample_idx = set(rng.choice(n, size=k, replace=False).tolist())

    sample_errors = sum(alice_sift[i] != bob_sift[i] for i in sample_idx)
    qber_est = (sample_errors / k) * 100.0

    # Giữ lại phần khóa chưa từng công khai
    a_rem = [alice_sift[i] for i in range(n) if i not in sample_idx]
    b_rem = [bob_sift[i] for i in range(n) if i not in sample_idx]
    return a_rem, b_rem, qber_est, k


def block_parity_bisect(alice_bits: list[int], bob_bits: list[int], block_size: int = 8):
    """Sửa lỗi khối bằng kiểm tra chẵn lẻ + tìm kiếm nhị phân (BISECT), bỏ 1 bit/khối tránh rò rỉ."""
    a_out, b_out = [], []
    num_blocks = len(alice_bits) // block_size
    for idx in range(num_blocks):
        ab = list(alice_bits[idx * block_size : (idx + 1) * block_size])
        bb = list(bob_bits[idx * block_size : (idx + 1) * block_size])
        if (sum(ab) % 2) != (sum(bb) % 2):
            low, high = 0, block_size - 1
            while low < high:
                mid = (low + high) // 2
                if (sum(ab[low : mid + 1]) % 2) != (sum(bb[low : mid + 1]) % 2):
                    high = mid
                else:
                    low = mid + 1
            bb[low] ^= 1
        # Loại bỏ 1 bit cuối mỗi khối để bù thông tin parity đã trao đổi công khai
        a_out.extend(ab[:-1])
        b_out.extend(bb[:-1])
    return a_out, b_out


def cascade_bisect_multipass(
    alice_bits: list[int],
    bob_bits: list[int],
    block_sizes: tuple[int, ...] = (8, 12, 16, 20),
    seed: int = 101,
):
    """Sửa lỗi đa vòng kiểu Cascade: hoán vị ngẫu nhiên giữa các vòng để tách cặp lỗi chẵn."""
    rng = np.random.default_rng(seed)
    a_curr = list(alice_bits)
    b_curr = list(bob_bits)
    for pass_idx, bsize in enumerate(block_sizes):
        if pass_idx > 0:
            perm = rng.permutation(len(a_curr))
            a_curr = [a_curr[i] for i in perm]
            b_curr = [b_curr[i] for i in perm]
        a_curr, b_curr = block_parity_bisect(a_curr, b_curr, block_size=bsize)
    return a_curr, b_curr


def privacy_amplification_toeplitz(key_a: list[int], key_b: list[int], compression_ratio: float = 0.70, seed: int = 7):
    """Khuếch đại tính riêng tư bằng ma trận Toeplitz (Universal Hashing trên GF(2))."""
    rng = np.random.default_rng(seed)
    n_len = len(key_a)
    m_len = int(n_len * compression_ratio)
    col = rng.integers(0, 2, size=m_len)
    row = rng.integers(0, 2, size=n_len)
    row[0] = col[0]
    T = np.array([[row[c - r] if c >= r else col[r - c] for c in range(n_len)] for r in range(m_len)])

    k_alice = ((T @ np.array(key_a)) % 2).tolist()
    k_bob = ((T @ np.array(key_b)) % 2).tolist()
    return k_alice, k_bob


def text_to_bits(text: str) -> list[int]:
    return [int(b) for ch in text.encode("ascii") for b in f"{ch:08b}"]


def bits_to_text(bits: list[int]) -> str:
    chars = [int("".join(str(b) for b in bits[i : i + 8]), 2) for i in range(0, len(bits), 8)]
    return bytes(chars).decode("ascii", errors="replace")


def otp_xor(data_bits: list[int], key_bits: list[int]) -> list[int]:
    if len(key_bits) < len(data_bits):
        raise ValueError("Độ dài khóa bí mật không đủ cho thông điệp OTP!")
    return [m ^ k for m, k in zip(data_bits, key_bits[: len(data_bits)])]


def shannon_entropy_bits(bits: list[int]) -> float:
    p1 = sum(bits) / len(bits)
    p0 = 1.0 - p1
    return -sum(p * math.log2(p) for p in (p0, p1) if p > 0)


def run_postprocessing_case(title: str, a_rec: list[int], b_rec: list[int], plaintext: str):
    rem_errors = sum(a != b for a, b in zip(a_rec, b_rec))
    qber_after_ec = (rem_errors / len(a_rec)) * 100.0

    k_alice, k_bob = privacy_amplification_toeplitz(a_rec, b_rec, compression_ratio=0.70)
    match_pct = sum(a == b for a, b in zip(k_alice, k_bob)) / len(k_alice) * 100.0

    msg_bits = text_to_bits(plaintext)
    cipher_bits = otp_xor(msg_bits, k_alice)
    decrypted_bits = otp_xor(cipher_bits, k_bob)
    decrypted_text = bits_to_text(decrypted_bits)

    cipher_hex = " ".join(
        f"{int(''.join(str(b) for b in cipher_bits[i:i+8]), 2):02X}"
        for i in range(0, len(cipher_bits), 8)
    )

    print(f"\n[{title}]")
    print(f"3. Sau sửa lỗi             : {len(a_rec)} bit (Còn {rem_errors} lỗi, QBER = {qber_after_ec:.2f}%)")
    print(f"4. Khóa bí mật cuối (PA)   : {len(k_alice)} bit (Trùng khớp = {match_pct:.2f}%)")
    print(f"   Entropy nhị phân khóa   : {shannon_entropy_bits(k_alice):.4f} / 1.0000 bit")
    print("-" * 64)
    print(f"5. Bản rõ ({len(msg_bits)} bit)        : {plaintext}")
    print(f"6. Bản mã OTP (Hex)        : {cipher_hex[:35]}...")
    print(f"7. Bản giải mã tại Bob     : {decrypted_text}")
    print(f"=> TRẠNG THÁI              : {'THÀNH CÔNG 100%' if decrypted_text == plaintext else 'LỖI GIẢI MÃ'}")


def main():
    QBER_THRESHOLD = 5.0
    plaintext = "BACH KHOA HA NOI - NHOM 04 B92"
    res = simulate_b92(num_bits=5000, f_eve=0.0, p_depol=0.015, seed=2026)

    a_rem, b_rem, qber_est, k_sample = error_estimation(res["alice_key"], res["bob_key"])
    init_errors = sum(a != b for a, b in zip(a_rem, b_rem))

    print("=" * 64)
    print("  LUỒNG B92 QKD END-TO-END + MÃ HÓA ONE-TIME PAD (N = 5000)")
    print("=" * 64)
    print(f"1. Khóa sau Sifting        : {res['sift_len']} bit (Sift Rate = {res['sift_rate']:.2f}%)")
    print(f"2. Kiểm định QBER ({k_sample} bit): QBER_est = {qber_est:.2f}% (Ngưỡng < {QBER_THRESHOLD}%)")
    print(f"   Khóa giữ lại trước EC   : {len(a_rem)} bit (Số lỗi thực tế = {init_errors} bit)")

    if qber_est >= QBER_THRESHOLD:
        print("=> CẢNH BÁO: QBER vượt ngưỡng an toàn! HỦY KHÓA.")
        return

    # Kịch bản A: BISECT 1 vòng (không hoán vị)
    a_rec_1, b_rec_1 = block_parity_bisect(a_rem, b_rem, block_size=8)
    run_postprocessing_case("KỊCH BẢN A: BISECT 1 VÒNG (KHÔNG HOÁN VỊ)", a_rec_1, b_rec_1, plaintext)

    # Kịch bản B: BISECT đa vòng kiểu Cascade (có hoán vị ngẫu nhiên)
    a_rec_m, b_rec_m = cascade_bisect_multipass(a_rem, b_rem, block_sizes=(8, 12, 16, 20))
    run_postprocessing_case("KỊCH BẢN B: BISECT ĐA VÒNG KIỂU CASCADE (4 VÒNG)", a_rec_m, b_rec_m, plaintext)
    print("=" * 64)


if __name__ == "__main__":
    main()