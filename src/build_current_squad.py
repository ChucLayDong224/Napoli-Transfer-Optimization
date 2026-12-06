"""
Bước 5 (Giai đoạn 2 - Thu thập dữ liệu):
1. Tạo bảng data/processed/current_squad.csv cho 27 cầu thủ hiện tại của SSC Napoli
   tại mốc 01/07/2024 theo chuẩn vị trí Transfermarkt đã thống nhất.
   - Chỉ điền các trường có dữ liệu thực tế từ dataset gốc (data/raw/).
   - Để trống (NaN) các trường cần nguồn bổ sung (lương, phí bán dự kiến, hợp đồng tại 01/07/2024)
     — tuyệt đối không điền số liệu giả.
2. Tạo bảng data/interim/current_squad_features_raw_base.csv chứa thống kê cơ bản mùa 2023–2024
   (cấp CLB, ngày <= 2024-07-01) của 27 cầu thủ.
3. Thống kê quy mô tập ứng viên tiềm năng toàn cục (KHÔNG chọn tên) để hỗ trợ đề xuất
   bộ tiêu chí lọc 30–50 mục tiêu chuyển nhượng.
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd

NAPOLI_CLUB_ID = 6195
CUTOFF_DATE = pd.Timestamp("2024-07-01")

# 7 cầu thủ trở về từ cho mượn đúng 30/06/2024 (đã xác minh ở Bước 4)
RETURNING_LOANEES_20240630 = {
    421873: "Returned from loan (FC Empoli, Serie A)",
    397225: "Returned from loan (US Salernitana 1919, Serie A)",
    358008: "Returned from loan (Cagliari Calcio, Serie A)",
    377042: "Returned from loan (Hellas Verona, Serie A)",
    433584: "Returned from loan (AC Monza, Serie A)",
    521407: "Returned from loan (Frosinone Calcio, Serie A)",
    707295: "Returned from loan (US Catanzaro, Serie B)",
}

# Ánh xạ vị trí chuẩn Transfermarkt -> nhóm vị trí dự án
TM_POS_MAP = {
    "Goalkeeper": "GK",
    "Defender": "DEF",
    "Midfield": "MID",
    "Attack": "FW",
}


def compute_age_at_cutoff(dob_series: pd.Series, cutoff: pd.Timestamp) -> pd.Series:
    """Tính tuổi chính xác (theo năm thập phân, làm tròn 2 chữ số) tại ngày cutoff."""
    dob_dt = pd.to_datetime(dob_series, errors="coerce")
    return ((cutoff - dob_dt).dt.days / 365.25).round(2)


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    interim_dir = project_root / "data" / "interim"
    processed_dir = project_root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    verif_path = interim_dir / "napoli_brief27_verification.csv"
    if not verif_path.exists():
        print(f"[LOI] Chua co file kiem chung Buoc 4: {verif_path}. Hay chay verify_napoli_squad_20240701.py truoc.", file=sys.stderr)
        return 1

    print("[1/3] Dang doc du lieu goc va bang kiem chung 27 cau thu ...")
    verif_df = pd.read_csv(verif_path)
    players = pd.read_csv(raw_dir / "players.csv", low_memory=False)
    valuations = pd.read_csv(raw_dir / "player_valuations.csv", low_memory=False)
    appearances = pd.read_csv(raw_dir / "appearances.csv", low_memory=False)
    games = pd.read_csv(raw_dir / "games.csv", low_memory=False)
    competitions = pd.read_csv(raw_dir / "competitions.csv", low_memory=False)

    valuations["date_dt"] = pd.to_datetime(valuations["date"], errors="coerce")
    games["date_dt"] = pd.to_datetime(games["date"], errors="coerce")

    # -------------------------------------------------------------------------
    # PHẦN A: Xây dựng data/processed/current_squad.csv (27 cầu thủ đã xác minh)
    # -------------------------------------------------------------------------
    print("[2/3] Dang xay dung data/processed/current_squad.csv ...")
    brief_ids = verif_df["player_id"].astype(int).tolist()
    p_sub = players[players["player_id"].isin(brief_ids)].copy()

    merged = verif_df[
        [
            "player_id",
            "brief_name",
            "brief_pos",
            "mv_eur_le_20240701",
            "mv_date_le_20240701",
            "apps_2324_club",
            "minutes_2324_club",
            "clubs_played_2324",
        ]
    ].merge(
        p_sub[
            [
                "player_id",
                "name",
                "date_of_birth",
                "country_of_citizenship",
                "position",
                "sub_position",
                "foot",
                "height_in_cm",
                "url",
            ]
        ],
        on="player_id",
        how="left",
        validate="one_to_one",
    )

    merged["position_group"] = merged["position"].map(TM_POS_MAP)
    merged["age_at_20240701"] = compute_age_at_cutoff(merged["date_of_birth"], CUTOFF_DATE)
    merged["squad_status_20240701"] = merged["player_id"].apply(
        lambda pid: RETURNING_LOANEES_20240630.get(int(pid), "First-team contracted at Napoli")
    )
    merged["ownership_verified_20240701"] = True
    merged["position_note"] = np.where(
        merged["position_group"] != merged["brief_pos"],
        "Transfermarkt standard (" + merged["position_group"] + "); Project Brief listed as " + merged["brief_pos"],
        "Matches Project Brief and Transfermarkt",
    )

    # Gắn nhãn mức độ tin cậy cho market_value_eur_20240701
    merged["mv_data_status"] = np.where(
        merged["mv_date_le_20240701"] >= "2024-01-01",
        "ACTUAL_TM_DATASET",
        "STALE_TM_DATASET_NEEDS_UPDATE",
    )

    # Các trường tài chính/hợp đồng:
    # - Lương & hạn hợp đồng tại 01/07/2024: chưa có từ Capology/Transfermarkt -> để trống (NaN)
    # - Phí bán cơ sở (Baseline đã chốt): 1.0 x market_value_eur_20240701 (gắn nhãn ASSUMPTION)
    merged["contract_expiry_at_20240701"] = np.nan
    merged["annual_wage_gross_eur"] = np.nan
    merged["wage_data_status"] = "MISSING_NEEDS_CAPOLOGY"
    merged["expected_sale_fee_eur"] = merged["mv_eur_le_20240701"].astype(float)
    merged["sale_fee_data_status"] = np.where(
        merged["mv_date_le_20240701"] >= "2024-01-01",
        "ASSUMPTION_MODEL_1.0x_MV",
        "ASSUMPTION_MODEL_1.0x_STALE_MV_NEEDS_UPDATE",
    )

    current_squad_cols = [
        "player_id",
        "name",
        "brief_name",
        "position_group",
        "position",
        "sub_position",
        "position_note",
        "date_of_birth",
        "age_at_20240701",
        "country_of_citizenship",
        "foot",
        "height_in_cm",
        "squad_status_20240701",
        "ownership_verified_20240701",
        "clubs_played_2324",
        "apps_2324_club",
        "minutes_2324_club",
        "mv_eur_le_20240701",
        "mv_date_le_20240701",
        "mv_data_status",
        "contract_expiry_at_20240701",
        "annual_wage_gross_eur",
        "wage_data_status",
        "expected_sale_fee_eur",
        "sale_fee_data_status",
        "url",
    ]
    current_squad = merged[current_squad_cols].rename(
        columns={
            "name": "player_name",
            "position": "tm_position",
            "sub_position": "tm_sub_position",
            "mv_eur_le_20240701": "market_value_eur_20240701",
            "mv_date_le_20240701": "market_value_date",
            "url": "transfermarkt_url",
        }
    )

    # Sắp xếp gọn gàng theo tuyến GK -> DEF -> MID -> FW và giá trị thị trường giảm dần
    pos_order = {"GK": 1, "DEF": 2, "MID": 3, "FW": 4}
    current_squad["_ord"] = current_squad["position_group"].map(pos_order)
    current_squad = (
        current_squad.sort_values(["_ord", "market_value_eur_20240701"], ascending=[True, False])
        .drop(columns=["_ord"])
        .reset_index(drop=True)
    )

    out_squad = processed_dir / "current_squad.csv"
    current_squad.to_csv(out_squad, index=False, encoding="utf-8-sig")
    print(f"[HOAN TAT] Da xuat {out_squad} ({len(current_squad)} cau thu)")
    print("Phan bo vi tri theo chuan Transfermarkt:")
    print(current_squad["position_group"].value_counts().reindex(["GK", "DEF", "MID", "FW"]).to_string())

    # -------------------------------------------------------------------------
    # PHẦN B: Tổng hợp thống kê cơ bản 2023-2024 cho 27 cầu thủ (interim)
    # -------------------------------------------------------------------------
    games_23_club = games[
        (games["season"] == 2023)
        & (games["date_dt"] <= CUTOFF_DATE)
        & (games["competition_type"] != "national_team_competition")
    ]
    app_23 = appearances[appearances["game_id"].isin(set(games_23_club["game_id"]))].copy()

    app_23_curr = app_23[app_23["player_id"].isin(brief_ids)]
    feat_curr = (
        app_23_curr.groupby("player_id", as_index=False)
        .agg(
            matches_2324=("game_id", "nunique"),
            minutes_2324=("minutes_played", "sum"),
            goals_2324=("goals", "sum"),
            assists_2324=("assists", "sum"),
            yellow_cards_2324=("yellow_cards", "sum"),
            red_cards_2324=("red_cards", "sum"),
        )
    )
    feat_curr = current_squad[["player_id", "player_name", "position_group", "age_at_20240701"]].merge(
        feat_curr, on="player_id", how="left"
    )
    feat_curr["feature_coverage_status"] = np.where(
        feat_curr["player_id"] == 707295,
        "MISSING_SERIE_B_NEEDS_FBREF",
        "BASE_TM_ONLY_NEEDS_FBREF",
    )
    out_feat_curr = interim_dir / "current_squad_features_base.csv"
    feat_curr.to_csv(out_feat_curr, index=False, encoding="utf-8-sig")
    print(f"[HOAN TAT] Da xuat {out_feat_curr}")

    # -------------------------------------------------------------------------
    # PHẦN C: Đo quy mô tập ứng viên tiềm năng toàn cục (KHÔNG chọn tên)
    # -------------------------------------------------------------------------
    print("\n[3/3] Dang do quy mo tap ung vien tiem nang mua 2023-2024 (khong chon ten) ...")
    # Định giá mới nhất <= 2024-07-01 cho mọi cầu thủ
    v_le = (
        valuations[valuations["date_dt"] <= CUTOFF_DATE]
        .sort_values(["player_id", "date_dt"])
        .groupby("player_id", as_index=False)
        .tail(1)
    )
    # Thống kê phút thi đấu 2023-2024 (chỉ giải VĐQG hạng nhất & cúp châu lục/quốc gia cấp CLB)
    app_agg = (
        app_23.groupby("player_id", as_index=False)
        .agg(
            matches_2324=("game_id", "nunique"),
            minutes_2324=("minutes_played", "sum"),
            goals_2324=("goals", "sum"),
            assists_2324=("assists", "sum"),
            main_comp_id=("competition_id", lambda s: s.value_counts().index[0]),
        )
    )
    # Lọc các giải VĐQG thuộc Top 5 châu Âu + 3 giải vệ tinh mạnh (Bồ Đào Nha, Hà Lan, Bỉ)
    top5_codes = {"IT1", "GB1", "ES1", "L1", "FR1"}
    top8_codes = top5_codes | {"PO1", "NL1", "BE1"}

    pool = (
        app_agg.merge(
            players[["player_id", "position", "date_of_birth"]],
            on="player_id",
            how="inner",
        )
        .merge(
            v_le[["player_id", "market_value_in_eur", "date", "current_club_id", "player_club_domestic_competition_id"]],
            on="player_id",
            how="inner",
        )
    )
    pool["position_group"] = pool["position"].map(TM_POS_MAP)
    pool["age_at_20240701"] = compute_age_at_cutoff(pool["date_of_birth"], CUTOFF_DATE)

    # Loại 27 cầu thủ Napoli hiện tại và cầu thủ đang thuộc Napoli tại ngày định giá <= 01/07/2024
    pool = pool[~pool["player_id"].isin(brief_ids) & (pool["current_club_id"] != NAPOLI_CLUB_ID)]
    pool = pool[pool["position_group"].isin(["GK", "DEF", "MID", "FW"])]

    # Kịch bản lọc mẫu tham khảo (chỉ đếm số lượng, KHÔNG in tên)
    f_base = pool[
        (pool["minutes_2324"] >= 900)
        & (pool["market_value_in_eur"] >= 5_000_000)
        & (pool["market_value_in_eur"] <= 50_000_000)
        & (pool["age_at_20240701"] >= 19)
        & (pool["age_at_20240701"] <= 30)
    ]
    f_top5 = f_base[f_base["player_club_domestic_competition_id"].isin(top5_codes)]
    f_top8 = f_base[f_base["player_club_domestic_competition_id"].isin(top8_codes)]
    f_serie_a = f_base[f_base["player_club_domestic_competition_id"] == "IT1"]

    print(f"Tong cau thu co ra san CLB 2023-24 + co dinh gia <= 01/07/2024 (ngoai Napoli): {len(pool):,}")
    print(f"Sau loc co ban (phut>=900, MV 5M-50M EUR, tuoi 19-30):")
    print(f"  - Tat ca giai trong dataset : {len(f_base):,} | {f_base['position_group'].value_counts().to_dict()}")
    print(f"  - Top 8 chau Au (Top5+PO/NL/BE): {len(f_top8):,} | {f_top8['position_group'].value_counts().to_dict()}")
    print(f"  - Top 5 chau Au (IT/GB/ES/DE/FR): {len(f_top5):,} | {f_top5['position_group'].value_counts().to_dict()}")
    print(f"  - Rieng Serie A (IT1)       : {len(f_serie_a):,} | {f_serie_a['position_group'].value_counts().to_dict()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
