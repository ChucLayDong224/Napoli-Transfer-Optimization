# Phương pháp Chấm điểm & Đặc tả Mô hình Toán học MILP (Giai đoạn 4 – 5)

---

# Đặc tả mô hình toán học MILP – Giai đoạn 5

**Đề tài:** Tối ưu hóa chiến lược chuyển nhượng cầu thủ cho SSC Napoli – kỳ chuyển nhượng hè 2024 (mốc ra quyết định `01/07/2024`).  
**Dữ liệu đầu vào:** `data/processed/players_scored.csv` (`71` cầu thủ = `27` hiện tại + `44` ứng viên mua).

---

## 1. Phân loại mô hình toán học

Bài toán thuộc họ **Quy hoạch tuyến tính nguyên hỗn hợp (Mixed-Integer Linear Programming – MILP)**; cụ thể trong thiết kế này là trường hợp riêng **Quy hoạch tuyến tính nhị phân thuần (Binary Integer Linear Programming – BILP / 0-1 ILP)** vì toàn bộ biến quyết định $k_i, s_i, b_j \in \{0, 1\}$ đều là biến nhị phân, hàm mục tiêu và toàn bộ các ràng buộc đều là hàm tuyến tính theo các biến quyết định.

Dự án xây dựng song song **2 phiên bản mô hình** để so sánh trực tiếp ở Giai đoạn 6–7:
1. **Mô hình 1 – Mô hình Cơ sở (`Base MILP / BILP`):** Gồm đầy đủ các ràng buộc cốt lõi của Project Brief và cặp ràng buộc trẻ hóa đội hình (`U24 >= 6`, tuổi trung bình $\le 26.5$).
2. **Mô hình 2 – Mô hình Thực tế (`Realistic MILP / BILP`):** Bổ sung thêm ràng buộc giới hạn biến động đội hình trong một kỳ chuyển nhượng ($\sum_{j \in J} b_j \le 8$ tân binh) nhằm bảo đảm sự ổn định và gắn kết chiến thuật.

---

## 2. Tập hợp (Sets)

| Ký hiệu | Định nghĩa | Quy mô thực tế |
|---|---|---:|
| $I$ | Tập cầu thủ hiện tại thuộc biên chế SSC Napoli tại `01/07/2024` (`squad_pool = CURRENT`) | $|I| = 27$ |
| $J$ | Tập cầu thủ ứng viên mua tiềm năng (`squad_pool = TARGET`, với $I \cap J = \emptyset$) | $|J| = 44$ |
| $P$ | Tập 4 nhóm vị trí chính: $P = \{\text{GK}, \text{DEF}, \text{MID}, \text{FW}\}$ | $|P| = 4$ |
| $I_p \subseteq I$ | Tập cầu thủ hiện tại thuộc tuyến $p \in P$ | `GK: 3, DEF: 9, MID: 6, FW: 9` |
| $J_p \subseteq J$ | Tập ứng viên mua thuộc tuyến $p \in P$ | `GK: 4, DEF: 14, MID: 14, FW: 12` |
| $I_{\text{U24}} \subseteq I$ | Tập cầu thủ hiện tại có độ tuổi tại `01/07/2024` $\le 24.0$ (`is_u24 = True`) | $|I_{\text{U24}}| = 5$ |
| $J_{\text{U24}} \subseteq J$ | Tập ứng viên mua có độ tuổi tại `01/07/2024` $\le 24.0$ (`is_u24 = True`) | $|J_{\text{U24}}| = 21$ |

---

## 3. Tham số đầu vào (Parameters)

Tất cả tham số tài chính được quy đổi thống nhất về đơn vị **triệu EUR (M EUR)** để ổn định số học khi đưa vào bộ giải Gurobi.

| Ký hiệu | Cột tương ứng trong `players_scored.csv` | Đơn vị | Ý nghĩa & loại dữ liệu |
|---|---|---|---|
| $S_i,\; S_j$ | `score_final` | Điểm (`0–100`) | Điểm chuyên môn mùa `2023–2024` theo vai trò (Giai đoạn 4) |
| $R_i$ | `transfer_fee_m_eur` ($i \in I$) | Triệu EUR | Khoản thu dự kiến nếu bán cầu thủ $i$ (Baseline `1.0 × MV`, `ASSUMPTION`) |
| $C_j$ | `transfer_fee_m_eur` ($j \in J$) | Triệu EUR | Chi phí mua dự kiến cầu thủ $j$ (Baseline `1.0 × MV`, `ASSUMPTION`) |
| $W_i,\; W_j$ | `annual_wage_m_eur` | Triệu EUR/năm | Lương gộp hằng năm Gross mùa `2023–2024` (`ESTIMATED_CAPOLOGY`) |
| $A_i,\; A_j$ | `age_at_20240701` | Năm | Độ tuổi chính xác tại `01/07/2024` (`ACTUAL`) |
| $B$ | Hằng số mô hình | Triệu EUR | Ngân sách chuyển nhượng ròng tối đa: **$B = 120.0$** (`ASSUMPTION`) |
| $W_{\max}$ | Hằng số mô hình | Triệu EUR/năm | Quỹ lương Gross hằng năm tối đa: **$W_{\max} = 75.0$** (`ASSUMPTION`) |
| $N_{\min},\; N_{\max}$ | Hằng số mô hình | Cầu thủ | Quy mô đội hình sau chuyển nhượng: **$N_{\min} = 23,\; N_{\max} = 25$** |
| $L_p,\; U_p$ | Hằng số mô hình | Cầu thủ | Cận dưới / cận trên số cầu thủ tuyến $p$: `GK: [2,3]`, `DEF: [7,9]`, `MID: [6,9]`, `FW: [4,6]` |
| $N_{\text{U24}}$ | Hằng số mô hình | Cầu thủ | Số cầu thủ trẻ ($\le 24$ tuổi) tối thiểu trong đội hình cuối: **$N_{\text{U24}} = 6$** |
| $A_{\max}$ | Hằng số mô hình | Tuổi | Độ tuổi trung bình tối đa của đội hình cuối: **$A_{\max} = 26.5$** |
| $M_{\max}$ | Hằng số (chỉ Mô hình 2) | Cầu thủ | Số tân binh mua tối đa trong 1 kỳ chuyển nhượng: **$M_{\max} = 8$** |

---

## 4. Biến quyết định (Decision Variables)

Mô hình sử dụng **$27 + 27 + 44 = 98$ biến nhị phân**:

$$k_i = \begin{cases} 1 & \text{nếu giữ lại cầu thủ hiện tại } i \in I \\ 0 & \text{ngược lại} \end{cases}$$

$$s_i = \begin{cases} 1 & \text{nếu bán cầu thủ hiện tại } i \in I \\ 0 & \text{ngược lại} \end{cases}$$

$$b_j = \begin{cases} 1 & \text{nếu mua cầu thủ tiềm năng } j \in J \\ 0 & \text{ngược lại} \end{cases}$$

---

## 5. Hàm mục tiêu (Objective Function)

Tối đa hóa tổng điểm chuyên môn của toàn bộ đội hình sau chuyển nhượng (giữ nguyên hàm mục tiêu đơn theo Project Brief Mục 5.1; chi phí tài chính được kiểm soát bằng ràng buộc):

$$\max \; Z = \sum_{i \in I} S_i \cdot k_i + \sum_{j \in J} S_j \cdot b_j$$

---

## 6. Hệ thống ràng buộc (Constraints)

### 6.1. Các ràng buộc của Mô hình 1 – Mô hình Cơ sở (`Base MILP`)

1. **(R1) Logic giữ hoặc bán cầu thủ hiện tại** *(27 ràng buộc — mỗi cầu thủ hiện tại chỉ được giữ hoặc bán)*:
   $$k_i + s_i = 1, \qquad \forall i \in I$$

2. **(R2) Giới hạn ngân sách chuyển nhượng ròng** *(1 ràng buộc — tổng phí mua trừ tổng thu bán không vượt quá 120 triệu EUR)*:
   $$\sum_{j \in J} C_j \cdot b_j - \sum_{i \in I} R_i \cdot s_i \le B \qquad (B = 120)$$

3. **(R3) Giới hạn quỹ lương Gross hằng năm** *(1 ràng buộc — đóng góp trọng tâm: kiểm soát riêng chi phí duy trì đội hình không vượt quá 75 triệu EUR/năm)*:
   $$\sum_{i \in I} W_i \cdot k_i + \sum_{j \in J} W_j \cdot b_j \le W_{\max} \qquad (W_{\max} = 75)$$

4. **(R4) Quy mô đội hình cuối kỳ** *(2 ràng buộc — từ 23 đến 25 cầu thủ)*:
   $$23 \le \sum_{i \in I} k_i + \sum_{j \in J} b_j \le 25$$

5. **(R5) Cơ cấu đội hình theo 4 nhóm vị trí chính** *(8 ràng buộc)*:
   $$L_p \le \sum_{i \in I_p} k_i + \sum_{j \in J_p} b_j \le U_p, \qquad \forall p \in \{\text{GK}, \text{DEF}, \text{MID}, \text{FW}\}$$
   Cụ thể: `GK ∈ [2, 3]`, `DEF ∈ [7, 9]`, `MID ∈ [6, 9]`, `FW ∈ [4, 6]`.

6. **(R6a) Ràng buộc số lượng cầu thủ trẻ ($\le 24$ tuổi)** *(1 ràng buộc — bảo đảm lực lượng kế cận)*:
   $$\sum_{i \in I_{\text{U24}}} k_i + \sum_{j \in J_{\text{U24}}} b_j \ge N_{\text{U24}} \qquad (N_{\text{U24}} = 6)$$

7. **(R6b) Ràng buộc độ tuổi trung bình đội hình ($\le 26.5$ tuổi)** *(1 ràng buộc — tuyến tính hóa chuẩn MILP)*:
   - Dạng phi tuyến ban đầu (phân thức):
     $$\frac{\sum_{i \in I} A_i \cdot k_i + \sum_{j \in J} A_j \cdot b_j}{\sum_{i \in I} k_i + \sum_{j \in J} b_j} \le A_{\max}$$
   - Vì quy mô đội hình $\sum_{i \in I} k_i + \sum_{j \in J} b_j \ge 23 > 0$, nhân hai vế với mẫu dương và chuyển vế ta thu được **dạng tuyến tính hoàn toàn**:
     $$\sum_{i \in I} (A_i - A_{\max}) \cdot k_i + \sum_{j \in J} (A_j - A_{\max}) \cdot b_j \le 0 \qquad (A_{\max} = 26.5)$$

8. **(R7) Miền giá trị biến quyết định nhị phân:**
   $$k_i, s_i \in \{0, 1\} \;\; (\forall i \in I), \qquad b_j \in \{0, 1\} \;\; (\forall j \in J)$$

### 6.2. Ràng buộc bổ sung của Mô hình 2 – Mô hình Thực tế (`Realistic MILP`)

Bao gồm toàn bộ các ràng buộc **(R1)–(R7)** của Mô hình 1, bổ sung thêm:

9. **(R8) Giới hạn biến động đội hình (số tân binh mua mới tối đa trong 1 kỳ chuyển nhượng)** *(1 ràng buộc)*:
   $$\sum_{j \in J} b_j \le M_{\max} \qquad (M_{\max} = 8)$$
   *Ý nghĩa nghiệp vụ:* Tránh kịch bản thay máu phi thực tế (mua 15–16 cầu thủ mới trong 1 mùa hè làm phá vỡ sự gắn kết chiến thuật); bảo đảm giữ lại ít nhất `15–17` cầu thủ từ bộ khung cũ (sát thực tế hè 2024 Napoli ký `7` tân binh).

---

## 7. Kiểm tra quy mô mô hình & tính khả thi sơ bộ (trước Giai đoạn 6)

| Chỉ số kiểm tra | Đội hình 27 người hiện tại (trước chuyển nhượng) | Ngưỡng ràng buộc mô hình | Đánh giá sơ bộ |
|---|---:|---:|---|
| Tổng số cầu thủ | 27 | `23 – 25` | Bắt buộc tinh giản ít nhất 2 người |
| Cơ cấu `GK / DEF / MID / FW` | `3 / 9 / 6 / 9` | `2–3 / 7–9 / 6–9 / 4–6` | Tuyến `FW` dư ít nhất 3 người (`9 > 6`); tổng cận dưới `19 <= 23`, cận trên `27 >= 25` → **Nhất quán** |
| Tổng quỹ lương Gross | `69.24` M EUR/năm | $\le 75.00$ M EUR/năm | Dư địa `5.76` M EUR trước khi bán → **Có lực ràng buộc** |
| Tổng giá trị thị trường | `450.70` M EUR | Ngân sách ròng $\le 120$ M EUR | Linh hoạt tái đầu tư nếu bán bớt cầu thủ dư thừa |
| Số cầu thủ trẻ (`<= 24` tuổi) | `5` người | $\ge 6$ người | Tập $I \cup J$ có `26` người U24 → **Khả thi & có lực ràng buộc** |
| Độ tuổi trung bình | `26.70` tuổi | $\le 26.50$ tuổi | Tập `CURRENT` có min tuổi TB 23 người = `25.78`, tập `TARGET` TB `24.85` → **Khả thi & có lực ràng buộc** |
| Tổng điểm chuyên môn hiện tại | `1,239.16` *(27 người; TB `45.89`)* | Tối đa hóa | Mốc đối chiếu (Baseline) để đo mức cải thiện sau tối ưu ở Giai đoạn 6–7 |

- **Tổng kích thước bài toán:**
  - **Mô hình 1 (`Base MILP`):** `98` biến nhị phân, `41` ràng buộc tuyến tính.
  - **Mô hình 2 (`Realistic MILP`):** `98` biến nhị phân, `42` ràng buộc tuyến tính.
- **Loại trừ đúng phạm vi đã chốt:** Không đưa FFP / UEFA SCR, không đưa ràng buộc ngưỡng chất lượng theo từng vị trí, và không dùng hàm mục tiêu đa mục tiêu chi phí.

---

# Báo cáo Giai đoạn 4 – Hệ thống đánh giá chuyên môn (`Score`) theo vị trí

- **Script tái lập:** `src/score_players.py`
- **Đầu vào:** `data/processed/players_master_clean.csv` (`71` cầu thủ)
- **Đầu ra:** `data/processed/players_scored.csv` (`71` cầu thủ, có đầy đủ cột `score_final` thang `0–100`)
- **Phương pháp đã chốt:**
  - **Cách B:** Tách 7 bộ trọng số chuyên môn theo vai trò (`GK`, `DEF_CB`, `DEF_FB`, `MID_DM_CM`, `MID_AM_RM`, `FW_CF`, `FW_WINGER`).
  - **Chuẩn hóa 2 tầng:** Z-score từng chỉ số (cắt biên `[-2.5, +2.5]`) → chuẩn hóa tổng Z theo từng vai trò → **Min-Max về `[0, 100]`** trong từng tuyến chính (`GK`, `DEF`, `MID`, `FW`).
  - **Xử lý mẫu nhỏ (`< 900` phút):** Co giãn về phân vị 20 của tuyến theo công thức `score_final = w * score_raw + (1 - w) * score_prior` với `w = min(1, minutes / 900)`.
  - **Xử lý Serie B (`Giuseppe Ambrosino`):** Tính từ 2 chỉ số thực có (`goals_per90`, `assists_per90`) so với nhóm `FW_CF` rồi nhân hệ số quy đổi hạng đấu `0.75` (`ASSUMPTION`).

## 1. Thống kê phân bố `score_final` theo 4 tuyến chính

| Tuyến | Số cầu thủ | Điểm TB | Trung vị | Độ lệch chuẩn | Min | Max | Điểm nền dự bị (P20) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GK` | 7 | 44.70 | 34.99 | 35.51 | 0.00 | 100.00 | 15.17 |
| `DEF` | 23 | 49.66 | 50.38 | 27.34 | 0.00 | 100.00 | 23.45 |
| `MID` | 20 | 63.86 | 68.38 | 28.27 | 0.00 | 100.00 | 39.90 |
| `FW` | 21 | 41.35 | 37.30 | 27.14 | 1.96 | 100.00 | 20.34 |

## 2. Bảng xếp hạng đầy đủ 71 cầu thủ theo từng tuyến

### Tuyến `GK`

| Hạng | Cầu thủ | Tập | Vai trò | Tuổi | Phút | MV (M€) | Lương (M€) | `Score_raw` | **`Score_final`** | Ghi chú |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Michele Di Gregorio | `TARGET` | `Goalkeeper` | 26.9 | 2,964 | 18.00 | 0.83 | 100.00 | **100.00** | `FULL_METRICS_TOP5` |
| 2 | Marcin Bulka | `TARGET` | `Goalkeeper` | 24.7 | 3,060 | 20.00 | 0.36 | 86.97 | **86.97** | `FULL_METRICS_TOP5` |
| 3 | Elia Caprile | `CURRENT` | `Goalkeeper` | 22.9 | 2,160 | 6.00 | 0.64 | 59.36 | **59.36** | `FULL_METRICS_TOP5` |
| 4 | Wladimiro Falcone | `TARGET` | `Goalkeeper` | 29.2 | 3,510 | 5.00 | 1.11 | 34.99 | **34.99** | `FULL_METRICS_TOP5` |
| 5 | Nikita Contini | `CURRENT` | `Goalkeeper` | 28.1 | 16 | 0.40 | 0.56 | 82.83 | **16.39** | `PARTIAL_METRICS_WITH_SHRINKAGE` |
| 6 | Alex Meret | `CURRENT` | `Goalkeeper` | 27.3 | 3,494 | 12.00 | 2.78 | 15.17 | **15.17** | `FULL_METRICS_TOP5` |
| 7 | Noah Atubolu | `TARGET` | `Goalkeeper` | 22.1 | 4,080 | 10.00 | 0.75 | 0.00 | **0.00** | `FULL_METRICS_TOP5` |

### Tuyến `DEF`

| Hạng | Cầu thủ | Tập | Vai trò | Tuổi | Phút | MV (M€) | Lương (M€) | `Score_raw` | **`Score_final`** | Ghi chú |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Alessandro Buongiorno | `TARGET` | `Centre-Back` | 25.1 | 2,740 | 35.00 | 1.40 | 100.00 | **100.00** | `FULL_METRICS_TOP5` |
| 2 | Mário Rui | `CURRENT` | `Left-Back` | 33.1 | 1,563 | 3.50 | 3.33 | 86.81 | **86.81** | `FULL_METRICS_TOP5` |
| 3 | Mathías Olivera | `CURRENT` | `Left-Back` | 26.7 | 1,898 | 15.00 | 2.56 | 84.32 | **84.32** | `FULL_METRICS_TOP5` |
| 4 | Benjamin Henrichs | `TARGET` | `Right-Back` | 27.4 | 3,289 | 20.00 | 3.80 | 83.59 | **83.59** | `FULL_METRICS_TOP5` |
| 5 | Sepp van den Berg | `TARGET` | `Centre-Back` | 22.5 | 2,880 | 12.00 | 0.54 | 80.38 | **80.38** | `FULL_METRICS_TOP5` |
| 6 | Alejandro Grimaldo | `TARGET` | `Left-Back` | 28.8 | 4,077 | 45.00 | 7.10 | 76.75 | **76.75** | `FULL_METRICS_TOP5` |
| 7 | Giovanni Di Lorenzo | `CURRENT` | `Right-Back` | 30.9 | 4,171 | 15.00 | 5.56 | 74.12 | **74.12** | `FULL_METRICS_TOP5` |
| 8 | Waldemar Anton | `TARGET` | `Centre-Back` | 27.9 | 3,248 | 20.00 | 0.75 | 70.33 | **70.33** | `FULL_METRICS_TOP5` |
| 9 | Bradley Locko | `TARGET` | `Left-Back` | 22.1 | 2,961 | 12.00 | 0.50 | 57.14 | **57.14** | `FULL_METRICS_TOP5` |
| 10 | Caleb Okoli | `TARGET` | `Centre-Back` | 23.0 | 3,215 | 8.00 | 0.65 | 55.05 | **55.05** | `FULL_METRICS_TOP5` |
| 11 | Riccardo Calafiori | `TARGET` | `Left-Back` | 22.1 | 2,537 | 30.00 | 0.74 | 50.66 | **50.66** | `FULL_METRICS_TOP5` |
| 12 | Jeremie Frimpong | `TARGET` | `Right-Back` | 23.6 | 3,364 | 50.00 | 4.00 | 50.38 | **50.38** | `FULL_METRICS_TOP5` |
| 13 | Leo Østigård | `CURRENT` | `Centre-Back` | 24.6 | 1,947 | 8.00 | 1.54 | 42.28 | **42.28** | `FULL_METRICS_TOP5` |
| 14 | Amir Rrahmani | `CURRENT` | `Centre-Back` | 30.4 | 3,335 | 15.00 | 3.21 | 38.15 | **38.15** | `FULL_METRICS_TOP5` |
| 15 | Alessandro Zanoli | `CURRENT` | `Right-Back` | 23.7 | 1,062 | 5.00 | 0.74 | 34.25 | **34.25** | `FULL_METRICS_TOP5` |
| 16 | Michael Kayode | `TARGET` | `Right-Back` | 20.0 | 2,489 | 25.00 | 1.85 | 29.69 | **29.69** | `FULL_METRICS_TOP5` |
| 17 | Miguel Gutiérrez | `TARGET` | `Left-Back` | 22.9 | 3,378 | 25.00 | 0.33 | 25.14 | **25.14** | `FULL_METRICS_TOP5` |
| 18 | Valentin Gendrey | `TARGET` | `Right-Back` | 24.0 | 3,141 | 7.00 | 0.64 | 24.27 | **24.27** | `FULL_METRICS_TOP5` |
| 19 | Natan | `CURRENT` | `Centre-Back` | 23.4 | 1,496 | 12.00 | 3.33 | 22.91 | **22.91** | `FULL_METRICS_TOP5` |
| 20 | Juan Jesus | `CURRENT` | `Centre-Back` | 33.1 | 2,729 | 2.50 | 1.85 | 19.75 | **19.75** | `FULL_METRICS_TOP5` |
| 21 | Pasquale Mazzocchi | `CURRENT` | `Right-Back` | 28.9 | 1,872 | 3.00 | 1.85 | 18.11 | **18.11** | `FULL_METRICS_TOP5` |
| 22 | Gianluca Mancini | `TARGET` | `Centre-Back` | 28.2 | 4,049 | 25.00 | 6.48 | 18.08 | **18.08** | `FULL_METRICS_TOP5` |
| 23 | Domagoj Bradarić | `TARGET` | `Left-Back` | 24.6 | 2,976 | 5.00 | 0.44 | 0.00 | **0.00** | `FULL_METRICS_TOP5` |

### Tuyến `MID`

| Hạng | Cầu thủ | Tập | Vai trò | Tuổi | Phút | MV (M€) | Lương (M€) | `Score_raw` | **`Score_final`** | Ghi chú |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Lazar Samardžić | `TARGET` | `Attacking Midfield` | 22.4 | 2,382 | 20.00 | 0.51 | 100.00 | **100.00** | `FULL_METRICS_TOP5` |
| 2 | Ismaël Bennacer | `TARGET` | `Defensive Midfield` | 26.6 | 1,335 | 30.00 | 7.40 | 99.09 | **99.09** | `FULL_METRICS_TOP5` |
| 3 | Tijjani Reijnders | `TARGET` | `Central Midfield` | 25.9 | 3,871 | 30.00 | 2.69 | 96.60 | **96.60** | `FULL_METRICS_TOP5` |
| 4 | Angel Gomes | `TARGET` | `Attacking Midfield` | 23.8 | 2,795 | 25.00 | 0.71 | 89.75 | **89.75** | `FULL_METRICS_TOP5` |
| 5 | Pepelu | `TARGET` | `Defensive Midfield` | 25.9 | 3,495 | 22.00 | 1.67 | 86.83 | **86.83** | `FULL_METRICS_TOP5` |
| 6 | Mario Pašalić | `TARGET` | `Central Midfield` | 29.4 | 2,729 | 13.00 | 1.80 | 83.54 | **83.54** | `FULL_METRICS_TOP5` |
| 7 | Mahdi Camara | `TARGET` | `Central Midfield` | 26.0 | 2,038 | 10.00 | 0.30 | 82.57 | **82.57** | `FULL_METRICS_TOP5` |
| 8 | Frank Anguissa | `CURRENT` | `Central Midfield` | 28.6 | 3,421 | 27.00 | 3.46 | 76.10 | **76.10** | `FULL_METRICS_TOP5` |
| 9 | James Ward-Prowse | `TARGET` | `Central Midfield` | 29.7 | 3,995 | 30.00 | 7.08 | 70.65 | **70.65** | `FULL_METRICS_TOP5` |
| 10 | Joris Chotard | `TARGET` | `Defensive Midfield` | 22.8 | 2,593 | 10.00 | 0.30 | 68.78 | **68.78** | `FULL_METRICS_TOP5` |
| 11 | Bryan Cristante | `TARGET` | `Defensive Midfield` | 29.3 | 4,540 | 20.00 | 5.10 | 67.98 | **67.98** | `FULL_METRICS_TOP5` |
| 11 | Jens Cajuste | `CURRENT` | `Defensive Midfield` | 24.9 | 1,408 | 10.00 | 1.54 | 67.98 | **67.98** | `FULL_METRICS_TOP5` |
| 13 | Stanislav Lobotka | `CURRENT` | `Defensive Midfield` | 29.6 | 4,191 | 28.00 | 3.59 | 64.03 | **64.03** | `FULL_METRICS_TOP5` |
| 14 | Enzo Millot | `TARGET` | `Attacking Midfield` | 22.0 | 2,492 | 30.00 | 1.90 | 61.99 | **61.99** | `FULL_METRICS_TOP5` |
| 15 | Gianluca Gaetano | `CURRENT` | `Defensive Midfield` | 24.2 | 1,048 | 6.00 | 0.19 | 55.50 | **55.50** | `FULL_METRICS_TOP5` |
| 16 | Alessio Zerbin | `CURRENT` | `Right Midfield` | 25.3 | 897 | 4.00 | 0.33 | 43.97 | **43.96** | `FULL_METRICS_WITH_SHRINKAGE` |
| 17 | Tomas Suslov | `TARGET` | `Attacking Midfield` | 22.1 | 2,164 | 7.00 | 0.51 | 23.61 | **23.61** | `FULL_METRICS_TOP5` |
| 18 | Javi Guerra | `TARGET` | `Central Midfield` | 21.1 | 2,734 | 20.00 | 0.40 | 21.29 | **21.29** | `FULL_METRICS_TOP5` |
| 19 | Matteo Prati | `TARGET` | `Defensive Midfield` | 20.5 | 1,973 | 10.00 | 0.44 | 17.00 | **17.00** | `FULL_METRICS_TOP5` |
| 20 | Michael Folorunsho | `CURRENT` | `Central Midfield` | 26.4 | 2,794 | 8.50 | 0.74 | 0.00 | **0.00** | `FULL_METRICS_TOP5` |

### Tuyến `FW`

| Hạng | Cầu thủ | Tập | Vai trò | Tuổi | Phút | MV (M€) | Lương (M€) | `Score_raw` | **`Score_final`** | Ghi chú |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Khvicha Kvaratskhelia | `CURRENT` | `Left Winger` | 23.4 | 3,594 | 80.00 | 1.54 | 100.00 | **100.00** | `FULL_METRICS_TOP5` |
| 2 | Victor Osimhen | `CURRENT` | `Centre-Forward` | 25.5 | 2,476 | 100.00 | 12.82 | 98.20 | **98.20** | `FULL_METRICS_TOP5` |
| 3 | Federico Chiesa | `TARGET` | `Right Winger` | 26.7 | 2,512 | 35.00 | 9.20 | 68.75 | **68.75** | `FULL_METRICS_TOP5` |
| 4 | Thijs Dallinga | `TARGET` | `Centre-Forward` | 23.9 | 3,263 | 18.00 | 0.12 | 67.35 | **67.35** | `FULL_METRICS_TOP5` |
| 5 | Matteo Politano | `CURRENT` | `Right Winger` | 30.9 | 3,126 | 13.00 | 4.07 | 61.45 | **61.45** | `FULL_METRICS_TOP5` |
| 6 | Savinho | `TARGET` | `Left Winger` | 20.2 | 3,253 | 50.00 | 1.00 | 59.45 | **59.45** | `FULL_METRICS_TOP5` |
| 7 | Jarrod Bowen | `TARGET` | `Right Winger` | 27.5 | 3,662 | 50.00 | 9.10 | 58.20 | **58.20** | `FULL_METRICS_TOP5` |
| 8 | Takumi Minamino | `TARGET` | `Left Winger` | 29.5 | 2,127 | 20.00 | 3.46 | 51.10 | **51.10** | `FULL_METRICS_TOP5` |
| 9 | Giovanni Simeone | `CURRENT` | `Centre-Forward` | 29.0 | 1,093 | 10.00 | 3.33 | 44.77 | **44.77** | `FULL_METRICS_TOP5` |
| 10 | Joshua Zirkzee | `TARGET` | `Centre-Forward` | 23.1 | 2,942 | 50.00 | 1.10 | 37.72 | **37.72** | `FULL_METRICS_TOP5` |
| 11 | Giacomo Raspadori | `CURRENT` | `Second Striker` | 24.4 | 1,900 | 25.00 | 4.63 | 37.30 | **37.30** | `FULL_METRICS_TOP5` |
| 12 | Walid Cheddira | `CURRENT` | `Centre-Forward` | 26.4 | 2,322 | 6.00 | 0.28 | 31.26 | **31.26** | `FULL_METRICS_TOP5` |
| 13 | Cyril Ngonge | `CURRENT` | `Right Winger` | 24.1 | 1,841 | 12.00 | 1.54 | 30.93 | **30.93** | `FULL_METRICS_TOP5` |
| 14 | Matías Soulé | `TARGET` | `Right Winger` | 21.2 | 3,263 | 25.00 | 0.56 | 26.10 | **26.10** | `FULL_METRICS_TOP5` |
| 15 | Carlton Morris | `TARGET` | `Centre-Forward` | 28.5 | 3,214 | 13.00 | 0.62 | 22.34 | **22.34** | `FULL_METRICS_TOP5` |
| 16 | Zito Luvumbo | `TARGET` | `Right Winger` | 22.3 | 2,099 | 7.50 | 1.11 | 20.35 | **20.35** | `FULL_METRICS_TOP5` |
| 17 | Mohamed Daramy | `TARGET` | `Left Winger` | 22.5 | 1,656 | 10.00 | 1.50 | 20.29 | **20.29** | `FULL_METRICS_TOP5` |
| 18 | Mattia Zaccagni | `TARGET` | `Left Winger` | 29.0 | 2,519 | 20.00 | 3.50 | 14.74 | **14.74** | `FULL_METRICS_TOP5` |
| 19 | Giuseppe Ambrosino | `CURRENT` | `Centre-Forward` | 20.8 | 1,261 | 1.80 | 0.28 | 17.16 | **12.87** | `SERIE_B_BASE_FALLBACK_x0.75` |
| 20 | Jesper Lindstrøm | `CURRENT` | `Right Winger` | 24.3 | 759 | 22.00 | 2.95 | 0.00 | **3.19** | `FULL_METRICS_WITH_SHRINKAGE` |
| 21 | Dany Mota | `TARGET` | `Centre-Forward` | 26.2 | 2,148 | 5.00 | 1.11 | 1.96 | **1.96** | `FULL_METRICS_TOP5` |
