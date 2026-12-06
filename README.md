# Napoli Transfer Optimization (Summer 2024)

Dự án xây dựng mô hình tối ưu hóa chiến lược chuyển nhượng cầu thủ bằng **Mixed-Integer Linear Programming (MILP)** cho **SSC Napoli** trong kỳ chuyển nhượng **mùa hè 2024** (mốc ra quyết định giả định: `01/07/2024`, dựa trên dữ liệu chuyên môn mùa `2023–2024`).

> **Tài liệu phạm vi dự án:** Xem chi tiết tại [Project_Brief_Napoli_Transfer_Optimization.md](Project_Brief_Napoli_Transfer_Optimization.md).

## Mục tiêu & Phạm vi chính
- **Câu lạc bộ:** SSC Napoli (Serie A, Italy)
- **Mùa dữ liệu chuyên môn:** 2023–2024
- **Kỳ chuyển nhượng mô phỏng:** Hè 2024 (mốc `01/07/2024`, không sử dụng thông tin sau mốc này để giả lập quyết định)
- **Đóng góp trọng tâm:** Mô hình hóa tách biệt đồng thời **ngân sách chuyển nhượng** (giả định 120 triệu EUR) và **quỹ lương hằng năm** (giả định tối đa 75 triệu EUR/năm)
- **Quy mô đội hình cuối kỳ:** 23–25 cầu thủ theo cơ cấu vị trí GK / DEF / MID / FW
- **Công cụ dự kiến:** Python, Pandas, Gurobi

## Cấu trúc thư mục

```text
Napoli-Transfer-Optimization/
├── Project_Brief_Napoli_Transfer_Optimization.md   # Hồ sơ phạm vi & giả định dự án
├── Project_Brief_Napoli_Transfer_Optimization.docx # Bản Word để đọc & lưu trữ
├── README.md                                       # Tài liệu hướng dẫn dự án
├── requirements.txt                                # Danh sách thư viện Python
├── .gitignore                                      # Quy tắc loại trừ file khỏi Git
├── data/
│   ├── raw/          # Dữ liệu gốc tải về (KHÔNG chỉnh sửa, KHÔNG commit lên Git)
│   ├── interim/      # Dữ liệu trung gian trong quá trình kiểm chứng & xử lý (KHÔNG commit)
│   └── processed/    # Bảng dữ liệu chuẩn hóa cuối cùng phục vụ mô hình
├── docs/             # Từ điển dữ liệu, báo cáo thiếu hụt dữ liệu, tài liệu phân tích
├── notebooks/        # Notebook khám phá dữ liệu & kiểm thử
└── src/              # Mã nguồn Python theo từng giai đoạn
```

## Thiết lập môi trường Python

Khuyến nghị sử dụng môi trường ảo `.venv` riêng cho dự án (Windows PowerShell):

```powershell
# 1. Tạo môi trường ảo (chỉ cần chạy 1 lần)
python -m venv .venv

# 2. Kích hoạt môi trường ảo
.\.venv\Scripts\Activate.ps1

# 3. Cài đặt thư viện theo requirements.txt
pip install -r requirements.txt
```

## Quy tắc quản lý dữ liệu & Git
- **Không sửa trực tiếp file trong `data/raw/`**: Mọi bước làm sạch và chuẩn hóa phải được thực hiện bằng code Python và xuất ra `data/interim/` hoặc `data/processed/`.
- **Không commit dữ liệu thô, dữ liệu lớn, API key, `.env` hay file license Gurobi (`gurobi.lic`)**: Các tệp này đã được chặn trong `.gitignore`.
- **Phân biệt rõ dữ liệu thực tế, ước tính và giả định**: Mọi nguồn dữ liệu và mức độ tin cậy sẽ được ghi chép tại thư mục `docs/`.

## Lộ trình thực hiện
1. Xác định bài toán, phạm vi và kiểm chứng danh sách sơ bộ 27 cầu thủ tại `01/07/2024`
2. Thu thập dữ liệu & khảo sát schema (`data/raw/`)
3. Làm sạch và chuẩn hóa dữ liệu (`data/processed/`)
4. Xây dựng hệ thống chỉ số đánh giá chuyên môn (`Score`) theo vị trí
5. Mô hình hóa bài toán MILP
6. Lập trình & giải tối ưu bằng Python / Gurobi
7. Thực nghiệm, phân tích độ nhạy và viết báo cáo
