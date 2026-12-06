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
