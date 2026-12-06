"""
Bước 5B (Giai đoạn 2 - Thu thập dữ liệu, phiên bản sau rà soát chất lượng):
1. Chọn đúng 44 ứng viên chuyển nhượng tiềm năng (transfer_targets.csv) theo bộ tiêu chí
   2 tầng đã thống nhất & hiệu chỉnh sau rà soát, sử dụng 100% dữ liệu <= 01/07/2024:
   - Loại cầu thủ thuộc Napoli tại 01/07/2024.
   - Top 5 giải châu Âu (IT1, GB1, ES1, L1, FR1), phút CLB mùa 23-24 >= 900,
     định giá 5M-50M EUR (cập nhật năm 2024, <= 01/07/2024), tuổi 19-30.
   - Loại cầu thủ vừa hoàn tất mua đứt / ký tự do sang CLB mới trong 01/05/2024..01/07/2024
     (vẫn giữ các cầu thủ hết hạn cho mượn trở về CLB chủ quản ngày 30/06/2024).
   - Loại cầu thủ chấn thương dài hạn nghiêm trọng đã xác nhận trước 01/07/2024
     (Giorgio Scalvini - đứt ACL ngày 02/06/2024).
   - Xếp hạng sơ bộ công bằng theo tỷ lệ số phút giải VĐQG (tránh thiên lệch đội đá cúp châu Âu),
     giới hạn tối đa 2 cầu thủ/CLB (MAX_PER_CLUB = 2), tách riêng LW & RW cho FW,
     và đảm bảo có đủ tỷ lệ cầu thủ trẻ (<= 24 tuổi).
2. Xây dựng bảng player_features.csv nền tảng cho toàn bộ 71 cầu thủ (27 hiện tại + 44 mục tiêu)
   liên kết nhất quán 100% qua player_id.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

NAPOLI_CLUB_ID = 6195
CUTOFF_DATE = pd.Timestamp("2024-07-01")
RECENT_MOVE_START = pd.Timestamp("2024-05-01")
TOP5_LEAGUES = {"IT1", "GB1", "ES1", "L1", "FR1"}
LEAGUE_MAX_GAMES = {"IT1": 38, "GB1": 38, "ES1": 38, "L1": 34, "FR1": 34}
MAX_PER_CLUB = 2
YOUNG_AGE_THRESHOLD = 24.0

# Cầu thủ chấn thương nghiêm trọng dài hạn đã xác nhận TRƯỚC mốc 01/07/2024
LONG_TERM_INJURY_PRE_CUTOFF = {
    571604: "Giorgio Scalvini - ACL tear on 2024-06-02 (pre-cutoff)",
}

TM_POS_MAP = {
    "Goalkeeper": "GK",
    "Defender": "DEF",
    "Midfield": "MID",
    "Attack": "FW",
}

# Hạn mức phân bổ 44 ứng viên: GK=4, DEF=14, MID=14, FW=12
QUOTAS = [
    # GK (4)
    ("GK", "5-15M", "IT1", 1),
    ("GK", "5-15M", "TOP4", 1),
    ("GK", "15-30M", "IT1", 1),
    ("GK", "15-30M", "TOP4", 1),
    # DEF (14)
    ("DEF", "5-15M", "IT1", 3),
    ("DEF", "5-15M", "TOP4", 2),
    ("DEF", "15-30M", "IT1", 2),
    ("DEF", "15-30M", "TOP4", 3),
    ("DEF", "30-50M", "IT1", 2),
    ("DEF", "30-50M", "TOP4", 2),
    # MID (14)
    ("MID", "5-15M", "IT1", 3),
    ("MID", "5-15M", "TOP4", 2),
    ("MID", "15-30M", "IT1", 2),
    ("MID", "15-30M", "TOP4", 3),
    ("MID", "30-50M", "IT1", 2),
    ("MID", "30-50M", "TOP4", 2),
    # FW (12) — tách rõ CF, LW, RW bằng thứ tự ưu tiên đa dạng giữa các ô
    ("FW", "5-15M", "IT1", 2),
    ("FW", "5-15M", "TOP4", 2),
    ("FW", "15-30M", "IT1", 2),
    ("FW", "15-30M", "TOP4", 2),
    ("FW", "30-50M", "IT1", 2),
    ("FW", "30-50M", "TOP4", 2),
]

# Nhóm vai trò cần đa dạng hóa trong từng tuyến (tách riêng LW và RW ở FW)
DIVERSITY_SUBPOS_GROUPS = {
    "DEF": [
        {"Centre-Back"},
        {"Left-Back"},
        {"Right-Back"},
    ],
    "MID": [
        {"Defensive Midfield"},
        {"Central Midfield"},
        {"Attacking Midfield", "Left Midfield", "Right Midfield"},
    ],
    "FW": [
        {"Centre-Forward", "Second Striker"},
        {"Left Winger"},
        {"Right Winger"},
    ],
}


def compute_age(dob_series: pd.Series, cutoff: pd.Timestamp) -> pd.Series:
    dob_dt = pd.to_datetime(dob_series, errors="coerce")
    return ((cutoff - dob_dt).dt.days / 365.25).round(2)


def assign_price_tier(mv: float) -> str:
    if mv < 15_000_000:
        return "5-15M"
    if mv < 30_000_000:
        return "15-30M"
    return "30-50M"


def pick_stratum(
    df_cell: pd.DataFrame,
    pos: str,
    k: int,
    club_counts: Counter,
    subpos_counts_by_pos: dict[str, Counter],
) -> pd.DataFrame:
    """
    Chọn k cầu thủ trong 1 ô (vị trí × phân khúc giá × nhóm giải):
    - Tôn trọng giới hạn toàn cục MAX_PER_CLUB = 2 cầu thủ/CLB.
    - Ưu tiên các nhóm sub_position đang có ít đại diện nhất trong tuyến (đảm bảo cân bằng
      CB/LB/RB, DM/CM/AM và đặc biệt CF/LW/RW).
    - Với ô có k >= 2 (DEF/MID/FW), ưu tiên ít nhất 1 cầu thủ trẻ <= 24 tuổi nếu có ứng viên đạt chuẩn.
    """
    ranked = df_cell.sort_values(
        by=["_pre_rank_score", "league_min_share_2324", "market_value_eur_20240701", "player_id"],
        ascending=[False, False, False, True],
    ).copy()

    selected_ids: list[int] = []

    def can_take(row: pd.Series) -> bool:
        pid = int(row["player_id"])
        cid = int(row["club_at_20240701_id"])
        return (pid not in selected_ids) and (club_counts[cid] < MAX_PER_CLUB)

    def take_row(row: pd.Series) -> None:
        pid = int(row["player_id"])
        cid = int(row["club_at_20240701_id"])
        sub = str(row["tm_sub_position"])
        selected_ids.append(pid)
        club_counts[cid] += 1
        subpos_counts_by_pos[pos][sub] += 1

    # Helper tìm ứng viên tốt nhất thỏa điều kiện lọc bổ sung
    def pick_best(cond_mask: pd.Series) -> bool:
        sub_df = ranked[cond_mask]
        for _, r in sub_df.iterrows():
            if can_take(r):
                take_row(r)
                return True
        return False

    # Vòng 1: Nếu là DEF/MID/FW và k >= 2, dành 1 suất cho nhóm sub_position đang thiếu nhất,
    # ưu tiên cầu thủ trẻ (<= 24 tuổi) nếu có trong nhóm thiếu nhất đó (hoặc ở bất kỳ nhóm nào)
    groups = DIVERSITY_SUBPOS_GROUPS.get(pos, [])
    if groups:
        # Sắp thứ tự các nhóm sub_position theo số lượng đã chọn tăng dần (nhóm ít nhất lên trước)
        def group_total(gset: set[str]) -> int:
            return sum(subpos_counts_by_pos[pos][s] for s in gset)

        ordered_groups = sorted(groups, key=group_total)

        # Suất đầu tiên: ưu tiên cầu thủ trẻ <= 24 tuổi thuộc nhóm sub_position đang thiếu nhất
        young_taken = False
        if pos != "GK" and k >= 2:
            for gset in ordered_groups:
                if len(selected_ids) >= k:
                    break
                if pick_best(
                    ranked["tm_sub_position"].isin(gset)
                    & (ranked["age_at_20240701"] <= YOUNG_AGE_THRESHOLD)
                ):
                    young_taken = True
                    break
            if not young_taken and len(selected_ids) < k:
                young_taken = pick_best(ranked["age_at_20240701"] <= YOUNG_AGE_THRESHOLD)

        # Các suất tiếp theo: xoay vòng qua các nhóm sub_position đang thiếu nhất
        while len(selected_ids) < k:
            ordered_groups = sorted(groups, key=group_total)
            picked_any = False
            for gset in ordered_groups:
                if len(selected_ids) >= k:
                    break
                if pick_best(ranked["tm_sub_position"].isin(gset)):
                    picked_any = True
                    break
            if not picked_any:
                break

    # Vòng 2: Điền nốt nếu còn trống (chủ yếu cho GK hoặc khi thiếu nhóm sub_position)
    for _, row in ranked.iterrows():
        if len(selected_ids) >= k:
            break
        if can_take(row):
            take_row(row)

    return ranked[ranked["player_id"].isin(selected_ids)].copy()


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"

    current_squad_path = processed_dir / "current_squad.csv"
    if not current_squad_path.exists():
        print(f"[LOI] Chua co {current_squad_path}. Hay chay src/build_current_squad.py truoc.", file=sys.stderr)
        return 1

    print("[1/4] Dang doc du lieu goc va current_squad.csv ...")
    current_squad = pd.read_csv(current_squad_path)
    current_ids = set(current_squad["player_id"].astype(int))

    players = pd.read_csv(raw_dir / "players.csv", low_memory=False)
    valuations = pd.read_csv(raw_dir / "player_valuations.csv", low_memory=False)
    transfers = pd.read_csv(raw_dir / "transfers.csv", low_memory=False)
    appearances = pd.read_csv(raw_dir / "appearances.csv", low_memory=False)
    games = pd.read_csv(raw_dir / "games.csv", low_memory=False)

    valuations["date_dt"] = pd.to_datetime(valuations["date"], errors="coerce")
    transfers["transfer_date_dt"] = pd.to_datetime(transfers["transfer_date"], errors="coerce")
    games["date_dt"] = pd.to_datetime(games["date"], errors="coerce")

    # Trận đấu cấp CLB mùa 2023-2024 trước hoặc bằng 01/07/2024
    games_23_club = games[
        (games["season"] == 2023)
        & (games["date_dt"] <= CUTOFF_DATE)
        & (games["competition_type"] != "national_team_competition")
    ]
    games_23_dom = games_23_club[games_23_club["competition_id"].isin(TOP5_LEAGUES)]

    app_23_club = appearances[appearances["game_id"].isin(set(games_23_club["game_id"]))].copy()
    app_23_dom = appearances[appearances["game_id"].isin(set(games_23_dom["game_id"]))].copy()

    # Thống kê tổng cấp CLB mùa 2023-2024 (lưu vào player_features.csv)
    app_agg = (
        app_23_club.groupby("player_id", as_index=False)
        .agg(
            matches_2324=("game_id", "nunique"),
            minutes_2324=("minutes_played", "sum"),
            goals_2324=("goals", "sum"),
            assists_2324=("assists", "sum"),
            yellow_cards_2324=("yellow_cards", "sum"),
            red_cards_2324=("red_cards", "sum"),
        )
    )

    # Thống kê riêng giải VĐQG Top 5 (dùng để xếp hạng sơ bộ công bằng, không thiên lệch đội đá cúp châu Âu)
    dom_agg = (
        app_23_dom.groupby("player_id", as_index=False)
        .agg(
            league_matches_2324=("game_id", "nunique"),
            league_minutes_2324=("minutes_played", "sum"),
            league_goals_2324=("goals", "sum"),
            league_assists_2324=("assists", "sum"),
        )
    )

    # Định giá mới nhất <= 01/07/2024
    v_le = (
        valuations[valuations["date_dt"] <= CUTOFF_DATE]
        .sort_values(["player_id", "date_dt"])
        .groupby("player_id", as_index=False)
        .tail(1)
    )

    # Kiểm tra giao dịch mới nhất <= 01/07/2024
    t_le = transfers[transfers["transfer_date_dt"] <= CUTOFF_DATE].sort_values(["player_id", "transfer_date_dt"])
    t_le_last = (
        t_le.groupby("player_id", as_index=False)
        .tail(1)[["player_id", "to_club_id", "to_club_name", "transfer_date", "transfer_fee"]]
        .rename(
            columns={
                "to_club_id": "last_transfer_to_club_id",
                "to_club_name": "last_transfer_to_club_name",
                "transfer_date": "last_transfer_date_le_cutoff",
                "transfer_fee": "last_transfer_fee_le_cutoff",
            }
        )
    )

    # Xác định tập cầu thủ VỪA hoàn tất chuyển nhượng chính thức trước/tại 01/07/2024:
    # - Mọi giao dịch có phí > 0 trong khoảng 2024-05-01..2024-07-01
    # - Hoặc giao dịch chuyển sang CLB mới đúng ngày 2024-07-01 (mua đứt hoặc Bosman vừa ký)
    #   (Lưu ý: trả cầu thủ cho mượn trên Transfermarkt luôn ghi ngày 2024-06-30 với fee=0 -> được giữ lại!)
    recent_signed_ids = set(
        t_le[
            (
                (t_le["transfer_date_dt"] >= RECENT_MOVE_START)
                & (t_le["transfer_fee"].fillna(0) > 0)
            )
            | (t_le["transfer_date_dt"] == CUTOFF_DATE)
        ]["player_id"]
    )

    print(f"[2/4] Dang ap dung bo loc Tang 1 (loai {len(recent_signed_ids):,} cau thu vua chuyen nhuong xong tinh den 01/07/2024) ...")
    pool = (
        app_agg.merge(dom_agg, on="player_id", how="inner")
        .merge(
            players[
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
            how="inner",
        )
        .merge(
            v_le[
                [
                    "player_id",
                    "market_value_in_eur",
                    "date",
                    "current_club_id",
                    "current_club_name",
                    "player_club_domestic_competition_id",
                ]
            ],
            on="player_id",
            how="inner",
        )
        .merge(t_le_last, on="player_id", how="left")
    )

    pool["position_group"] = pool["position"].map(TM_POS_MAP)
    pool["age_at_20240701"] = compute_age(pool["date_of_birth"], CUTOFF_DATE)
    pool = pool.rename(
        columns={
            "name": "player_name",
            "position": "tm_position",
            "sub_position": "tm_sub_position",
            "market_value_in_eur": "market_value_eur_20240701",
            "date": "market_value_date",
            "current_club_id": "club_at_20240701_id",
            "current_club_name": "club_at_20240701_name",
            "player_club_domestic_competition_id": "league_2324_code",
            "url": "transfermarkt_url",
        }
    )

    # Cập nhật CLB chính xác tại 01/07/2024 đối với cầu thủ hết hạn cho mượn ngày 30/06/2024
    has_newer_transfer = (
        pool["last_transfer_date_le_cutoff"].notna()
        & (pool["last_transfer_date_le_cutoff"] > pool["market_value_date"])
    )
    pool.loc[has_newer_transfer, "club_at_20240701_id"] = pool.loc[
        has_newer_transfer, "last_transfer_to_club_id"
    ].astype(int)
    pool.loc[has_newer_transfer, "club_at_20240701_name"] = pool.loc[
        has_newer_transfer, "last_transfer_to_club_name"
    ]

    # Tầng 1: Hard Filters tại <= 01/07/2024
    eligible = pool[
        (~pool["player_id"].isin(current_ids))
        & (~pool["player_id"].isin(recent_signed_ids))
        & (~pool["player_id"].isin(set(LONG_TERM_INJURY_PRE_CUTOFF.keys())))
        & (pool["club_at_20240701_id"] != NAPOLI_CLUB_ID)
        & (pool["last_transfer_to_club_id"].fillna(-1) != NAPOLI_CLUB_ID)
        & (pool["position_group"].isin(["GK", "DEF", "MID", "FW"]))
        & (pool["league_2324_code"].isin(TOP5_LEAGUES))
        & (pool["league_minutes_2324"] >= 900)
        & (pool["market_value_eur_20240701"] >= 5_000_000)
        & (pool["market_value_eur_20240701"] <= 50_000_000)
        & (pool["market_value_date"] >= "2024-01-01")
        & (pool["age_at_20240701"] >= 19.0)
        & (pool["age_at_20240701"] <= 30.0)
    ].copy()

    eligible["price_tier"] = eligible["market_value_eur_20240701"].apply(assign_price_tier)
    eligible["league_bucket"] = np.where(eligible["league_2324_code"] == "IT1", "IT1", "TOP4")

    # Chuẩn hóa tỷ lệ thời lượng đá chính tại giải VĐQG (công bằng giữa giải 34 vòng và 38 vòng)
    max_mins = eligible["league_2324_code"].map(LEAGUE_MAX_GAMES) * 90.0
    eligible["league_min_share_2324"] = (eligible["league_minutes_2324"] / max_mins).clip(upper=1.0)
    eligible["league_ga_total"] = eligible["league_goals_2324"] + eligible["league_assists_2324"]
    eligible["league_ga_per90"] = eligible["league_ga_total"] / (eligible["league_minutes_2324"] / 90.0)

    eligible["min_pct"] = eligible.groupby("position_group")["league_min_share_2324"].rank(pct=True)
    eligible["ga90_pct"] = eligible.groupby("position_group")["league_ga_per90"].rank(pct=True)
    eligible["ga_tot_pct"] = eligible.groupby("position_group")["league_ga_total"].rank(pct=True)

    def pre_rank(row: pd.Series) -> float:
        pos = row["position_group"]
        if pos == "GK":
            return float(row["min_pct"])
        if pos == "DEF":
            return float(0.75 * row["min_pct"] + 0.25 * row["ga_tot_pct"])
        if pos == "MID":
            return float(0.50 * row["min_pct"] + 0.25 * row["ga90_pct"] + 0.25 * row["ga_tot_pct"])
        return float(0.30 * row["min_pct"] + 0.35 * row["ga90_pct"] + 0.35 * row["ga_tot_pct"])

    eligible["_pre_rank_score"] = eligible.apply(pre_rank, axis=1)

    print(f"So cau thu dat Tang 1 sau hieu chinh: {len(eligible):,}")

    # Tầng 2: Rút 44 ứng viên có kiểm soát max_per_club = 2, đa dạng sub_position và cầu thủ trẻ
    print("[3/4] Dang rut 44 ung vien can bang vi tri, sub_position, do tuoi va gioi han <= 2/CLB ...")
    club_counts: Counter = Counter()
    subpos_counts_by_pos: dict[str, Counter] = {p: Counter() for p in ["GK", "DEF", "MID", "FW"]}

    selected_frames = []
    for pos, tier, lbucket, k in QUOTAS:
        cell = eligible[
            (eligible["position_group"] == pos)
            & (eligible["price_tier"] == tier)
            & (eligible["league_bucket"] == lbucket)
        ]
        picked = pick_stratum(cell, pos, k, club_counts, subpos_counts_by_pos)
        picked["selection_rule_tag"] = f"{pos}|{tier}|{lbucket}|k={k}"
        if len(picked) < k:
            print(f"[CANH BAO] O {pos}|{tier}|{lbucket} chi co {len(picked)}/{k} cau thu!", file=sys.stderr)
        selected_frames.append(picked)

    targets = pd.concat(selected_frames, ignore_index=True)

    # Bổ sung các cột tài chính theo schema đã thiết kế (chưa có Capology/TM contract -> NaN)
    targets["mv_data_status"] = "ACTUAL_TM_DATASET"
    targets["contract_expiry_at_20240701"] = np.nan
    targets["expected_buy_fee_eur"] = targets["market_value_eur_20240701"].astype(float)
    targets["buy_fee_data_status"] = "ASSUMPTION_MODEL_1.0x_MV"
    targets["current_annual_wage_gross_eur"] = np.nan
    targets["expected_napoli_wage_gross_eur"] = np.nan
    targets["wage_data_status"] = "MISSING_NEEDS_CAPOLOGY"

    pos_order = {"GK": 1, "DEF": 2, "MID": 3, "FW": 4}
    targets["_ord"] = targets["position_group"].map(pos_order)
    targets = (
        targets.sort_values(["_ord", "market_value_eur_20240701", "player_name"], ascending=[True, False, True])
        .drop(columns=["_ord"])
        .reset_index(drop=True)
    )

    target_cols = [
        "player_id",
        "player_name",
        "position_group",
        "tm_position",
        "tm_sub_position",
        "date_of_birth",
        "age_at_20240701",
        "country_of_citizenship",
        "foot",
        "height_in_cm",
        "club_at_20240701_id",
        "club_at_20240701_name",
        "league_2324_code",
        "price_tier",
        "matches_2324",
        "minutes_2324",
        "league_minutes_2324",
        "market_value_eur_20240701",
        "market_value_date",
        "mv_data_status",
        "contract_expiry_at_20240701",
        "expected_buy_fee_eur",
        "buy_fee_data_status",
        "current_annual_wage_gross_eur",
        "expected_napoli_wage_gross_eur",
        "wage_data_status",
        "selection_rule_tag",
        "transfermarkt_url",
    ]
    targets_out = targets[target_cols].copy()
    out_targets_path = processed_dir / "transfer_targets.csv"
    targets_out.to_csv(out_targets_path, index=False, encoding="utf-8-sig")

    # -------------------------------------------------------------------------
    # PHẦN B: Xây dựng data/processed/player_features.csv cho toàn bộ 71 cầu thủ
    # -------------------------------------------------------------------------
    print("[4/4] Dang xay dung lai data/processed/player_features.csv cho toan bo 71 cau thu ...")
    curr_meta = current_squad[
        ["player_id", "player_name", "position_group", "tm_sub_position", "age_at_20240701"]
    ].copy()
    curr_meta["squad_pool"] = "CURRENT"

    targ_meta = targets_out[
        ["player_id", "player_name", "position_group", "tm_sub_position", "age_at_20240701"]
    ].copy()
    targ_meta["squad_pool"] = "TARGET"

    all_meta = pd.concat([curr_meta, targ_meta], ignore_index=True)

    assert all_meta["player_id"].is_unique, "LOI: Co player_id trung lap!"
    assert len(set(current_squad["player_id"]) & set(targets_out["player_id"])) == 0, "LOI: Tap I va J giao nhau!"

    features = all_meta.merge(app_agg, on="player_id", how="left", validate="one_to_one")
    count_cols = ["matches_2324", "minutes_2324", "goals_2324", "assists_2324", "yellow_cards_2324", "red_cards_2324"]
    for col in count_cols:
        features[col] = features[col].fillna(0).astype(int)

    mins_90 = features["minutes_2324"].replace(0, np.nan) / 90.0
    features["goals_per90"] = (features["goals_2324"] / mins_90).round(3)
    features["assists_per90"] = (features["assists_2324"] / mins_90).round(3)
    features["ga_per90"] = ((features["goals_2324"] + features["assists_2324"]) / mins_90).round(3)
    features["cards_per90"] = ((features["yellow_cards_2324"] + features["red_cards_2324"]) / mins_90).round(3)

    fbref_cols = [
        "xg_per90",
        "xag_per90",
        "npxg_per90",
        "shots_on_target_per90",
        "sca_per90",
        "pass_completion_pct",
        "progressive_passes_per90",
        "progressive_carries_per90",
        "key_passes_per90",
        "tackles_won_per90",
        "interceptions_per90",
        "blocks_per90",
        "clearances_per90",
        "aerial_won_pct",
        "gk_goals_against_per90",
        "gk_save_pct",
        "gk_clean_sheet_pct",
        "gk_psxg_minus_ga_per90",
    ]
    for col in fbref_cols:
        features[col] = np.nan

    features["low_minutes_flag"] = features["minutes_2324"] < 450
    features["feature_data_status"] = np.where(
        features["player_id"] == 707295,
        "MISSING_SERIE_B_NEEDS_FBREF",
        "BASE_TM_ACTUAL_NEEDS_FBREF_ADV",
    )

    out_features_path = processed_dir / "player_features.csv"
    features.to_csv(out_features_path, index=False, encoding="utf-8-sig")

    print(f"\n[HOAN TAT] Da xuat {len(targets_out)} ung vien mua va {len(features)} ho so chi so.")
    print("\n=== KIEM TRA CHAT LUONG TAP 44 UNG VIEN MOI ===")
    print("1. Vi tri:", targets_out["position_group"].value_counts().reindex(["GK", "DEF", "MID", "FW"]).to_dict())
    print("2. Sub-position:")
    print(targets_out.groupby(["position_group", "tm_sub_position"]).size().to_string())
    print("3. So cau thu tre <= 24 tuoi:", int((targets_out["age_at_20240701"] <= 24.0).sum()), f"| Tuoi TB: {targets_out['age_at_20240701'].mean():.2f}")
    print("4. Max cau thu / 1 CLB:", int(targets_out["club_at_20240701_name"].value_counts().max()), "| Top CLB:", targets_out["club_at_20240701_name"].value_counts().head(5).to_dict())
    print("5. Phan bo giai dau:", targets_out["league_2324_code"].value_counts().to_dict())
    print("\n=== DANH SACH 44 UNG VIEN MOI ===")
    show_cols = [
        "player_id",
        "player_name",
        "position_group",
        "tm_sub_position",
        "age_at_20240701",
        "club_at_20240701_name",
        "league_2324_code",
        "league_minutes_2324",
        "market_value_eur_20240701",
    ]
    print(targets_out[show_cols].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
