# Báo cáo thiếu hụt dữ liệu & Đề xuất tiêu chí chọn mục tiêu (Bước 6 – Giai đoạn 2)

- **Ngày lập báo cáo:** `2026-12-06`
- **Phạm vi kiểm tra:** Đối chiếu giữa yêu cầu dữ liệu của bài toán MILP (Project Brief) và dữ liệu thực tế có trong `data/raw/` (`dcaribou/transfermarkt-datasets`).
- **Nguyên tắc:** Tuyệt đối **không tự điền số liệu giả**; phân tách rõ dữ liệu **Thực tế (`ACTUAL`)**, **Ước tính (`ESTIMATED`)** và **Giả định mô hình (`ASSUMPTION`)**.

---

## 1. Phân loại độ phủ dữ liệu theo 3 nhóm

### Nhóm A – Trường ĐÃ CÓ SẴN và tin cậy từ dataset chính (`data/raw/`)

| Trường dữ liệu | Bảng nguồn trong `data/raw/` | Mức độ tin cậy | Độ phủ trên 27 cầu thủ Napoli |
|---|---|---|---|
| `player_id`, `player_name`, `date_of_birth`, `age_at_20240701`, quốc tịch, chân thuận, chiều cao | `players.csv` | `ACTUAL` | **27/27 (100%)** |
| `position_group` (`GK/DEF/MID/FW`), `tm_sub_position` | `players.csv` | `ACTUAL` | **27/27 (100%)** (theo chuẩn Transfermarkt đã chốt) |
| Trạng thái sở hữu & lịch sử cho mượn `<= 01/07/2024` | `transfers.csv` | `ACTUAL` | **26/27** (riêng `G. Ambrosino` xác minh từ nguồn ngoài do đá Serie B) |
| Định giá thị trường `market_value_eur_20240701` (`<= 01/07/2024`) | `player_valuations.csv` | `ACTUAL` | **26/27** có định giá mới ngày `2024-06-05` (riêng `G. Ambrosino` dừng ở `2023-06-12`) |
| Thống kê cơ bản 2023–2024 cấp CLB (`matches`, `minutes`, `goals`, `assists`, `yellow_cards`, `red_cards`) | `appearances.csv` + `games.csv` | `ACTUAL` | **26/27** (riêng `G. Ambrosino` = 0 trong dataset vì giải Serie B không có trong `appearances.csv`) |

---

### Nhóm B – Trường THIẾU trong dataset chính, CẦN NGUỒN BỔ SUNG

| Trường dữ liệu cần bổ sung | Nguồn bổ sung dự kiến | Mức độ tin cậy | Lý do thiếu & ghi chú kỹ thuật |
|---|---|---|---|
| **Chỉ số chuyên môn nâng cao theo vị trí mùa 2023–2024** (GK: Save%, PSxG-GA, Clean Sheet%; DEF: Tackles, Interceptions, Clearances, Aerial%; MID: Progressive Passes/Carries, Pass%, SCA; FW: xG, xAG, npxG, Shots on Target) | **FBref** (`fbref.com`) | `ACTUAL` | `appearances.csv` chỉ có bàn thắng, kiến tạo, phút, thẻ — không đủ để đánh giá công bằng thủ môn (`GK`) và hậu vệ (`DEF`). |
| **Thống kê mùa 2023–2024 cho `Giuseppe Ambrosino` (Serie B – US Catanzaro)** | **FBref** / **Transfermarkt** | `ACTUAL` | Dataset chính không phủ Serie B; thực tế Ambrosino đá 28 trận, 3 bàn ở Serie B mùa 2023–2024. |
| **Định giá tháng 6/2024 cho `Giuseppe Ambrosino`** | **Transfermarkt Web** | `ACTUAL` | `player_valuations.csv` dừng ở `2023-06-12` (1.8M EUR). |
| **Ngày hết hạn hợp đồng tại đúng mốc `01/07/2024`** (`contract_expiry_at_20240701`) | **Transfermarkt Web** / hồ sơ hợp đồng | `ACTUAL` | `players.csv` hiện chỉ chứa hạn hợp đồng năm 2025–2026 (đã bị ghi đè bởi các lần gia hạn sau `01/07/2024`, ví dụ Alex Meret & Nikita Contini). |
| **Mức lương hằng năm** (`annual_wage_gross_eur`) cho 27 cầu thủ hiện tại và 30–50 ứng viên mua | **Capology** (`capology.com`) (đối chiếu thêm Footy Cap nếu cần) | `ESTIMATED` | Toàn bộ dataset Transfermarkt không có dữ liệu lương. Capology cung cấp số liệu lương gross/net ước tính đầy đủ cho Top 5 giải châu Âu; các cầu thủ Serie B/trẻ (như Ambrosino) có thể thiếu hoặc gắn nhãn unverified. |

---

### Nhóm C – Trường KHÔNG CÓ dữ liệu công khai đáng tin cậy

1. **Giá mua thực tế (`expected_buy_fee_eur`) và giá bán thực tế (`expected_sale_fee_eur`) tại thời điểm ra quyết định `01/07/2024`:**
   - Trong thực tế, tại ngày `01/07/2024` chưa có hợp đồng mua/bán nào được chốt; mức giá thương lượng phụ thuộc vào đàm phán giữa hai CLB, thời hạn hợp đồng còn lại và nhu cầu thị trường.
   - **Cấm** lấy phí chuyển nhượng thực tế phát sinh trong tháng 7–8/2024 để đưa vào bài toán ra quyết định ngày `01/07/2024` (rò rỉ dữ liệu tương lai).
2. **Mức lương mới mà ứng viên mua sẽ yêu cầu khi ký với SSC Napoli (`expected_napoli_wage_gross_eur`):**
   - Không có dữ liệu công khai trước khi đàm phán; thông thường cầu thủ chuyển sang CLB lớn hơn sẽ yêu cầu tăng lương nhẹ hoặc giữ tương đương mặt bằng CLB mới.
3. **Các khoản chi phí ẩn của chuyển nhượng:**
   - Phí lót tay đại lý (agent fees), phí ký hợp đồng (signing bonus), thưởng theo thành tích (performance bonuses), điều khoản giải phóng hợp đồng không công bố công khai.
4. **Hiệu suất ổn định của cầu thủ có quá ít phút thi đấu (`Nikita Contini`: 16 phút / 1 trận mùa 2023–2024):**
   - Không thể suy diễn năng lực thực từ mẫu 16 phút theo tỷ lệ `per 90 minutes` vì phương sai quá lớn.

---

## 2. Đề xuất phương án xử lý dữ liệu thiếu (Chờ phê duyệt — CHƯA tự điền số giả)

1. **Quy ước quỹ lương 75 triệu EUR/năm → đề xuất dùng `Gross` (trước thuế, EUR/năm):**
   - *Lý do:* Lương gộp (`Gross`) là chi phí thực tế mà câu lạc bộ phải chi trả trong ngân sách lương hằng năm, đồng thời đồng bộ trực tiếp với định dạng chuẩn trên Capology cho cả 5 giải VĐQG hàng đầu châu Âu (tránh rắc rối quy đổi thuế suất khác nhau giữa Ý, Anh, Tây Ban Nha, Đức, Pháp).
2. **Quy tắc ước lượng giá mua & giá bán tại `01/07/2024` (gắn nhãn `ASSUMPTION_MODEL`):**
   - *Mức cơ sở (Baseline):* Dựa trực tiếp trên `market_value_eur_20240701` (Transfermarkt `<= 01/07/2024`):
     - `expected_buy_fee_eur = alpha_buy × market_value_eur_20240701` (đề xuất Baseline `alpha_buy = 1.00` hoặc `1.15` để phản ánh chi phí thương lượng khi đi mua).
     - `expected_sale_fee_eur = alpha_sale × market_value_eur_20240701` (đề xuất Baseline `alpha_sale = 0.90` hoặc `1.00` để phản ánh rủi ro bán cầu thủ).
   - Ở Giai đoạn 7, ta sẽ chạy **phân tích độ nhạy (Sensitivity Analysis)** với nhiều cặp `(alpha_buy, alpha_sale)` khác nhau để kiểm tra tính bền vững của chiến lược chuyển nhượng.
3. **Quy tắc ước lượng lương dự kiến cho ứng viên mua (`expected_napoli_wage_gross_eur`):**
   - *Đề xuất Baseline:* Lấy `current_annual_wage_gross_eur` từ Capology mùa 2023–2024 (hoặc nhân hệ số `1.10` cho trường hợp tăng lương khi chuyển CLB), ghi rõ nhãn `ESTIMATED_CAPOLOGY` / `ASSUMPTION_MODEL`.
   - Nếu một số ít cầu thủ trẻ/Serie B (như `Giuseppe Ambrosino`) thiếu trên Capology: dùng trung vị nhóm cầu thủ dự bị/trẻ có định giá tương đương cùng CLB/giải đấu và gắn nhãn `ASSUMPTION_MODEL` minh bạch.
4. **Quy tắc cho cầu thủ ít phút thi đấu (`Nikita Contini`, 16 phút) và cầu thủ Serie B (`Giuseppe Ambrosino`):**
   - Đánh dấu cờ `low_minutes_flag = True` với cầu thủ `< 450` phút; ở Giai đoạn 4 (xây dựng `Score`), áp dụng co giãn về phân vị thấp/trung bình vị trí (hoặc trọng số theo độ tin cậy số phút) thay vì lấy trực tiếp chỉ số `per 90`.
   - Với `Giuseppe Ambrosino`, bổ sung thống kê Serie B 2023–2024 từ FBref và áp dụng hệ số điều chỉnh chất lượng giải đấu nếu nhóm đồng ý ở Giai đoạn 4.

---

## 3. Đề xuất bộ tiêu chí chọn 30–50 mục tiêu chuyển nhượng (`transfer_targets.csv`)

> **Lưu ý:** Chưa chọn bất kỳ tên cầu thủ nào cho đến khi bạn phê duyệt bộ tiêu chí dưới đây.

Từ khảo sát thực tế (`src/build_current_squad.py`), trong dataset hiện có **6,944** cầu thủ ngoài SSC Napoli có ra sân cấp CLB mùa 2023–2024 và có định giá `<= 01/07/2024`. Sau khi lọc cơ bản (`phút >= 900`, `định giá 5M–50M EUR`, `tuổi 19–30`), số lượng ứng viên đạt chuẩn là:
- **Toàn bộ giải trong dataset:** `1,172` cầu thủ (`GK: 60, DEF: 414, MID: 364, FW: 334`)
- **Top 8 giải châu Âu (Top 5 + Bồ Đào Nha, Hà Lan, Bỉ):** `1,029` cầu thủ (`GK: 54, DEF: 372, MID: 325, FW: 278`)
- **Top 5 giải châu Âu (Serie A, Premier League, La Liga, Bundesliga, Ligue 1):** `859` cầu thủ (`GK: 45, DEF: 321, MID: 266, FW: 227`)
- **Riêng Serie A (`IT1`):** `161` cầu thủ (`GK: 8, DEF: 53, MID: 58, FW: 42`)

### Bộ tiêu chí 2 tầng đề xuất (44 ứng viên — nằm gọn trong khung 30–50)

**Tầng 1 – Điều kiện lọc bắt buộc (tất cả tính tại `<= 01/07/2024`, không rò rỉ tương lai):**
1. **Không thuộc SSC Napoli** (`club_id != 6195` tại `01/07/2024`).
2. **Phạm vi giải đấu:** Thi đấu tại **Top 5 giải VĐQG châu Âu** (`IT1`, `GB1`, `ES1`, `L1`, `FR1`) mùa 2023–2024.
   - *Lý do kỹ thuật quan trọng:* 100% cầu thủ Top 5 giải châu Âu có đầy đủ thống kê nâng cao trên **FBref** và dữ liệu lương trên **Capology**, đảm bảo bảng dữ liệu cuối cùng sạch và so sánh công bằng với đội hình Serie A của Napoli.
3. **Độ tin cậy thi đấu:** `minutes_2324 >= 900` phút (≥ 10 trận trọn vẹn mùa 2023–2024).
4. **Khung giá trị thị trường tại `<= 01/07/2024`:** Từ **`5,000,000 EUR` đến `50,000,000 EUR`** (phù hợp khả năng chi trả của ngân sách chuyển nhượng 120M EUR).
5. **Khung độ tuổi tại `01/07/2024`:** Từ **`19` đến `30` tuổi** (ưu tiên độ tuổi đóng góp ổn định, tránh cầu thủ quá lớn tuổi hoặc quá non).

**Tầng 2 – Phân bổ số lượng theo tuyến & quy tắc chọn khách quan (Tổng: 44 ứng viên):**

| Tuyến (`position_group`) | Số lượng ứng viên đề xuất | Cơ cấu phân tầng giá (`5–15M` / `15–30M` / `30–50M EUR`) | Tỷ trọng Serie A vs Top 4 giải còn lại |
|---|---:|---|---|
| `GK` | **4** | 2 / 2 / 0 | 2 Serie A + 2 Top 4 còn lại |
| `DEF` | **14** | 5 / 5 / 4 | ~50% Serie A + ~50% Top 4 còn lại |
| `MID` | **14** | 5 / 5 / 4 | ~50% Serie A + ~50% Top 4 còn lại |
| `FW` | **12** | 4 / 4 / 4 | ~50% Serie A + ~50% Top 4 còn lại |
| **Tổng cộng** | **44** | **16 / 16 / 12** | **Cân bằng giữa thích nghi Serie A & mở rộng châu Âu** |

- **Cách xếp hạng để lấy đúng hạn mức từng ô (không chọn cảm tính và không nhìn trước kết quả hè 2024):**
  - Trong từng ô `(vị trí × phân tầng giá × nhóm giải)`, chọn theo tiêu chí khách quan tính hoàn toàn từ dữ liệu `<= 01/07/2024` (ví dụ ưu tiên cầu thủ có thời lượng thi đấu ổn định `minutes_2324` cao, đóng góp trực tiếp bàn thắng/kiến tạo phù hợp vị trí, và đảm bảo đủ đa dạng vai trò `sub_position` như CB/LB/RB, DM/CM/AM, CF/LW/RW).
  - *Lợi ích cho bài toán MILP:* Việc phân bổ đều cả 3 tầng giá (`5–15M`, `15–30M`, `30–50M`) giúp mô hình MILP có đầy đủ tổ hợp đánh đổi giữa **"giá trị/chi phí cao"** và **"chất lượng đỉnh cao"** dưới hai ràng buộc ngân sách 120M EUR & quỹ lương 75M EUR/năm.

---

## 4. Quyết định đã chốt (đóng khung Giai đoạn 2 nền tảng)
1. **Bộ tiêu chí chọn 44 ứng viên mua (`transfer_targets.csv`):** Đã phê duyệt, rà soát và chạy bởi `src/select_transfer_targets.py` (100% dữ liệu `<= 01/07/2024`):
   - `4 GK / 14 DEF / 14 MID / 12 FW`, Top 5 giải châu Âu, `league_minutes_2324 >= 900`, `5M–50M EUR` (định giá năm 2024), tuổi `19–30`.
   - Loại cầu thủ vừa hoàn tất mua đứt / ký hợp đồng mới trong `01/05/2024 – 01/07/2024` (giữ cầu thủ hết hạn mượn trả về ngày `30/06/2024`) và loại cầu thủ chấn thương ACL đã xác nhận trước mốc (`Giorgio Scalvini`, `02/06/2024`).
   - Xếp hạng sơ bộ bằng tỷ lệ số phút giải VĐQG, giới hạn tối đa `2` cầu thủ/CLB (`MAX_PER_CLUB = 2`), cân bằng vị trí chi tiết (`DEF: 5 CB / 5 LB / 4 RB`; `MID: 5 DM / 5 CM / 4 AM`; `FW: 4 CF / 4 LW / 4 RW`) và độ tuổi trẻ (`21/44` cầu thủ `<= 24` tuổi, tuổi TB `24.85`).
2. **Đơn vị quỹ lương tối đa 75 triệu EUR/năm:** Chốt dùng **Gross (lương gộp trước thuế, EUR/năm)** để đồng bộ với Capology.
3. **Quy tắc phí mua/bán cơ sở tại `01/07/2024`:** Chốt mức Baseline `expected_buy_fee_eur = 1.0 × MV` và `expected_sale_fee_eur = 1.0 × MV` (gắn nhãn `ASSUMPTION_MODEL_1.0x_MV`); các biên thương lượng (`0.90x–1.15x`) sẽ được kiểm định trong **Phân tích độ nhạy (Giai đoạn 7)**.
