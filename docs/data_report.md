# Báo cáo Dữ liệu Tổng hợp (Giai đoạn 1 – 3)

---

# Báo cáo Bước 4 – Quy tắc lấy mẫu & Kiểm chứng 27 cầu thủ SSC Napoli tại `01/07/2024`

- **Mốc thời gian ra quyết định (Cutoff Date):** `2024-07-01`
- **Câu lạc bộ:** SSC Napoli (`club_id = 6195` trong `data/raw/clubs.csv`)
- **Script kiểm chứng:** `src/verify_napoli_squad_20240701.py`
- **Dữ liệu kiểm chứng trung gian:** `data/interim/napoli_brief27_verification.csv`, `data/interim/napoli_other_related_20240701.csv`, `data/interim/napoli_summer24_arrivals_after_cutoff.csv`
- **Ngày thực hiện kiểm chứng:** `2026-12-06`

---

## 1. Tách bạch khái niệm & Quy tắc lấy mẫu (Sampling Rules)

Để đảm bảo minh bạch giữa thực tế pháp lý và phạm vi mô hình toán, dự án tách rõ hai tập hợp tại ngày `01/07/2024`:

1. **Tập “Thuộc quyền quản lý của CLB tại `01/07/2024`”:**
   - Tất cả cầu thủ còn hiệu lực hợp đồng với SSC Napoli tại ngày `01/07/2024`, bao gồm cả cầu thủ đội một, cầu thủ vừa hết hạn cho mượn trở về ngày `30/06/2024`, và cầu thủ trẻ (U19/Primavera) hoặc đang cho mượn ở các giải hạng dưới (Serie C).
2. **Tập “Đưa vào tập cầu thủ hiện tại của mô hình (`I`)” — 27 cầu thủ:**
   - Là tập con của nhóm (1), gồm các cầu thủ **thuộc quyền sở hữu hợp đồng của SSC Napoli tại `01/07/2024`** VÀ **nằm trong phạm vi nhân sự đội một / ứng viên đội một mùa 2024–2025** theo danh sách đã thống nhất trong `Project_Brief_Napoli_Transfer_Optimization.md`:
     - **20 cầu thủ** đội một mùa 2023–2024 còn hợp đồng sau `30/06/2024`.
     - **7 cầu thủ** trở về từ hợp đồng cho mượn kết thúc ngày `30/06/2024` (6 người từ Serie A, 1 người từ Serie B).
   - **Tiêu chí loại trừ (Exclusion Rules — đã xác minh khớp 100% với danh sách Brief):**
     - Loại cầu thủ hết hạn hợp đồng vào `30/06/2024`: Piotr Zieliński (sang Inter `01/07/2024`), Diego Demme (hết hạn `30/06/2024`, ký Hertha BSC `06/07/2024`), Hubert Idasiak (hết hạn `30/06/2024`, ký ŁKS Łódź `20/07/2024`).
     - Loại cầu thủ Napoli mượn trong mùa 2023–2024 đã trở về CLB chủ quản vào `30/06/2024`: Pierluigi Gollini (về Atalanta), Hamed Junior Traorè (về Bournemouth), Leander Dendoncker (về Aston Villa).
     - Loại cầu thủ đã bán trước `01/07/2024`: Eljif Elmas (sang RB Leipzig `01/01/2024`).
     - Loại cầu thủ trẻ U19 / cho mượn Serie C ngoài phạm vi đội một (ví dụ trong dataset: Coli Saco, Francesco Mezzoni, Gennaro Iaccarino, Luigi D'Avino, Lorenzo Russo).
     - Loại toàn bộ **tân binh gia nhập sau `01/07/2024`** (chống rò rỉ dữ liệu): Leonardo Spinazzola (`10/07`), Rafa Marín (`10/07`), Alessandro Buongiorno (`13/07`), David Neres (`21/08`), Romelu Lukaku (`29/08`), Scott McTominay (`30/08`), Billy Gilmour (`30/08`).

---

## 2. Kết quả kiểm chứng chi tiết 27 cầu thủ sơ bộ tại `01/07/2024`

Toàn bộ **27/27 cầu thủ** trong Project Brief đều khớp duy nhất 1–1 với `player_id` trong `players.csv` và được xác nhận thuộc quyền sở hữu của SSC Napoli tại ngày `01/07/2024`.

| STT | Cầu thủ (Brief) | `player_id` | Vị trí (Brief) | Vị trí (Transfermarkt) | Trạng thái tại `01/07/2024` | Định giá `<= 01/07/2024` (EUR) | Ngày định giá | Phút 23–24 (dataset) | Nguồn xác minh |
|---:|---|---:|---|---|---|---:|---|---:|---|
| 1 | Alex Meret | `240414` | GK | GK (Goalkeeper) | Đội một Napoli | 12,000,000 | 2024-06-05 | 3,494 | Dataset + báo chí (HĐ tới 2025 tại 07/2024) |
| 2 | Nikita Contini | `250683` | GK | GK (Goalkeeper) | Đội một Napoli (dự bị số 3) | 400,000 | 2024-06-05 | 16 | Dataset + nguồn ngoài |
| 3 | Elia Caprile | `421873` | GK | GK (Goalkeeper) | Trở về từ cho mượn (FC Empoli, 30/06/2024) | 6,000,000 | 2024-06-05 | 2,160 | Dataset (`transfers.csv`) |
| 4 | Giovanni Di Lorenzo | `169880` | DEF | DEF (Right-Back) | Đội một Napoli | 15,000,000 | 2024-06-05 | 4,171 | Dataset |
| 5 | Amir Rrahmani | `257732` | DEF | DEF (Centre-Back) | Đội một Napoli | 15,000,000 | 2024-06-05 | 3,335 | Dataset |
| 6 | Leo Østigård | `367284` | DEF | DEF (Centre-Back) | Đội một Napoli *(bán sang Rennes 30/07 — sau mốc)* | 8,000,000 | 2024-06-05 | 1,947 | Dataset |
| 7 | Natan | `735568` | DEF | DEF (Centre-Back) | Đội một Napoli *(cho Betis mượn 15/08 — sau mốc)* | 12,000,000 | 2024-06-05 | 1,496 | Dataset |
| 8 | Juan Jesus | `121985` | DEF | DEF (Centre-Back) | Đội một Napoli | 2,500,000 | 2024-06-05 | 2,729 | Dataset |
| 9 | Mário Rui | `87884` | DEF | DEF (Left-Back) | Đội một Napoli | 3,500,000 | 2024-06-05 | 1,563 | Dataset |
| 10 | Mathías Olivera | `376514` | DEF | DEF (Left-Back) | Đội một Napoli | 15,000,000 | 2024-06-05 | 1,898 | Dataset |
| 11 | Pasquale Mazzocchi | `250153` | DEF | DEF (Right-Back) | Đội một Napoli (mua 05/01/2024) | 3,000,000 | 2024-06-05 | 1,872 | Dataset |
| 12 | Alessandro Zanoli | `397225` | DEF | DEF (Right-Back) | Trở về từ cho mượn (Salernitana, 30/06/2024) | 5,000,000 | 2024-06-05 | 1,062 | Dataset |
| 13 | Stanislav Lobotka | `192735` | MID | MID (Defensive Midfield) | Đội một Napoli | 28,000,000 | 2024-06-05 | 4,191 | Dataset |
| 14 | André-Frank Zambo Anguissa | `354361` | MID | MID (Central Midfield) | Đội một Napoli | 27,000,000 | 2024-06-05 | 3,421 | Dataset |
| 15 | Jens Cajuste | `468066` | MID | MID (Defensive Midfield) | Đội một Napoli *(cho Ipswich mượn 19/08 — sau mốc)* | 10,000,000 | 2024-06-05 | 1,408 | Dataset |
| 16 | Jesper Lindstrøm | `513245` | **MID** | **FW (Right Winger)** | Đội một Napoli *(cho Everton mượn 26/07 — sau mốc)* | 22,000,000 | 2024-06-05 | 759 | Dataset — **LỆCH VỊ TRÍ** |
| 17 | Gianluca Gaetano | `358008` | MID | MID (Defensive Midfield) | Trở về từ cho mượn (Cagliari, 30/06/2024) | 6,000,000 | 2024-06-05 | 1,048 | Dataset |
| 18 | Michael Folorunsho | `377042` | MID | MID (Central Midfield) | Trở về từ cho mượn (Hellas Verona, 30/06/2024) | 8,500,000 | 2024-06-05 | 2,794 | Dataset |
| 19 | Victor Osimhen | `401923` | FW | FW (Centre-Forward) | Đội một Napoli *(cho Galatasaray mượn 04/09 — sau mốc)* | 100,000,000 | 2024-06-05 | 2,476 | Dataset |
| 20 | Khvicha Kvaratskhelia | `502670` | FW | FW (Left Winger) | Đội một Napoli | 80,000,000 | 2024-06-05 | 3,594 | Dataset |
| 21 | Matteo Politano | `165895` | FW | FW (Right Winger) | Đội một Napoli | 13,000,000 | 2024-06-05 | 3,126 | Dataset |
| 22 | Giacomo Raspadori | `405885` | FW | FW (Second Striker) | Đội một Napoli | 25,000,000 | 2024-06-05 | 1,900 | Dataset |
| 23 | Giovanni Simeone | `282388` | FW | FW (Centre-Forward) | Đội một Napoli | 10,000,000 | 2024-06-05 | 1,093 | Dataset |
| 24 | Cyril Ngonge | `358032` | FW | FW (Right Winger) | Đội một Napoli (mua 19/01/2024) | 12,000,000 | 2024-06-05 | 1,841 | Dataset |
| 25 | Alessio Zerbin | `433584` | **FW** | **MID (Right Midfield)** | Trở về từ cho mượn (AC Monza, 30/06/2024) | 4,000,000 | 2024-06-05 | 897 | Dataset — **LỆCH VỊ TRÍ** |
| 26 | Walid Cheddira | `521407` | FW | FW (Centre-Forward) | Trở về từ cho mượn (Frosinone, 30/06/2024) | 6,000,000 | 2024-06-05 | 2,322 | Dataset |
| 27 | Giuseppe Ambrosino | `707295` | FW | FW (Centre-Forward) | Trở về từ cho mượn (Catanzaro – Serie B, 30/06/2024) | 1,800,000 *(cũ)* | **2023-06-12** | **0** *(thiếu Serie B)* | Nguồn ngoài (Wikipedia/TM) — **THIẾU DỮ LIỆU TRONG DATASET CHÍNH** |

---

## 3. Các mâu thuẫn & điểm rủi ro dữ liệu phát hiện cần quyết định

### 3.1. Lệch nhóm vị trí chính ở 2 cầu thủ (Project Brief vs Transfermarkt)
- **Jesper Lindstrøm (`513245`):** Project Brief xếp `MID`; Transfermarkt xếp `Attack / Right Winger` (`FW`).
- **Alessio Zerbin (`433584`):** Project Brief xếp `FW`; Transfermarkt xếp `Midfield / Right Midfield` (`MID`).
- *Nhận xét:* Do 2 cầu thủ đổi chéo nhau giữa `MID` và `FW`, tổng số lượng mỗi tuyến (`GK=3, DEF=9, MID=6, FW=9`) **không thay đổi** dù chọn quy ước nào. Tuy nhiên, cần thống nhất 1 chuẩn duy nhất để đồng bộ với tập ứng viên mua (`transfer_targets.csv`) khi chuẩn hóa `position` và tính `Score` theo vị trí.
  - **Khuyến nghị kỹ thuật:** Nếu dùng Transfermarkt làm nguồn chuẩn vị trí cho cả 30–50 ứng viên mua, nên cân nhắc dùng chuẩn `position` của Transfermarkt cho nhất quán — hoặc giữ đúng Project Brief và ghi chú ngoại lệ rõ ràng cho 2 cầu thủ này. *(Chờ người dùng quyết định, chưa tự ý sửa.)*

### 3.2. Khoảng trống dữ liệu của `Giuseppe Ambrosino (707295)` trong dataset chính
- Tại ngày `01/07/2024`, Ambrosino đúng là cầu thủ thuộc biên chế SSC Napoli vừa hết hạn cho mượn tại **Catanzaro (Serie B)** ngày `30/06/2024` (sau đó ngày `24/07/2024` mới tiếp tục sang Frosinone theo dạng cho mượn).
- Tuy nhiên, vì `appearances.csv` và `transfers.csv` chỉ phủ các giải VĐQG hàng đầu (không phủ Serie B), Ambrosino có:
  - `0` trận / `0` phút trong `appearances.csv` mùa 2023–2024 (thực tế ngoài đời đá 28 trận, ghi 3 bàn tại Serie B cho Catanzaro).
  - Không có bản ghi trong `transfers.csv`.
  - Bản ghi định giá gần nhất `<= 2024-07-01` trong `player_valuations.csv` bị cũ hơn 1 năm (`2023-06-12`, 1.8M EUR).
- **Hướng xử lý đề xuất (chờ xác nhận):** Giữ nguyên Ambrosino trong danh sách 27 cầu thủ (đúng nguyên tắc không tự ý xóa), đồng thời bổ sung thống kê mùa 2023–2024 và định giá tháng 6/2024 của Ambrosino từ **FBref / Transfermarkt** (ghi rõ nguồn bổ sung trong `data_sources.csv`).

### 3.3. Trường hợp ít phút thi đấu (`Nikita Contini`)
- `Nikita Contini (250683)` là thủ môn dự bị số 3, chỉ thi đấu **1 trận (16 phút)** trong mùa 2023–2024. Cần lưu ý ở Giai đoạn 4 (tính `Score`) để tránh sai lệch khi tính chỉ số theo tỷ lệ `per 90 minutes`.

---

## 4. Quyết định đã chốt của nhóm (sau khi rà soát Bước 4)
1. **Chuẩn vị trí chính:** Thống nhất dùng chuẩn vị trí của **Transfermarkt** (`Goalkeeper → GK`, `Defender → DEF`, `Midfield → MID`, `Attack → FW`) cho cả 27 cầu thủ hiện tại và 30–50 ứng viên mua. Theo đó: `Jesper Lindstrøm` được xếp nhóm `FW`, `Alessio Zerbin` được xếp nhóm `MID` (tổng cơ cấu vẫn giữ `GK=3, DEF=9, MID=6, FW=9`).
2. **Trường hợp `Giuseppe Ambrosino (707295)`:** Giữ trong tập 27 cầu thủ hiện tại và bổ sung thống kê mùa 2023–2024 (Serie B – US Catanzaro) cùng định giá gần `01/07/2024` từ nguồn bổ sung (FBref / Transfermarkt), ghi rõ nguồn trong `docs/data_sources.csv`.

---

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

---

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

---

# Báo cáo Giai đoạn 3 – Làm sạch & Kiểm định chất lượng dữ liệu

- **Script tái lập:** `src/clean_and_validate_data.py`
- **Bảng sạch đầu ra:** `data/processed/players_master_clean.csv` (`71` dòng × `62` cột)
- **Nguyên tắc:** Không điền số liệu giả; mọi ngoại lệ và điểm khuyết thực tế đều được giữ nguyên giá trị `NaN` (hoặc số gốc) kèm cờ kiểm soát chất lượng minh bạch.

## 1. Các thao tác làm sạch & chuẩn hóa đã thực hiện

1. **Chuẩn hóa định danh CLB:** Chuẩn hóa tên CLB tại `01/07/2024` theo bảng gốc `data/raw/clubs.csv` (sửa triệt để biến thể `club_id = 506`: thống nhất `Juventus` → `Juventus FC`).
2. **Loại bỏ cột rỗng 100% khỏi bảng mô hình hóa:** Loại bỏ `sca_per90` (không có trong release `worldfootballR_data`) và `contract_expiry_at_20240701` (không dùng trong ràng buộc MILP và tránh rò rỉ dữ liệu hợp đồng năm 2026).
3. **Chuẩn hóa đơn vị tiền tệ & kiểu dữ liệu:** Giữ nguyên giá trị `EUR` gốc và bổ sung đơn vị `triệu EUR` (`market_value_m_eur`, `transfer_fee_m_eur`, `annual_wage_m_eur`) phục vụ đọc trực quan và ổn định số học khi đưa vào Gurobi ở Giai đoạn 6.
4. **Bổ sung biến hỗ trợ chấm điểm & ràng buộc:**
   - `minutes_reliability_weight = min(1.0, minutes_2324 / 900.0)` để Giai đoạn 4 co giãn công bằng các ca ít phút thi đấu (như `Nikita Contini` — 16 phút, tránh bẫy `GA/90 = 0.000`).
   - `is_u24 = (age_at_20240701 <= 24.0)` (tổng cộng `26` cầu thủ `<= 24` tuổi: `5` trong CURRENT, `21` trong TARGET) sẵn sàng nếu bật ràng buộc cầu thủ trẻ ở Giai đoạn 5.
   - `data_quality_flag` gắn nhãn tường minh mọi bản ghi có lưu ý đặc biệt.

## 2. Kết quả 12 kiểm định tự động (12/12 PASS)

| Mã kiểm định | Trạng thái | Chi tiết |
|---|---|---|
| `CHK_01_Total_Rows` | **PASS** | 71 dòng (kỳ vọng 71 = 27 + 44) |
| `CHK_02_Pool_Split` | **PASS** | CURRENT=27, TARGET=44 |
| `CHK_03_Unique_PK_Disjoint` | **PASS** | 71 player_id duy nhất, giao nhau I∩J = 0 |
| `CHK_04_Valid_Positions` | **PASS** | Các nhóm vị trí: ['DEF', 'FW', 'GK', 'MID'] |
| `CHK_05_No_Post_Cutoff_Valuation` | **PASS** | Ngày định giá max = 2024-06-07 (<= 2024-07-01) |
| `CHK_06_Positive_Financials` | **PASS** | 100% MV, phí chuyển nhượng và lương Gross > 0, không NaN |
| `CHK_07_Club_Name_Canonical` | **PASS** | Số club_id bị trùng nhiều tên biến thể: trước=1, sau=0 |
| `CHK_08_Target_Not_Napoli` | **PASS** | 100% ứng viên mua có club_id != 6195 tại 01/07/2024 |
| `CHK_09_Age_Range_Plausible` | **PASS** | Tuổi từ 19.98 đến 33.10 |
| `CHK_10_Percentage_Bounds` | **PASS** | Tất cả cột tỷ lệ % nằm trong [0, 100] |
| `CHK_11_Outfield_FBref_Coverage` | **PASS** | 63/63 cầu thủ outfield Top 5 có đủ 13 chỉ số FBref nâng cao |
| `CHK_12_Napoli_Payroll_Consistent` | **PASS** | Tổng lương Gross hiện tại Napoli = 69.24M EUR/năm |

## 3. Danh sách các bản ghi có cờ lưu ý chất lượng (không điền số giả)

| `player_id` | Cầu thủ | Tập | Tuyến | Phút 23–24 | Trọng số phút | Lương (M EUR) | MV (M EUR) | Cờ chất lượng (`data_quality_flag`) |
|---:|---|---|---|---:|---:|---:|---:|---|
| `250683` | Nikita Contini | CURRENT | GK | 16 | 0.018 | 0.560 | 0.40 | `LOW_MINUTES_LT450` |
| `707295` | Giuseppe Ambrosino | CURRENT | FW | 1,261 | 1.000 | 0.280 | 1.80 | `SERIE_B_BASE_ONLY; UNVERIFIED_WAGE; STALE_MV_2023` |
| `328480` | Pepelu | TARGET | MID | 3,495 | 1.000 | 1.670 | 22.00 | `UNVERIFIED_WAGE` |
| `876298` | Matteo Prati | TARGET | MID | 1,973 | 1.000 | 0.440 | 10.00 | `UNVERIFIED_WAGE` |
| `538964` | Thijs Dallinga | TARGET | FW | 3,263 | 1.000 | 0.120 | 18.00 | `UNVERIFIED_LOW_WAGE_OUTLIER` |

## 4. Tóm tắt độ phủ giá trị còn `NaN` trong `players_master_clean.csv`

- **Các cột cốt lõi tài chính & định danh (100% đầy đủ, 0 `NaN`):** `player_id`, `player_name`, `squad_pool`, `position_group`, `age_at_20240701`, `market_value_m_eur`, `transfer_fee_m_eur`, `annual_wage_m_eur`, `matches_2324`, `minutes_2324`, `goals_2324`, `assists_2324`.
- **Các giá trị `NaN` hợp lệ theo bản chất vị trí/nguồn (giữ nguyên, không bịa):**
  - `gk_*` (`64` dòng `NaN`): các cầu thủ không phải thủ môn (`DEF/MID/FW`), cộng thêm `Nikita Contini` (16 phút, `0` cú sút trúng đích nên `gk_save_pct` và `gk_clean_sheet_pct` là `NaN`).
  - `13` chỉ số Opta outfield & `cards_per90` (`1` dòng `NaN`): duy nhất `Giuseppe Ambrosino` (mùa 2023–2024 đá Serie B tại US Catanzaro, đã có thống kê cơ bản `28` trận / `1,261` phút / `3` bàn / `2` kiến tạo; sẽ chấm điểm bằng cơ chế fallback minh bạch ở Giai đoạn 4).
  - `aerial_won_pct` (`2` dòng `NaN`): `Giuseppe Ambrosino` (Serie B) và `Nikita Contini` (GK 17 phút, `0` pha không chiến — nhóm `GK` không dùng chỉ số này).

---

# Báo cáo khảo sát Schema thực tế (Bước 3 – Giai đoạn 2)

Tài liệu này được sinh tự động bởi `src/inspect_raw_schema.py` từ các tệp CSV gốc trong `data/raw/` (nguồn: `dcaribou/transfermarkt-datasets` / Kaggle Player Scores, không chỉnh sửa dữ liệu gốc).

## 1. Tổng quan các bảng trong `data/raw/`

| Bảng | Vai trò | Số dòng | Số cột | Dung lượng RAM (MB) |
|---|---|---:|---:|---:|
| `players.csv` | Bảng cốt lõi — Thông tin định danh, vị trí, ngày sinh và thuộc tính cầu thủ | 50,149 | 26 | 57.2 |
| `appearances.csv` | Bảng cốt lõi — Thống kê ra sân từng trận của cầu thủ (phút, bàn, kiến tạo, thẻ) | 1,894,350 | 13 | 562.6 |
| `player_valuations.csv` | Bảng cốt lõi — Lịch sử định giá thị trường (EUR) của cầu thủ theo từng mốc ngày | 656,301 | 6 | 123.4 |
| `transfers.csv` | Bảng cốt lõi — Lịch sử chuyển nhượng và cho mượn cầu thủ giữa các CLB | 175,165 | 10 | 57.1 |
| `clubs.csv` | Bảng cốt lõi — Danh mục câu lạc bộ và thông tin tổng quan CLB | 796 | 17 | 0.5 |
| `games.csv` | Bảng bổ trợ — Thông tin trận đấu kèm cột mùa giải (season) để lọc chính xác 2023–2024 | 88,958 | 23 | 85.1 |
| `competitions.csv` | Bảng bổ trợ — Danh mục giải đấu (Serie A, Champions League, Coppa Italia...) | 65 | 11 | 0.0 |

## 2. Chi tiết Schema từng bảng

### 2.1. Bảng `players.csv`
- **Ý nghĩa:** Bảng cốt lõi — Thông tin định danh, vị trí, ngày sinh và thuộc tính cầu thủ
- **Kích thước:** `50,149` dòng × `26` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(player_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột ngày `date_of_birth`: từ `1968-07-31` đến `2011-02-23` (hợp lệ: 50,100/50,149)
  - Cột ngày `contract_expiration_date`: từ `2000-05-31` đến `2035-06-30` (hợp lệ: 31,580/50,149)
  - Cột mùa giải `last_season`: 14 giá trị duy nhất (`2012 -> 2025`)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `player_id` | `int64` | 0 | 0.00% | 50,149 | `10` |
| `first_name` | `str` | 3,164 | 6.31% | 10,800 | `Miroslav` |
| `last_name` | `str` | 0 | 0.00% | 33,876 | `Klose` |
| `name` | `str` | 0 | 0.00% | 48,825 | `Miroslav Klose` |
| `last_season` | `int64` | 0 | 0.00% | 14 | `2015` |
| `current_club_id` | `int64` | 0 | 0.00% | 1,852 | `398` |
| `player_code` | `str` | 0 | 0.00% | 48,738 | `miroslav-klose` |
| `country_of_birth` | `str` | 5,885 | 11.74% | 211 | `Poland` |
| `city_of_birth` | `str` | 5,608 | 11.18% | 12,335 | `Opole  ` |
| `country_of_citizenship` | `str` | 269 | 0.54% | 202 | `Germany` |
| `date_of_birth` | `str` | 49 | 0.10% | 10,359 | `1978-06-09 00:00:00` |
| `sub_position` | `str` | 586 | 1.17% | 13 | `Centre-Forward` |
| `position` | `str` | 0 | 0.00% | 5 | `Attack` |
| `foot` | `str` | 5,893 | 11.75% | 3 | `right` |
| `height_in_cm` | `float64` | 4,365 | 8.70% | 58 | `184.0` |
| `contract_expiration_date` | `str` | 18,569 | 37.03% | 241 | `2023-12-31 00:00:00` |
| `agent_name` | `str` | 23,296 | 46.45% | 3,954 | `ASBW Sport Marketing` |
| `image_url` | `str` | 0 | 0.00% | 41,061 | `https://img.a.transfermarkt.technology/portra...` |
| `international_caps` | `float64` | 30,793 | 61.40% | 159 | `129.0` |
| `international_goals` | `float64` | 30,793 | 61.40% | 68 | `41.0` |
| `current_national_team_id` | `float64` | 46,889 | 93.50% | 123 | `3584.0` |
| `url` | `str` | 0 | 0.00% | 50,149 | `https://www.transfermarkt.co.uk/miroslav-klos...` |
| `current_club_domestic_competition_id` | `str` | 2,986 | 5.95% | 32 | `IT1` |
| `current_club_name` | `str` | 2,986 | 5.95% | 793 | `Società Sportiva Lazio S.p.A.` |
| `market_value_in_eur` | `float64` | 8,621 | 17.19% | 121 | `1000000.0` |
| `highest_market_value_in_eur` | `float64` | 8,621 | 17.19% | 206 | `30000000.0` |

### 2.2. Bảng `appearances.csv`
- **Ý nghĩa:** Bảng cốt lõi — Thống kê ra sân từng trận của cầu thủ (phút, bàn, kiến tạo, thẻ)
- **Kích thước:** `1,894,350` dòng × `13` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(appearance_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
  - `(game_id, player_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột ngày `date`: từ `2012-07-03` đến `2026-06-28` (hợp lệ: 1,894,350/1,894,350)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `appearance_id` | `str` | 0 | 0.00% | 1,894,350 | `2231978_38004` |
| `game_id` | `int64` | 0 | 0.00% | 73,426 | `2231978` |
| `player_id` | `int64` | 0 | 0.00% | 29,531 | `38004` |
| `player_club_id` | `int64` | 0 | 0.00% | 1,231 | `853` |
| `player_current_club_id` | `int64` | 0 | 0.00% | 1,148 | `235` |
| `date` | `str` | 0 | 0.00% | 4,108 | `2012-07-03` |
| `player_name` | `str` | 2 | 0.00% | 28,911 | `Aurélien Joachim` |
| `competition_id` | `str` | 0 | 0.00% | 48 | `CLQ` |
| `yellow_cards` | `int64` | 0 | 0.00% | 3 | `0` |
| `red_cards` | `int64` | 0 | 0.00% | 2 | `0` |
| `goals` | `int64` | 0 | 0.00% | 7 | `2` |
| `assists` | `int64` | 0 | 0.00% | 7 | `0` |
| `minutes_played` | `int64` | 0 | 0.00% | 123 | `90` |

### 2.3. Bảng `player_valuations.csv`
- **Ý nghĩa:** Bảng cốt lõi — Lịch sử định giá thị trường (EUR) của cầu thủ theo từng mốc ngày
- **Kích thước:** `656,301` dòng × `6` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(player_id, date)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột ngày `date`: từ `2000-01-20` đến `2026-06-12` (hợp lệ: 656,301/656,301)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `player_id` | `int64` | 0 | 0.00% | 41,528 | `405973` |
| `date` | `str` | 0 | 0.00% | 5,749 | `2000-01-20` |
| `market_value_in_eur` | `int64` | 0 | 0.00% | 426 | `150000` |
| `current_club_name` | `str` | 0 | 0.00% | 8,055 | `Unknown` |
| `current_club_id` | `int64` | 0 | 0.00% | 5,424 | `3057` |
| `player_club_domestic_competition_id` | `str` | 92,973 | 14.17% | 32 | `BE1` |

### 2.4. Bảng `transfers.csv`
- **Ý nghĩa:** Bảng cốt lõi — Lịch sử chuyển nhượng và cho mượn cầu thủ giữa các CLB
- **Kích thước:** `175,165` dòng × `10` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(player_id, transfer_date, from_club_id, to_club_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột ngày `transfer_date`: từ `1993-07-01` đến `2030-06-30` (hợp lệ: 175,165/175,165)
  - Cột mùa giải `transfer_season`: 35 giá trị duy nhất (`00/01 -> 99/00`)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `player_id` | `int64` | 0 | 0.00% | 23,379 | `467994` |
| `transfer_date` | `str` | 0 | 0.00% | 5,634 | `2030-06-30` |
| `transfer_season` | `str` | 0 | 0.00% | 35 | `25/26` |
| `from_club_id` | `int64` | 0 | 0.00% | 17,408 | `5621` |
| `to_club_id` | `int64` | 0 | 0.00% | 13,208 | `749` |
| `from_club_name` | `str` | 0 | 0.00% | 18,285 | `Reggiana` |
| `to_club_name` | `str` | 0 | 0.00% | 14,086 | `FC Empoli` |
| `transfer_fee` | `float64` | 61,526 | 35.12% | 1,503 | `0.0` |
| `market_value_in_eur` | `float64` | 68,160 | 38.91% | 191 | `700000.0` |
| `player_name` | `str` | 0 | 0.00% | 23,036 | `Luca Belardinelli` |

### 2.5. Bảng `clubs.csv`
- **Ý nghĩa:** Bảng cốt lõi — Danh mục câu lạc bộ và thông tin tổng quan CLB
- **Kích thước:** `796` dòng × `17` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(club_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột mùa giải `last_season`: 14 giá trị duy nhất (`2012 -> 2025`)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `club_id` | `int64` | 0 | 0.00% | 796 | `10` |
| `club_code` | `str` | 0 | 0.00% | 796 | `arminia-bielefeld` |
| `name` | `str` | 0 | 0.00% | 796 | `Arminia Bielefeld` |
| `domestic_competition_id` | `str` | 0 | 0.00% | 32 | `L1` |
| `total_market_value` | `float64` | 796 | 100.00% | 0 | `(toàn bộ bị thiếu)` |
| `squad_size` | `int64` | 0 | 0.00% | 43 | `27` |
| `average_age` | `float64` | 38 | 4.77% | 84 | `25.3` |
| `foreigners_number` | `int64` | 0 | 0.00% | 33 | `15` |
| `foreigners_percentage` | `float64` | 60 | 7.54% | 279 | `55.6` |
| `national_team_players` | `int64` | 0 | 0.00% | 24 | `4` |
| `stadium_name` | `str` | 0 | 0.00% | 760 | `SchücoArena` |
| `stadium_seats` | `int64` | 0 | 0.00% | 658 | `26515` |
| `net_transfer_record` | `str` | 0 | 0.00% | 482 | `+€5.90m` |
| `coach_name` | `str` | 393 | 49.37% | 395 | `Stéphane Gilli` |
| `last_season` | `int64` | 0 | 0.00% | 14 | `2021` |
| `filename` | `str` | 0 | 0.00% | 14 | `../data/raw/transfermarkt-scraper/2021/clubs....` |
| `url` | `str` | 0 | 0.00% | 796 | `https://www.transfermarkt.co.uk/arminia-biele...` |

### 2.6. Bảng `games.csv`
- **Ý nghĩa:** Bảng bổ trợ — Thông tin trận đấu kèm cột mùa giải (season) để lọc chính xác 2023–2024
- **Kích thước:** `88,958` dòng × `23` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(game_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)
- **Phạm vi thời gian:**
  - Cột ngày `date`: từ `2006-06-09` đến `2026-07-06` (hợp lệ: 88,958/88,958)
  - Cột mùa giải `season`: 18 giá trị duy nhất (`2005 -> 2025`)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `game_id` | `int64` | 0 | 0.00% | 88,958 | `1026846` |
| `competition_id` | `str` | 0 | 0.00% | 70 | `FIWC` |
| `season` | `int64` | 0 | 0.00% | 18 | `2009` |
| `round` | `str` | 0 | 0.00% | 128 | `Round of 16` |
| `date` | `str` | 0 | 0.00% | 4,445 | `2010-06-26` |
| `home_club_id` | `int64` | 0 | 0.00% | 2,980 | `3449` |
| `away_club_id` | `int64` | 0 | 0.00% | 2,634 | `3589` |
| `home_club_goals` | `int64` | 0 | 0.00% | 16 | `2` |
| `away_club_goals` | `int64` | 0 | 0.00% | 18 | `1` |
| `home_club_position` | `float64` | 25,377 | 28.53% | 21 | `3.0` |
| `away_club_position` | `float64` | 25,377 | 28.53% | 21 | `13.0` |
| `home_club_manager_name` | `str` | 844 | 0.95% | 6,137 | `Óscar Tabárez` |
| `away_club_manager_name` | `str` | 844 | 0.95% | 5,756 | `Jung-moo Huh` |
| `stadium` | `str` | 242 | 0.27% | 2,968 | `Nelson Mandela Bay Stadium` |
| `attendance` | `float64` | 10,803 | 12.14% | 33,301 | `30597.0` |
| `referee` | `str` | 678 | 0.76% | 3,135 | `Wolfgang Stark` |
| `url` | `str` | 0 | 0.00% | 88,958 | `https://www.transfermarkt.co.uk/spielbericht/...` |
| `home_club_formation` | `str` | 8,200 | 9.22% | 57 | `4-3-3 Defending` |
| `away_club_formation` | `str` | 8,073 | 9.08% | 68 | `4-3-3 Defending` |
| `home_club_name` | `str` | 86 | 0.10% | 2,901 | `Uruguay` |
| `away_club_name` | `str` | 36 | 0.04% | 2,600 | `South Korea` |
| `aggregate` | `str` | 0 | 0.00% | 119 | `2:1` |
| `competition_type` | `str` | 1,214 | 1.36% | 5 | `national_team_competition` |

### 2.7. Bảng `competitions.csv`
- **Ý nghĩa:** Bảng bổ trợ — Danh mục giải đấu (Serie A, Champions League, Coppa Italia...)
- **Kích thước:** `65` dòng × `11` cột
- **Kiểm tra khóa chính (Primary Key):**
  - `(competition_id)`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)

| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |
|---|---|---:|---:|---:|---|
| `competition_id` | `str` | 0 | 0.00% | 65 | `A1` |
| `competition_code` | `str` | 0 | 0.00% | 62 | `bundesliga` |
| `name` | `str` | 0 | 0.00% | 62 | `bundesliga` |
| `sub_type` | `str` | 0 | 0.00% | 16 | `first_tier` |
| `type` | `str` | 0 | 0.00% | 5 | `domestic_league` |
| `country_id` | `int64` | 0 | 0.00% | 32 | `127` |
| `country_name` | `str` | 12 | 18.46% | 31 | `Austria` |
| `domestic_league_code` | `str` | 12 | 18.46% | 31 | `A1` |
| `confederation` | `str` | 0 | 0.00% | 5 | `europa` |
| `total_clubs` | `float64` | 15 | 23.08% | 7 | `12.0` |
| `url` | `str` | 0 | 0.00% | 65 | `https://www.transfermarkt.co.uk/bundesliga/st...` |

## 3. Kiểm tra khóa liên kết (Foreign Keys)

| Bảng nguồn | Cột khóa ngoại | Bảng đích | Cột đích | Tỷ lệ khớp (theo ID duy nhất) | Ghi chú |
|---|---|---|---|---:|---|
| `appearances` | `player_id` | `players` | `player_id` | 100.00% (29,530/29,531) | 1 ID ngoài phạm vi top giải đấu trong bảng đích |
| `appearances` | `game_id` | `games` | `game_id` | 100.00% (73,426/73,426) | Khớp hoàn toàn |
| `appearances` | `player_club_id` | `clubs` | `club_id` | 44.27% (545/1,231) | 686 ID ngoài phạm vi top giải đấu trong bảng đích |
| `player_valuations` | `player_id` | `players` | `player_id` | 100.00% (41,528/41,528) | Khớp hoàn toàn |
| `transfers` | `player_id` | `players` | `player_id` | 100.00% (23,379/23,379) | Khớp hoàn toàn |
| `transfers` | `from_club_id` | `clubs` | `club_id` | 4.57% (796/17,408) | 16,612 ID ngoài phạm vi top giải đấu trong bảng đích |
| `transfers` | `to_club_id` | `clubs` | `club_id` | 6.03% (796/13,208) | 12,412 ID ngoài phạm vi top giải đấu trong bảng đích |
| `players` | `current_club_id` | `clubs` | `club_id` | 42.82% (793/1,852) | 1,059 ID ngoài phạm vi top giải đấu trong bảng đích |
| `games` | `competition_id` | `competitions` | `competition_id` | 92.86% (65/70) | 5 ID ngoài phạm vi top giải đấu trong bảng đích |

## 4. Kiểm tra định danh SSC Napoli & độ phủ mùa 2023–2024

**Kết quả tìm kiếm `'Napoli'` trong `clubs.csv`:**

| club_id | club_code | name | domestic_competition_id | last_season |
|---|---|---|---|---|
| 6195 | ssc-neapel | SSC Napoli | IT1 | 2025 |

**Kiểm tra quy ước cột `season` trong `games.csv`:**
- Với `season == 2023`: có `5,951` trận đấu, ngày từ `2023-06-27` đến `2024-08-28` (xác nhận `season = 2023` tương ứng mùa giải **2023–2024**).
- Trong `appearances.csv`: có `142,869` lượt ra sân thuộc mùa `2023–2024` của `7,203` cầu thủ.
