# Từ điển dữ liệu & Thiết kế Schema mục tiêu (Bước 5 – Giai đoạn 2)

Tài liệu này định nghĩa schema thống nhất cho 4 bảng dữ liệu mục tiêu phục vụ toàn bộ dự án **Napoli Transfer Optimization (Summer 2024, mốc `01/07/2024`)**.

## Quy ước chung toàn dự án
- **Khóa định danh cầu thủ thống nhất:** `player_id` (`int64`) — lấy từ khóa chính `player_id` của Transfermarkt (`data/raw/players.csv`). Mọi bảng (`current_squad.csv`, `transfer_targets.csv`, `player_features.csv`) bắt buộc nối với nhau bằng `player_id`.
- **Chuẩn vị trí chính (`position_group`):** Thống nhất theo Transfermarkt `position`:
  - `Goalkeeper` → `GK`
  - `Defender` → `DEF`
  - `Midfield` → `MID`
  - `Attack` → `FW`
- **Đơn vị tiền tệ:** `EUR` (Euro) nguyên (ví dụ `15000000` = 15 triệu EUR), thống nhất cho phí chuyển nhượng, định giá thị trường và quỹ lương hằng năm.
- **Nhãn mức độ tin cậy dữ liệu (`*_data_status`):**
  - `ACTUAL_TM_DATASET`: Dữ liệu thực tế trích trực tiếp từ dataset Transfermarkt `<= 01/07/2024`.
  - `ACTUAL_FBREF` / `ACTUAL_TM_WEB`: Dữ liệu thực tế tra cứu bổ sung từ FBref / Transfermarkt (có ghi ngày truy xuất).
  - `ESTIMATED_CAPOLOGY`: Dữ liệu lương ước tính từ Capology (mức lương cầu thủ không phải báo cáo tài chính kiểm toán công khai).
  - `ASSUMPTION_MODEL`: Giá trị suy dẫn theo quy tắc giả định minh bạch của nhóm (ví dụ proxy giá mua/bán từ định giá thị trường).
  - `MISSING_*`: Chưa có dữ liệu (để `NaN`, không tự điền số giả).

---

## 1. Bảng `data/processed/current_squad.csv` (Tập `I` — 27 cầu thủ hiện tại)

- **Trạng thái hiện tại:** Đã tạo bản nền tảng tại `data/processed/current_squad.csv` bởi `src/build_current_squad.py` (27 dòng, 0 giá trị giả).
- **Khóa chính:** `player_id` (27 giá trị duy nhất).

| Cột | Kiểu | Đơn vị | Nguồn | Mức độ tin cậy | Ý nghĩa & quy tắc |
|---|---|---|---|---|---|
| `player_id` | `int64` | ID | `players.csv` | Thực tế | Khóa chính liên kết toàn hệ thống |
| `player_name` | `str` | — | `players.csv` | Thực tế | Tên chuẩn trên Transfermarkt |
| `brief_name` | `str` | — | Project Brief | Thực tế | Tên ghi trong danh sách sơ bộ 27 cầu thủ |
| `position_group` | `str` | `{GK,DEF,MID,FW}` | `players.csv` | Thực tế | Nhóm vị trí chuẩn Transfermarkt (đã chốt) |
| `tm_position` | `str` | — | `players.csv` | Thực tế | Vị trí gốc Transfermarkt |
| `tm_sub_position` | `str` | — | `players.csv` | Thực tế | Vị trí chi tiết (CB, RB, DM, RW, CF...) |
| `position_note` | `str` | — | Kiểm chứng B4 | Tài liệu hóa | Ghi chú 2 ca lệch Brief (Lindstrøm, Zerbin) |
| `date_of_birth` | `date` | `YYYY-MM-DD` | `players.csv` | Thực tế | Ngày sinh |
| `age_at_20240701` | `float64` | Năm | Tính từ DOB | Thực tế | Tuổi chính xác tại mốc `01/07/2024` |
| `country_of_citizenship` | `str` | — | `players.csv` | Thực tế | Quốc tịch |
| `foot` | `str` | `{left,right,both}` | `players.csv` | Thực tế | Chân thuận |
| `height_in_cm` | `float64` | cm | `players.csv` | Thực tế | Chiều cao |
| `squad_status_20240701` | `str` | — | `transfers.csv` + B4 | Thực tế | Đội một Napoli hay trở về từ cho mượn `30/06/2024` |
| `ownership_verified_20240701` | `bool` | — | Kiểm chứng B4 | Thực tế | Đã xác minh thuộc sở hữu Napoli tại `01/07/2024` |
| `clubs_played_2324` | `str` | — | `appearances.csv` | Thực tế | CLB đã thi đấu mùa 2023–2024 |
| `apps_2324_club` | `int64` | Trận | `appearances.csv` | Thực tế | Số trận cấp CLB mùa 2023–2024 (`<= 01/07/2024`) |
| `minutes_2324_club` | `int64` | Phút | `appearances.csv` | Thực tế | Tổng số phút cấp CLB mùa 2023–2024 (`<= 01/07/2024`) |
| `market_value_eur_20240701` | `float64` | EUR | `player_valuations.csv` | Thực tế / Cần cập nhật (Ambrosino) | Định giá gần nhất `<= 01/07/2024` |
| `market_value_date` | `date` | `YYYY-MM-DD` | `player_valuations.csv` | Thực tế | Ngày cập nhật định giá tương ứng |
| `mv_data_status` | `str` | — | Gắn nhãn | Kiểm soát chất lượng | Trạng thái tin cậy của cột định giá |
| `contract_expiry_at_20240701` | `date` | `YYYY-MM-DD` | Transfermarkt (bổ sung) | Cần bổ sung | Ngày hết hạn HĐ **tại mốc `01/07/2024`** (không lấy HĐ đã gia hạn sau đó) |
| `annual_wage_gross_eur` | `float64` | EUR/năm | Capology (bổ sung) | Ước tính | Lương gộp hằng năm (gross) mùa 2023–24 / đầu hè 2024 |
| `wage_data_status` | `str` | — | Gắn nhãn | Kiểm soát chất lượng | Đánh dấu `ESTIMATED_CAPOLOGY` hoặc `ASSUMPTION_MODEL` |
| `expected_sale_fee_eur` | `float64` | EUR | Quy tắc định giá | Giả định mô hình | Doanh thu dự kiến nếu bán cầu thủ (`s_i = 1`) |
| `sale_fee_data_status` | `str` | — | Gắn nhãn | Kiểm soát chất lượng | Ghi rõ quy tắc ước lượng phí bán |
| `transfermarkt_url` | `str` | URL | `players.csv` | Thực tế | Liên kết hồ sơ gốc để kiểm chứng |

---

## 2. Bảng `data/processed/transfer_targets.csv` (Tập `J` — 30–50 ứng viên mua)

- **Trạng thái hiện tại:** **CHƯA chọn tên** — chờ thống nhất bộ tiêu chí chọn mẫu trong `docs/data_gap_report.md`.
- **Khóa chính:** `player_id` (rời nhau hoàn toàn với `current_squad.csv`: $I \cap J = \emptyset$).

| Cột | Kiểu | Đơn vị | Nguồn | Mức độ tin cậy | Ý nghĩa & quy tắc |
|---|---|---|---|---|---|
| `player_id` | `int64` | ID | `players.csv` | Thực tế | Khóa chính liên kết với `player_features.csv` |
| `player_name` | `str` | — | `players.csv` | Thực tế | Tên cầu thủ |
| `position_group` | `str` | `{GK,DEF,MID,FW}` | `players.csv` | Thực tế | Nhóm vị trí chuẩn Transfermarkt |
| `tm_sub_position` | `str` | — | `players.csv` | Thực tế | Vị trí chi tiết |
| `date_of_birth` | `date` | `YYYY-MM-DD` | `players.csv` | Thực tế | Ngày sinh |
| `age_at_20240701` | `float64` | Năm | Tính từ DOB | Thực tế | Tuổi tại `01/07/2024` |
| `country_of_citizenship` | `str` | — | `players.csv` | Thực tế | Quốc tịch |
| `club_at_20240701_id` | `int64` | ID | `player_valuations.csv` / `transfers.csv` | Thực tế | CLB chủ quản tại `01/07/2024` (khác `6195`) |
| `club_at_20240701_name` | `str` | — | `player_valuations.csv` | Thực tế | Tên CLB chủ quản tại `01/07/2024` |
| `league_2324_code` | `str` | — | `competitions.csv` | Thực tế | Mã giải VĐQG mùa 2023–2024 (`IT1`, `GB1`, `ES1`, `L1`, `FR1`...) |
| `market_value_eur_20240701` | `float64` | EUR | `player_valuations.csv` | Thực tế | Định giá gần nhất `<= 01/07/2024` |
| `market_value_date` | `date` | `YYYY-MM-DD` | `player_valuations.csv` | Thực tế | Ngày định giá tương ứng |
| `contract_expiry_at_20240701` | `date` | `YYYY-MM-DD` | Transfermarkt (bổ sung) | Thực tế / Bổ sung | Thời hạn hợp đồng còn lại tại `01/07/2024` |
| `expected_buy_fee_eur` | `float64` | EUR | Quy tắc định giá | Giả định mô hình | Chi phí mua dự kiến nếu mua cầu thủ (`b_j = 1`) |
| `buy_fee_data_status` | `str` | — | Gắn nhãn | Kiểm soát chất lượng | Ghi rõ quy tắc ước lượng phí mua |
| `current_annual_wage_gross_eur` | `float64` | EUR/năm | Capology (bổ sung) | Ước tính | Lương hiện tại tại CLB cũ mùa 2023–2024 |
| `expected_napoli_wage_gross_eur` | `float64` | EUR/năm | Quy tắc lương | Ước tính / Giả định | Lương dự kiến khi gia nhập Napoli (dùng trong ràng buộc quỹ lương) |
| `wage_data_status` | `str` | — | Gắn nhãn | Kiểm soát chất lượng | Trạng thái dữ liệu lương |
| `selection_rule_tag` | `str` | — | Script chọn mẫu | Tài liệu hóa | Ghi rõ cầu thủ lọt vào tập `J` theo tiêu chí nào |
| `transfermarkt_url` | `str` | URL | `players.csv` | Thực tế | Liên kết hồ sơ gốc |

---

## 3. Bảng `data/processed/player_features.csv` (Thống kê chuyên môn mùa 2023–2024 cho $I \cup J$)

- **Phạm vi thời gian:** Chỉ tính các trận đấu **cấp CLB**, `season == 2023`, `date <= 2024-07-01` (loại bỏ hoàn toàn trận ĐTQG như Euro 2024 / Copa América).
- **Khóa chính:** `player_id` (1 dòng/cầu thủ, phủ đầy đủ $27 + |J|$ cầu thủ).

| Nhóm chỉ số | Cột đề xuất | Kiểu | Đơn vị | Nguồn | Áp dụng chính cho vị trí |
|---|---|---|---|---|---|
| **Định danh & thời lượng** | `player_id`, `player_name`, `position_group`, `squad_pool` (`CURRENT`/`TARGET`) | `int/str` | — | `current_squad` / `transfer_targets` | Tất cả |
| **Cơ bản (có sẵn từ `appearances.csv`)** | `matches_2324`, `minutes_2324`, `goals_2324`, `assists_2324`, `yellow_cards_2324`, `red_cards_2324` | `int64` | Trận/Phút/Số lượng | `appearances.csv` + `games.csv` | Tất cả (trừ Ambrosino bổ sung từ FBref) |
| **Tỷ lệ chuẩn hóa (tính tự động)** | `goals_per90`, `assists_per90`, `ga_per90`, `cards_per90` | `float64` | /90 phút | Tính từ nhóm cơ bản | FW, MID, DEF |
| **Nâng cao tấn công (cần FBref)** | `xg_per90`, `xag_per90`, `npxg_per90`, `shots_on_target_per90`, `sca_per90` | `float64` | /90 phút | FBref (bổ sung) | FW, MID |
| **Nâng cao chuyền bóng & kiểm soát (cần FBref)** | `pass_completion_pct`, `progressive_passes_per90`, `progressive_carries_per90`, `key_passes_per90` | `float64` | % hoặc /90 phút | FBref (bổ sung) | MID, DEF, FW |
| **Nâng cao phòng ngự (cần FBref)** | `tackles_won_per90`, `interceptions_per90`, `blocks_per90`, `clearances_per90`, `aerial_won_pct` | `float64` | % hoặc /90 phút | FBref (bổ sung) | DEF, MID |
| **Nâng cao thủ môn (cần FBref)** | `gk_goals_against_per90`, `gk_save_pct`, `gk_clean_sheet_pct`, `gk_psxg_minus_ga_per90` | `float64` | % hoặc /90 phút | FBref (bổ sung) | GK |
| **Kiểm soát chất lượng** | `fbref_league_2324`, `low_minutes_flag` (`minutes_2324 < 450`), `feature_data_status` | `str/bool` | — | Gắn nhãn | Tất cả |

---

## 4. Bảng `docs/data_sources.csv` (Sổ đăng ký nguồn dữ liệu)

Lưu tập trung toàn bộ nguồn dữ liệu đã dùng hoặc dự kiến dùng với các cột: `source_id`, `source_name`, `url`, `role`, `target_tables`, `fields_provided`, `currency_or_unit`, `retrieved_date`, `data_cutoff_or_season`, `reliability_level`, `missing_data_notes`.
