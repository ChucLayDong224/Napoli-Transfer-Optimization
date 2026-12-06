# Báo cáo Kết quả Tối ưu hóa & Phân tích Độ nhạy (Giai đoạn 6 & 7)

- **Bộ giải:** Python + Gurobi (`src/optimization/solve_milp.py`) | **Thực nghiệm:** `src/evaluation/run_experiments.py`
- **File số liệu chi tiết:** `results/solution_base_milp.csv`, `results/solution_realistic_milp.csv`, `results/sensitivity_results.xlsx`

## Phần A – Kết quả Giải tối ưu Gurobi (Giai đoạn 6)

### 1. So sánh tổng quan: Trước chuyển nhượng vs Mô hình 1 (Base) vs Mô hình 2 (Realistic ≤ 8 mua)

| Chỉ tiêu | Hiện tại (27 người) | Mô hình 1 – Cơ sở (`Base MILP`) | Mô hình 2 – Thực tế (`≤ 8` mua) |
|---|---:|---:|---:|
| Quy mô (`23–25`) | 27 | **25** | **25** |
| Cơ cấu `GK/DEF/MID/FW` | `3/9/6/9` | `3/9/9/4` | `3/8/9/5` |
| Giữ / Bán / Mua | `27 / 0 / 0` | `7 / 20 / 18` | **`17 / 10 / 8`** |
| **Tổng điểm chuyên môn ($Z^*$)** | `1239.16` | **`2040.58`** | **`1821.37`** |
| **Điểm TB / cầu thủ** | `45.89` | **`81.62`** | **`72.85`** |
| Tổng mua / Tổng bán (M€) | `0 / 0` | `395.00 / 291.20` | `190.00 / 80.20` |
| **Chi ròng** (≤ 120M€) | `0.00` | **`103.80`** | **`109.80`** |
| **Quỹ lương Gross** (≤ 75M€/năm) | `69.24` | **`61.14`** | **`67.52`** |
| U24 (≥ 6) / Tuổi TB (≤ 26.5) | `5` / `26.70` | `8` / `26.21` | `6` / `26.24` |
| Thời gian giải / `MIPGap` | — | `0.0140s` / `0.00%` | `0.0030s` / `0.00%` |

### 2. Phương án khuyến nghị – Mô hình 2 (Thực tế, mua tối đa 8 tân binh)

#### Danh sách MUA MỚI (`BUY` — 8 cầu thủ, tổng chi `190.00M€`)

| Tuyến | Cầu thủ | Vai trò | CLB tại 01/07/2024 | Tuổi | Phí (M€) | Lương (M€/năm) | **`Score`** |
|---|---|---|---|---:|---:|---:|---:|
| `GK` | Michele Di Gregorio | `Goalkeeper` | AC Monza | 26.9 | 18.00 | 0.83 | **100.00** |
| `GK` | Marcin Bulka | `Goalkeeper` | OGC Nice | 24.7 | 20.00 | 0.36 | **86.97** |
| `DEF` | Alessandro Buongiorno | `Centre-Back` | Torino FC | 25.1 | 35.00 | 1.40 | **100.00** |
| `DEF` | Sepp van den Berg | `Centre-Back` | Liverpool FC | 22.5 | 12.00 | 0.54 | **80.38** |
| `MID` | Lazar Samardžić | `Attacking Midfield` | Udinese Calcio | 22.4 | 20.00 | 0.51 | **100.00** |
| `MID` | Ismaël Bennacer | `Defensive Midfield` | AC Milan | 26.6 | 30.00 | 7.40 | **99.09** |
| `MID` | Tijjani Reijnders | `Central Midfield` | AC Milan | 25.9 | 30.00 | 2.69 | **96.60** |
| `MID` | Angel Gomes | `Attacking Midfield` | LOSC Lille | 23.8 | 25.00 | 0.71 | **89.75** |

#### Danh sách BÁN ĐI (`SELL` — 10 cầu thủ, tổng thu `80.20M€`)

| Tuyến | Cầu thủ | Vai trò | CLB tại 01/07/2024 | Tuổi | Phí (M€) | Lương (M€/năm) | **`Score`** |
|---|---|---|---|---:|---:|---:|---:|
| `GK` | Nikita Contini | `Goalkeeper` | SSC Napoli | 28.1 | 0.40 | 0.56 | **16.39** |
| `GK` | Alex Meret | `Goalkeeper` | SSC Napoli | 27.3 | 12.00 | 2.78 | **15.17** |
| `DEF` | Natan | `Centre-Back` | SSC Napoli | 23.4 | 12.00 | 3.33 | **22.91** |
| `DEF` | Juan Jesus | `Centre-Back` | SSC Napoli | 33.1 | 2.50 | 1.85 | **19.75** |
| `DEF` | Pasquale Mazzocchi | `Right-Back` | SSC Napoli | 28.9 | 3.00 | 1.85 | **18.11** |
| `MID` | Michael Folorunsho | `Central Midfield` | SSC Napoli | 26.4 | 8.50 | 0.74 | **0.00** |
| `FW` | Walid Cheddira | `Centre-Forward` | SSC Napoli | 26.4 | 6.00 | 0.28 | **31.26** |
| `FW` | Cyril Ngonge | `Right Winger` | SSC Napoli | 24.1 | 12.00 | 1.54 | **30.93** |
| `FW` | Giuseppe Ambrosino | `Centre-Forward` | SSC Napoli | 20.8 | 1.80 | 0.28 | **12.87** |
| `FW` | Jesper Lindstrøm | `Right Winger` | SSC Napoli | 24.3 | 22.00 | 2.95 | **3.19** |

#### Danh sách GIỮ LẠI (`KEEP` — 17 cầu thủ)

| Tuyến | Cầu thủ | Vai trò | CLB tại 01/07/2024 | Tuổi | Phí (M€) | Lương (M€/năm) | **`Score`** |
|---|---|---|---|---:|---:|---:|---:|
| `GK` | Elia Caprile | `Goalkeeper` | SSC Napoli | 22.9 | 6.00 | 0.64 | **59.36** |
| `DEF` | Mário Rui | `Left-Back` | SSC Napoli | 33.1 | 3.50 | 3.33 | **86.81** |
| `DEF` | Mathías Olivera | `Left-Back` | SSC Napoli | 26.7 | 15.00 | 2.56 | **84.32** |
| `DEF` | Giovanni Di Lorenzo | `Right-Back` | SSC Napoli | 30.9 | 15.00 | 5.56 | **74.12** |
| `DEF` | Leo Østigård | `Centre-Back` | SSC Napoli | 24.6 | 8.00 | 1.54 | **42.28** |
| `DEF` | Amir Rrahmani | `Centre-Back` | SSC Napoli | 30.4 | 15.00 | 3.21 | **38.15** |
| `DEF` | Alessandro Zanoli | `Right-Back` | SSC Napoli | 23.7 | 5.00 | 0.74 | **34.25** |
| `MID` | Frank Anguissa | `Central Midfield` | SSC Napoli | 28.6 | 27.00 | 3.46 | **76.10** |
| `MID` | Jens Cajuste | `Defensive Midfield` | SSC Napoli | 24.9 | 10.00 | 1.54 | **67.98** |
| `MID` | Stanislav Lobotka | `Defensive Midfield` | SSC Napoli | 29.6 | 28.00 | 3.59 | **64.03** |
| `MID` | Gianluca Gaetano | `Defensive Midfield` | SSC Napoli | 24.2 | 6.00 | 0.19 | **55.50** |
| `MID` | Alessio Zerbin | `Right Midfield` | SSC Napoli | 25.3 | 4.00 | 0.33 | **43.96** |
| `FW` | Khvicha Kvaratskhelia | `Left Winger` | SSC Napoli | 23.4 | 80.00 | 1.54 | **100.00** |
| `FW` | Victor Osimhen | `Centre-Forward` | SSC Napoli | 25.5 | 100.00 | 12.82 | **98.20** |
| `FW` | Matteo Politano | `Right Winger` | SSC Napoli | 30.9 | 13.00 | 4.07 | **61.45** |
| `FW` | Giovanni Simeone | `Centre-Forward` | SSC Napoli | 29.0 | 10.00 | 3.33 | **44.77** |
| `FW` | Giacomo Raspadori | `Second Striker` | SSC Napoli | 24.4 | 25.00 | 4.63 | **37.30** |

### 3. Phương án tham chiếu – Mô hình 1 (Cơ sở – không giới hạn số lượt mua)
- **MUA (18):** Michele Di Gregorio, Alessandro Buongiorno, Lazar Samardžić, Ismaël Bennacer, Tijjani Reijnders, Angel Gomes, Marcin Bulka, Pepelu, Benjamin Henrichs, Mario Pašalić, Mahdi Camara, Sepp van den Berg, Alejandro Grimaldo, Waldemar Anton, Joris Chotard, Federico Chiesa, Thijs Dallinga, Bradley Locko
- **BÁN (20):** Michael Folorunsho, Jesper Lindstrøm, Giuseppe Ambrosino, Alex Meret, Nikita Contini, Pasquale Mazzocchi, Juan Jesus, Natan, Cyril Ngonge, Walid Cheddira, Alessandro Zanoli, Giacomo Raspadori, Amir Rrahmani, Leo Østigård, Alessio Zerbin, Giovanni Simeone, Gianluca Gaetano, Stanislav Lobotka, Jens Cajuste, Victor Osimhen
- **GIỮ (7):** Khvicha Kvaratskhelia, Mário Rui, Mathías Olivera, Frank Anguissa, Giovanni Di Lorenzo, Matteo Politano, Elia Caprile
*(Chi tiết từng cầu thủ của Mô hình 1 xem tại `results/solution_base_milp.csv`.)*

---

## Phần B – Thực nghiệm & Phân tích Độ nhạy (Giai đoạn 7)

### 1. Thí nghiệm 1 – Đối chiếu Baseline & Kiểm định khả thi

| Kịch bản | Giữ / Bán / Mua | Cơ cấu | Tổng điểm $Z^*$ | Chi ròng (M€) | Quỹ lương (M€) | Osimhen |
|---|---|---|---:|---:|---:|---|
| `0_Current_27 (Truoc CN)` | `27 / 0 / 0` | `3/9/6/9` | **1239.16** | 0.00 | 69.24 | `KEEP` |
| `1_NoBuy_TrimOnly (khong U24)` | `24 / 3 / 0` | `3/9/6/6` | **1192.17** | -35.80 | 64.47 | `KEEP` |
| `2_NoBuy_WithU24 (kiem tra kha thi)` | **INFEASIBLE** | — | — | — | — | — |
| `3_Realistic_8Buys (Mo hinh 2)` | `17 / 10 / 8` | `3/8/9/5` | **1821.37** | 109.80 | 67.52 | `KEEP` |
| `4_Realistic_NoWageCap` | `17 / 10 / 8` | `3/8/9/5` | **1821.37** | 109.80 | 67.52 | `KEEP` |
| `5_Base_Unlimited (Mo hinh 1)` | `7 / 20 / 18` | `3/9/9/4` | **2040.58** | 103.80 | 61.14 | `SELL` |
| `6_Base_NoWageCap` | `7 / 20 / 18` | `3/9/9/4` | **2040.58** | 103.80 | 61.14 | `SELL` |

### 2. Thí nghiệm 2 – Độ nhạy Ngân sách chuyển nhượng ($B = 0 \dots 180$M€)

| Trần $B$ (M€) | MH2 $Z^*$ | Tăng cận biên | Chi ròng (M€) | Quỹ lương (M€) | Osimhen | MH1 (Base) $Z^*$ |
|---:|---:|---:|---:|---:|---|---:|
| **0** | **1741.37** | — | -1.20 | 54.09 | `SELL` | 1963.65 |
| **30** | **1754.43** | +13.06 | 15.80 | 54.98 | `SELL` | 1986.78 |
| **60** | **1785.75** | +31.32 | 53.80 | 55.18 | `KEEP` | 2010.76 |
| **90** | **1808.11** | +22.36 | 87.80 | 61.50 | `KEEP` | 2032.46 |
| **120** | **1821.37** | +13.26 | 109.80 | 67.52 | `KEEP` | 2040.58 |
| **150** | **1821.37** | +0.00 | 109.80 | 67.52 | `KEEP` | 2059.82 |
| **180** | **1821.37** | +0.00 | 109.80 | 67.52 | `KEEP` | 2073.52 |

### 3. Thí nghiệm 3 – Độ nhạy Quỹ lương Gross ($W_{\max} = 45 \dots 100$M€/năm) *(Đóng góp trọng tâm)*

| Trần $W_{\max}$ (M€) | MH2 $Z^*$ | Lương thực (M€) | Chi ròng (M€) | Osimhen | MH1 $Z^*$ |
|---:|---:|---:|---:|---|---:|
| **45** | **1731.54** | 44.79 | -17.20 | `SELL` | 2001.46 |
| **50** | **1742.17** | 49.25 | 7.80 | `SELL` | 2012.21 |
| **55** | **1791.59** | 54.40 | 67.80 | `KEEP` | 2031.28 |
| **60** | **1803.07** | 57.44 | 82.80 | `KEEP` | 2040.21 |
| **65** | **1815.33** | 63.17 | 90.80 | `KEEP` | 2040.58 |
| **70** | **1821.37** | 67.52 | 109.80 | `KEEP` | 2040.58 |
| **75** | **1821.37** | 67.52 | 109.80 | `KEEP` | 2040.58 |
| **85** | **1821.37** | 67.52 | 109.80 | `KEEP` | 2040.58 |
| **100** | **1821.37** | 67.52 | 109.80 | `KEEP` | 2040.58 |

### 4. Thí nghiệm 4 – Đánh đổi Biến động đội hình ($M_{\max} = 2 \dots 20$ tân binh)

| Trần mua $M_{\max}$ | Mua thực | Tổng điểm $Z^*$ | % cực đại tự do | Chi ròng (M€) | Lương (M€) | Osimhen |
|---:|---:|---:|---:|---:|---:|---|
| **2** | 2 | **1361.84** | 66.7% | 12.70 | 65.10 | `KEEP` |
| **4** | 4 | **1546.67** | 75.8% | 45.20 | 63.81 | `KEEP` |
| **6** | 6 | **1708.19** | 83.7% | 95.80 | 70.23 | `KEEP` |
| **7** | 7 | **1765.66** | 86.5% | 95.80 | 67.44 | `KEEP` |
| **8** | 8 | **1821.37** | 89.3% | 109.80 | 67.52 | `KEEP` |
| **10** | 10 | **1906.27** | 93.4% | 110.80 | 66.66 | `KEEP` |
| **12** | 12 | **1962.22** | 96.2% | 112.80 | 63.78 | `KEEP` |
| **15** | 15 | **2019.48** | 99.0% | 119.80 | 60.34 | `KEEP` |
| **20** | 18 | **2040.58** | 100.0% | 103.80 | 61.14 | `SELL` |

### 5. Thí nghiệm 5 – Stress-test Thị trường & Nhóm 6 Tân binh Cốt lõi Bền vững

| Kịch bản | Tổng điểm $Z^*$ | Chi ròng (M€) | Lương (M€) | Osimhen | Dallinga? | Trùng S0 |
|---|---:|---:|---:|---|---|---|
| `S0_Baseline (1.0x)` | **1821.37** | 109.80 | 67.52 | `KEEP` | `NO` | `8/8` |
| `S1_HardNegotiation (1.15x/0.90x)` | **1802.32** | 117.72 | 64.28 | `KEEP` | `NO` | `7/8` |
| `S2_VeryHardMarket (1.25x/0.85x)` | **1789.04** | 118.18 | 55.05 | `KEEP` | `NO` | `6/8` |
| `S3_WageInflation20 (+20% wage)` | **1821.37** | 109.80 | 70.41 | `KEEP` | `NO` | `8/8` |
| `S4_CombinedStress (1.15/0.90/+20%)` | **1802.32** | 117.72 | 67.39 | `KEEP` | `NO` | `7/8` |
| `S5_DallingaWageFix_Real (1.5M)` | **1821.37** | 109.80 | 67.52 | `KEEP` | `NO` | `8/8` |
| `S6_DallingaWageFix_Base (1.5M)` | **2040.58** | 103.80 | 62.52 | `SELL` | `BUY` | `—` |

- **6 tân binh xuất hiện `6/6` kịch bản (100% bền vững):** Alessandro Buongiorno, Angel Gomes, Lazar Samardžić, Marcin Bulka, Michele Di Gregorio, Sepp van den Berg
- **Tần suất đầy đủ:** Alessandro Buongiorno (6/6), Angel Gomes (6/6), Lazar Samardžić (6/6), Marcin Bulka (6/6), Michele Di Gregorio (6/6), Sepp van den Berg (6/6), Ismaël Bennacer (5/6), Tijjani Reijnders (3/6), Benjamin Henrichs (2/6), Mahdi Camara (1/6), Pepelu (1/6)

### 6. Thí nghiệm 6 – Độ nhạy Phương pháp chấm điểm (`Min-Max` vs `T-score`)
- **Mô hình 2 (`≤ 8` mua):** Trùng khớp **`7 / 8` tân binh (`87.5%`)**: Alessandro Buongiorno, Angel Gomes, Ismaël Bennacer, Lazar Samardžić, Michele Di Gregorio, Sepp van den Berg, Tijjani Reijnders.
- **Khác biệt duy nhất:** `Min-Max` chọn `Marcin Bulka` (cơ cấu `3/8/9/5`); `T-score` chọn `Benjamin Henrichs` (cơ cấu `2/9/8/6`).
- **Tổng điểm T-score:** MH2 = `1423.29` | MH1 = `1496.26`.
