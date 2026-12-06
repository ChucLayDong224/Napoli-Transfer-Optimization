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
