# Napoli Transfer Optimization (Summer 2024)

Dự án xây dựng mô hình tối ưu hóa chiến lược chuyển nhượng cầu thủ bằng **Quy hoạch tuyến tính nguyên hỗn hợp (MILP / 0-1 ILP)** cho **SSC Napoli** trong kỳ chuyển nhượng **mùa hè 2024** (mốc ra quyết định giả định: `01/07/2024`, dựa trên dữ liệu chuyên môn mùa `2023–2024`).

> **Tài liệu phạm vi dự án:** [docs/Project_Brief_Napoli_Transfer_Optimization.md](docs/Project_Brief_Napoli_Transfer_Optimization.md)

## Tóm tắt kết quả chính (Gurobi 14.0 – `MIPGap = 0.00%`)

| Chỉ tiêu | Hiện tại (27 người) | Mô hình 1 – Cơ sở (`Base MILP`) | Mô hình 2 – Thực tế (`≤ 8` tân binh) |
|---|---:|---:|---:|
| Quy mô (`23–25`) | 27 | **25** | **25** |
| Cơ cấu `GK / DEF / MID / FW` | `3 / 9 / 6 / 9` | `3 / 9 / 9 / 4` | `3 / 8 / 9 / 5` |
| Giữ / Bán / Mua | `27 / 0 / 0` | `7 / 20 / 18` | **`17 / 10 / 8`** |
| **Tổng điểm chuyên môn ($Z^*$)** | `1,239.16` | **`2,040.58`** | **`1,821.37`** |
| **Điểm trung bình / cầu thủ** | `45.89` | **`81.62`** | **`72.85`** |
| **Chi ròng chuyển nhượng** (≤ 120M€) | `0.00` | **`103.80`** | **`109.80`** |
| **Quỹ lương Gross** (≤ 75M€/năm) | `69.24` | **`61.14`** | **`67.52`** |
| Cầu thủ trẻ U24 (≥ 6) / Tuổi TB (≤ 26.5) | `5` / `26.70` | `8` / `26.21` | `6` / `26.24` |

*(Xem chi tiết danh sách MUA / BÁN / GIỮ và 6 thí nghiệm phân tích độ nhạy tại [results/final_results_report.md](results/final_results_report.md).)*

## Cấu trúc thư mục

```text
Napoli-Transfer-Optimization/
├── README.md                                        # Hướng dẫn tổng quan & cách chạy dự án
├── requirements.txt                                 # Danh sách thư viện Python
├── .gitignore                                       # Loại trừ .venv/, data/raw/, license Gurobi
│
├── docs/                                            # Tài liệu dự án, dữ liệu & mô hình toán
│   ├── Project_Brief_Napoli_Transfer_Optimization.md
│   ├── data_report.md                               # Tổng hợp GĐ 1–3 (schema, kiểm chứng 27 Napoli, data gap, cleaning 12/12)
│   ├── data_sources.csv                             # Sổ đăng ký nguồn dữ liệu & mức độ tin cậy
│   └── milp_model_and_scoring.md                    # Tổng hợp GĐ 4–5 (công thức chấm điểm & đặc tả MILP)
│
├── data/
│   ├── raw/                                         # [KHÔNG PUSH] Dữ liệu gốc Transfermarkt CSV & FBref Big 5 RDS
│   ├── external/                                    # Dữ liệu bổ sung nguồn ngoài
│   │   └── capology_wages_2023_2024.csv             # Lương Gross mùa 2023–2024 cho 71 cầu thủ (Capology/FBref)
│   └── processed/                                   # 4 bảng dữ liệu chuẩn hóa cốt lõi
│       ├── current_squad.csv                        # 27 cầu thủ Napoli đã xác minh tại 01/07/2024
│       ├── transfer_targets.csv                     # 44 ứng viên chuyển nhượng (Top 5 châu Âu, <= 01/07/2024)
│       ├── players_master_clean.csv                 # Bảng sạch hợp nhất 71 cầu thủ × 62 cột (12/12 PASS)
│       └── players_scored.csv                       # Bảng đã chấm điểm Score 0–100 (71 cầu thủ × 72 cột)
│
├── src/                                             # Mã nguồn Python chia 4 phân hệ rõ ràng
│   ├── data/
│   │   ├── download_data.py                         # Tải dữ liệu gốc Transfermarkt & FBref -> data/raw/
│   │   └── prepare_dataset.py                       # Pipeline GĐ 2–3: lọc mốc 01/07/2024, ghép lương/FBref, làm sạch
│   ├── features/
│   │   └── score_players.py                         # GĐ 4: Chấm điểm theo 7 vai trò + Min-Max [0, 100]
│   ├── optimization/
│   │   └── solve_milp.py                            # GĐ 6: Mô hình & bộ giải Gurobi (Base + Realistic MILP)
│   └── evaluation/
│       └── run_experiments.py                       # GĐ 7: 6 thí nghiệm thực nghiệm & phân tích độ nhạy
│
├── results/                                         # Kết quả chạy mô hình & thực nghiệm (GĐ 6–7)
│   ├── final_results_report.md                      # Báo cáo đầy đủ nghiệm tối ưu & 6 thí nghiệm độ nhạy
│   ├── solution_base_milp.csv                       # Quyết định KEEP/SELL/BUY Mô hình 1 (Cơ sở)
│   ├── solution_realistic_milp.csv                  # Quyết định KEEP/SELL/BUY Mô hình 2 (Thực tế <= 8 mua)
│   └── sensitivity_results.xlsx                     # File Excel tổng hợp 5 bảng độ nhạy (Exp1..Exp5)
│
└── notebooks/                                       # Không gian cho Jupyter Notebook phân tích bổ sung
```

## Hướng dẫn cài đặt & chạy lại toàn bộ dự án

Mở terminal (Windows PowerShell) tại thư mục gốc của dự án:

```powershell
# 1. Tạo và kích hoạt môi trường ảo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Tải dữ liệu gốc (~350 MB) vào data/raw/ (chỉ cần chạy lần đầu)
python src/data/download_data.py

# 3. Chạy trọn bộ pipeline từ dữ liệu thô -> chấm điểm -> giải Gurobi -> độ nhạy
python src/data/prepare_dataset.py
python src/features/score_players.py
python src/optimization/solve_milp.py
python src/evaluation/run_experiments.py
```

> **Lưu ý về Gurobi:** Bài toán có `98` biến nhị phân và `41–42` ràng buộc tuyến tính nên chạy mượt ngay bằng giấy phép miễn phí đi kèm gói `gurobipy` (hỗ trợ tối đa `2,000` biến × `2,000` ràng buộc) mà không cần cấu hình file `gurobi.lic`.
