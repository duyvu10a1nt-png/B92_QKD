# Mô phỏng và Đánh giá Bảo mật Giao thức Phân phối Khóa Lượng tử B92 (So sánh với BB84)

> **Bài tập lớn môn học** — Đại học Bách khoa Hà Nội (Trường Điện - Điện tử)  
> **Đề tài:** Nguyên lý B92, hai trạng thái không trực giao; so sánh với BB84  
> **Giảng viên hướng dẫn:** PGS.TS. Hà Duyên Trung  
> **Mã lớp:** 173868 | **Nhóm thực hiện:** Nhóm 04 | **Thời gian:** 12/2026

---

## 1. Thành viên Nhóm 04

| STT | Họ và tên | MSSV |
| :---: | :--- | :---: |
| 1 | Vũ Mạnh Dũng | 20233352 |
| 2 | Vũ Thế Duy | 20233370 |
| 3 | Đỗ Tiến Lợi | 20224041 |
| 4 | Nguyễn Đức Minh | 20224064 |
| 5 | Đoàn Xuân Báu | 20233279 |

---

## 2. Giới thiệu đề tài

Dự án xây dựng bộ mô phỏng hoàn chỉnh giao thức Phân phối Khóa Lượng tử **B92** bằng **Python 3.13** và **Qiskit 2.6.3** (trình mô phỏng `Qiskit Aer`), bám sát công trình gốc của Charles H. Bennett (*Physical Review Letters*, vol. 68, pp. 3121–3124, 1992).

Các nội dung chính được triển khai và kiểm chứng định lượng:
* **Trực quan hóa trạng thái & mạch lượng tử:** Biểu diễn cặp trạng thái không trực giao $\vert{}0\rangle, \vert{}+\rangle$ trên Mặt cầu Bloch, thiết kế mạch chuẩn bị – đo chiếu ($P_0 = \vert{}1\rangle\langle 1\vert{}$, $P_1 = \vert{}-\rangle\langle -\vert{}$) và kiểm chứng phân bố xác suất 4 tổ hợp $(a, b)$.
* **So sánh B92 và BB84:** Khảo sát sự hội tụ của tỷ lệ sàng lọc khóa (*Sifting Rate*) theo số lượng qubit truyền dẫn ($\eta_{\text{B92}} \approx 25\%$ so với $\eta_{\text{BB84}} \approx 50\%$).
* **Đánh giá bảo mật toàn diện:** Mô phỏng 3 kịch bản gồm tấn công Chặn – Gửi lại (*Intercept-Resend*), nhiễu kênh khử cực (*Depolarizing Channel*) và tấn công phân biệt trạng thái không nhập nhằng (*USD Attack + Blocking* — Bennett 1992).
* **Hậu xử lý khóa End-to-End & One-Time Pad (OTP):** Triển khai ước lượng QBER, đối chứng sửa lỗi **BISECT 1 vòng** và **Cascade-BISECT 4 vòng**, khuếch đại bảo mật bằng **ma trận Toeplitz** trên $\text{GF}(2)$, và mã hóa/giải mã thông điệp bằng OTP.

---

## 3. Cấu trúc thư mục

```text
B92_QKD/
├── src/
│   └── qkd_core.py                     # Thư viện lõi Qiskit cho B92, BB84, nhiễu kênh và tấn công
├── scripts/
│   ├── 01_bloch_and_measurement.py     # Trực quan hóa mặt cầu Bloch, sơ đồ mạch và histogram 4 tổ hợp
│   ├── 02_b92_vs_bb84.py               # So sánh tỷ lệ sàng lọc khóa (Sifting Rate) giữa B92 và BB84
│   ├── 03_security_evaluation.py       # Đánh giá Intercept-Resend, Depolarizing Noise và USD Attack
│   └── 04_postprocessing_otp.py        # Demo End-to-End: Sifting -> QBER -> BISECT/Cascade -> Toeplitz -> OTP
├── tests/
│   └── test_b92.py                     # Bộ 5 ca kiểm thử đơn vị tự động (pytest)
├── outputs/                            # Toàn bộ 9 ảnh biểu đồ kết quả độ phân giải cao (.png)
├── requirements.txt                    # Danh sách thư viện Python cần thiết
└── README.md                           # Tài liệu hướng dẫn sử dụng
```

---

## 4. Cài đặt môi trường

Yêu cầu **Python 3.10+** (khuyến nghị Python 3.13).

### Trên Windows (PowerShell)
```powershell
git clone [https://github.com/duyvu10a1nt-png/B92_QKD.git](https://github.com/duyvu10a1nt-png/B92_QKD.git)
cd B92_QKD
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Nếu dùng Command Prompt `cmd`, thay dòng kích hoạt bằng `.venv\Scripts\activate`.)*

### Trên Linux / macOS
```bash
git clone [https://github.com/duyvu10a1nt-png/B92_QKD.git](https://github.com/duyvu10a1nt-png/B92_QKD.git)
cd B92_QKD
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 5. Hướng dẫn chạy kiểm thử và mô phỏng

Đảm bảo môi trường ảo `(.venv)` đang được kích hoạt tại thư mục gốc `B92_QKD/`.

### 5.1. Chạy kiểm thử tự động (`pytest`)
Xác minh tính đúng đắn của thư viện lõi `src/qkd_core.py` (5/5 bài kiểm thử):
```bash
pytest -v
```

### 5.2. Chạy lần lượt 4 kịch bản thực nghiệm
```bash
# 1. Mặt cầu Bloch, sơ đồ mạch Qiskit và phân bố xác suất đo 4 tổ hợp (a, b)
python scripts/01_bloch_and_measurement.py

# 2. So sánh hiệu suất sàng lọc khóa giữa B92 và BB84
python scripts/02_b92_vs_bb84.py

# 3. Đánh giá bảo mật: Intercept-Resend, Depolarizing Noise và USD Attack (Bennett 1992)
python scripts/03_security_evaluation.py

# 4. Demo toàn trình hậu xử lý khóa (BISECT 1 vòng vs Cascade 4 vòng, Toeplitz PA) + Mã hóa OTP
python scripts/04_postprocessing_otp.py
```

Các biểu đồ sẽ được xuất tự động vào thư mục `outputs/`, còn kết quả đối chứng quy trình hậu xử lý và mã hóa OTP được in trực tiếp trên terminal.

---

## 6. Tóm tắt kết quả thực nghiệm tiêu biểu

### 6.1. So sánh hiệu suất sàng lọc khóa B92 vs. BB84
Hiệu suất sàng lọc thực nghiệm của B92 hội tụ ổn định quanh giới hạn lý thuyết **$25\%$**, bằng đúng một nửa so với **$50\%$** của BB84 — phản ánh sự đánh đổi giữa tối giản phần cứng bộ phát (2 trạng thái thay vì 4) và tốc độ tạo khóa thô.

![So sánh Sifting Rate B92 và BB84](outputs/02_b92_vs_bb84_sift_rate.png)

### 6.2. Đánh giá bảo mật và Tấn công USD (Bennett 1992)
* **Intercept-Resend ($Z/X$):** QBER tăng mạnh theo $\frac{f}{2+f}$ (đạt $\approx 33.33\%$ khi $f=1$), bị phát hiện ngay qua ngưỡng kiểm định QBER.
* **Nhiễu khử cực (Depolarizing):** QBER tăng theo $\frac{p}{1+p}$, nhạy gấp khoảng 2 lần BB84 ở vùng nhiễu thấp.
* **USD Attack + Chặn photon:** Xác suất phân biệt tối ưu $P_{\text{USD}} = 1 - \frac{1}{\sqrt{2}} \approx 29.29\%$. Khi Eve chặn $70.71\%$ xung không kết luận, QBER vẫn giữ ở **$0\%$** nhưng tỷ lệ phát hiện sụt mạnh từ $25\%$ xuống **$\approx 7.32\%$**, khẳng định vai trò bắt buộc của **xung tham chiếu cường độ mạnh** theo Bennett (1992).

![Phân tích tấn công USD theo Bennett 1992](outputs/03_usd_bennett1992_analysis.png)

### 6.3. Đối chứng hậu xử lý khóa & Mã hóa OTP (`N = 5000`, `p_depol = 0.015`)
Trên cùng chuỗi khóa thô `1206 bit` (`Sift Rate = 24.12%`, `QBER_est = 2.22%`, `1026 bit` giữ lại với `15` lỗi thực tế) cho thông điệp `"BACH KHOA HA NOI - NHOM 04 B92"` (`240 bit`):

| Thông số | Kịch bản A: BISECT 1 vòng (Không hoán vị) | Kịch bản B: Cascade-BISECT (4 vòng hoán vị) |
| :--- | :---: | :---: |
| Khóa sau sửa lỗi | 896 bit | 703 bit |
| Số lỗi còn lại / QBER sau EC | 2 lỗi (`0.22%`) | **0 lỗi (`0.00%`)** |
| Khóa bí mật cuối (Toeplitz PA) | 627 bit | 492 bit |
| Tỷ lệ trùng khớp Alice – Bob | `51.83%` *(Hiệu ứng tuyết lở)* | **`100.00%`** |
| Entropy nhị phân Shannon | `0.9987 / 1.0000 bit` | **`0.9998 / 1.0000 bit`** |
| Trạng thái giải mã OTP | **LỖI GIẢI MÃ** | **THÀNH CÔNG 100%** |

---

## 7. Tài liệu tham khảo chính

1. C. H. Bennett, *"Quantum cryptography using any two nonorthogonal states,"* **Physical Review Letters**, vol. 68, no. 21, pp. 3121–3124, 1992.
2. C. H. Bennett and G. Brassard, *"Quantum cryptography: Public key distribution and coin tossing,"* **Proc. IEEE Int. Conf. on Computers, Systems and Signal Processing**, pp. 175–179, 1984.
3. K. Tamaki, M. Koashi, and N. Imoto, *"Unconditionally secure key distribution based on two nonorthogonal states,"* **Physical Review Letters**, vol. 90, no. 16, p. 167904, 2003.
4. G. Brassard and L. Salvail, *"Secret-key reconciliation by public discussion,"* **EUROCRYPT '93**, LNCS vol. 765, pp. 410–423, 1994.
5. M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*, Cambridge University Press, 2010.