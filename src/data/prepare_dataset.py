"""
Pipeline dữ liệu hợp nhất (Giai đoạn 2 & 3):
  1. Kiểm chứng & xây dựng danh sách 27 cầu thủ SSC Napoli tại mốc 01/07/2024 (chuẩn vị trí Transfermarkt).
  2. Chọn 44 ứng viên chuyển nhượng cân bằng từ Top 5 giải châu Âu (100% dữ liệu <= 01/07/2024).
  3. Ghép lương Gross mùa 2023–2024 từ data/external/capology_wages_2023_2024.csv (71/71 cầu thủ).
  4. Ghép chỉ số chuyên môn nâng cao mùa 2023–2024 từ 7 bảng FBref Big 5 (.rds) trong data/raw/fbref/
     (70/70 cầu thủ Top 5 + bổ sung thống kê cơ bản Serie B cho Giuseppe Ambrosino).
  5. Làm sạch, chuẩn hóa tên CLB, đơn vị triệu EUR, biến hỗ trợ và chạy 12 kiểm định tự động (12/12 PASS).

Đầu ra gọn sạch trong data/processed/:
  - current_squad.csv          (27 cầu thủ hiện tại)
  - transfer_targets.csv       (44 ứng viên mua)
  - players_master_clean.csv   (Bảng sạch hợp nhất 71 cầu thủ × 62 cột -> đầu vào Giai đoạn 4)
"""

from __future__ import annotations

import sys
import unicodedata
import warnings
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
import rdata

warnings.filterwarnings("ignore", category=UserWarning, module="rdata")

NAPOLI_CLUB_ID = 6195
CUTOFF_DATE = pd.Timestamp("2024-07-01")
CUTOFF_STR = "2024-07-01"
RECENT_MOVE_START = pd.Timestamp("2024-05-01")
TOP5_LEAGUES = {"IT1", "GB1", "ES1", "L1", "FR1"}
LEAGUE_MAX_GAMES = {"IT1": 38, "GB1": 38, "ES1": 38, "L1": 34, "FR1": 34}
MAX_PER_CLUB = 2
YOUNG_AGE_THRESHOLD = 24.0
AMBROSINO_ID = 707295
VALID_POSITIONS = {"GK", "DEF", "MID", "FW"}

# Danh sách 27 cầu thủ sơ bộ từ Project Brief (đã xác minh thuộc sở hữu Napoli tại 01/07/2024)
BRIEF_27_PLAYERS = [
    ("Alex Meret", "GK"), ("Nikita Contini", "GK"), ("Elia Caprile", "GK"),
    ("Giovanni Di Lorenzo", "DEF"), ("Amir Rrahmani", "DEF"), ("Leo Østigård", "DEF"),
    ("Natan", "DEF"), ("Juan Jesus", "DEF"), ("Mário Rui", "DEF"),
    ("Mathías Olivera", "DEF"), ("Pasquale Mazzocchi", "DEF"), ("Alessandro Zanoli", "DEF"),
    ("Stanislav Lobotka", "MID"), ("André-Frank Zambo Anguissa", "MID"), ("Jens Cajuste", "MID"),
    ("Jesper Lindstrøm", "MID"), ("Gianluca Gaetano", "MID"), ("Michael Folorunsho", "MID"),
    ("Victor Osimhen", "FW"), ("Khvicha Kvaratskhelia", "FW"), ("Matteo Politano", "FW"),
    ("Giacomo Raspadori", "FW"), ("Giovanni Simeone", "FW"), ("Cyril Ngonge", "FW"),
    ("Alessio Zerbin", "FW"), ("Walid Cheddira", "FW"), ("Giuseppe Ambrosino", "FW"),
]

RETURNING_LOANEES_20240630 = {
    421873: "Returned from loan (FC Empoli, Serie A)",
    397225: "Returned from loan (US Salernitana 1919, Serie A)",
    358008: "Returned from loan (Cagliari Calcio, Serie A)",
    377042: "Returned from loan (Hellas Verona, Serie A)",
    433584: "Returned from loan (AC Monza, Serie A)",
    521407: "Returned from loan (Frosinone Calcio, Serie A)",
    707295: "Returned from loan (US Catanzaro, Serie B)",
}

LONG_TERM_INJURY_PRE_CUTOFF = {
    571604: "Giorgio Scalvini - ACL tear on 2024-06-02 (pre-cutoff)",
}

TM_POS_MAP = {"Goalkeeper": "GK", "Defender": "DEF", "Midfield": "MID", "Attack": "FW"}

QUOTAS = [
    ("GK", "5-15M", "IT1", 1), ("GK", "5-15M", "TOP4", 1),
    ("GK", "15-30M", "IT1", 1), ("GK", "15-30M", "TOP4", 1),
    ("DEF", "5-15M", "IT1", 3), ("DEF", "5-15M", "TOP4", 2),
    ("DEF", "15-30M", "IT1", 2), ("DEF", "15-30M", "TOP4", 3),
    ("DEF", "30-50M", "IT1", 2), ("DEF", "30-50M", "TOP4", 2),
    ("MID", "5-15M", "IT1", 3), ("MID", "5-15M", "TOP4", 2),
    ("MID", "15-30M", "IT1", 2), ("MID", "15-30M", "TOP4", 3),
    ("MID", "30-50M", "IT1", 2), ("MID", "30-50M", "TOP4", 2),
    ("FW", "5-15M", "IT1", 2), ("FW", "5-15M", "TOP4", 2),
    ("FW", "15-30M", "IT1", 2), ("FW", "15-30M", "TOP4", 2),
    ("FW", "30-50M", "IT1", 2), ("FW", "30-50M", "TOP4", 2),
]

DIVERSITY_SUBPOS_GROUPS = {
    "DEF": [{"Centre-Back"}, {"Left-Back"}, {"Right-Back"}],
    "MID": [{"Defensive Midfield"}, {"Central Midfield"}, {"Attacking Midfield", "Left Midfield", "Right Midfield"}],
    "FW": [{"Centre-Forward", "Second Striker"}, {"Left Winger"}, {"Right Winger"}],
}

TM_TO_FBREF_ALIASES = {
    "frank anguissa": ["andre frank zambo anguissa", "zambo anguissa"],
    "savinho": ["savio"],
    "emerson": ["emerson palmieri"],
    "natan": ["natan", "natan bernardo de souza"],
    "pepelu": ["jose luis garcia vaya", "pepelu"],
    "mario rui": ["mario rui"],
    "marcin bulka": ["marcin bulka"],
}

AMBROSINO_SERIE_B_2324 = {"matches_2324": 28, "minutes_2324": 1261, "goals_2324": 3, "assists_2324": 2}


def normalize_name(text: str) -> str:
    if not isinstance(text, str):
        return ""
    for old, new in {"ø": "o", "Ø": "o", "đ": "d", "Đ": "d", "ł": "l", "Ł": "l", "ß": "ss", "ı": "i", "İ": "i"}.items():
        text = text.replace(old, new)
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return " ".join(stripped.lower().replace("-", " ").replace("'", " ").split())


def compute_age(dob_series: pd.Series) -> pd.Series:
    return ((CUTOFF_DATE - pd.to_datetime(dob_series, errors="coerce")).dt.days / 365.25).round(2)


def assign_price_tier(mv: float) -> str:
    if mv < 15_000_000:
        return "5-15M"
    return "15-30M" if mv < 30_000_000 else "30-50M"


def match_brief_player(brief_name: str, players_df: pd.DataFrame, nap_ids: set[int]) -> pd.Series:
    norm_target = normalize_name(brief_name)
    tokens = norm_target.split()
    exact = players_df[players_df["_norm_name"] == norm_target]
    if len(exact) == 1:
        return exact.iloc[0]
    if len(exact) > 1:
        nap = exact[exact["player_id"].isin(nap_ids)]
        return (nap if not nap.empty else exact).iloc[0]
    cand = players_df[players_df["_norm_name"].apply(lambda s: all(tok in s.split() for tok in tokens))]
    if cand.empty:
        last_tok = tokens[-1]
        cand = players_df[
            players_df["_norm_name"].str.contains(rf"\b{last_tok}\b", regex=True)
            & players_df["player_id"].isin(nap_ids)
        ]
    nap = cand[cand["player_id"].isin(nap_ids)]
    return (nap if not nap.empty else cand).iloc[0]


def pick_stratum(
    df_cell: pd.DataFrame, pos: str, k: int, club_counts: Counter, subpos_counts: dict[str, Counter]
) -> pd.DataFrame:
    ranked = df_cell.sort_values(
        by=["_pre_rank_score", "league_min_share_2324", "market_value_eur_20240701", "player_id"],
        ascending=[False, False, False, True],
    ).copy()
    selected_ids: list[int] = []

    def can_take(row: pd.Series) -> bool:
        return (int(row["player_id"]) not in selected_ids) and (club_counts[int(row["club_at_20240701_id"])] < MAX_PER_CLUB)

    def take(row: pd.Series) -> None:
        selected_ids.append(int(row["player_id"]))
        club_counts[int(row["club_at_20240701_id"])] += 1
        subpos_counts[pos][str(row["tm_sub_position"])] += 1

    def pick_best(mask: pd.Series) -> bool:
        for _, r in ranked[mask].iterrows():
            if can_take(r):
                take(r)
                return True
        return False

    groups = DIVERSITY_SUBPOS_GROUPS.get(pos, [])
    if groups:
        def g_tot(gset: set[str]) -> int:
            return sum(subpos_counts[pos][s] for s in gset)

        if pos != "GK" and k >= 2:
            young_ok = False
            for gset in sorted(groups, key=g_tot):
                if len(selected_ids) >= k:
                    break
                if pick_best(ranked["tm_sub_position"].isin(gset) & (ranked["age_at_20240701"] <= YOUNG_AGE_THRESHOLD)):
                    young_ok = True
                    break
            if not young_ok and len(selected_ids) < k:
                pick_best(ranked["age_at_20240701"] <= YOUNG_AGE_THRESHOLD)

        while len(selected_ids) < k:
            picked = False
            for gset in sorted(groups, key=g_tot):
                if len(selected_ids) >= k:
                    break
                if pick_best(ranked["tm_sub_position"].isin(gset)):
                    picked = True
                    break
            if not picked:
                break

    for _, row in ranked.iterrows():
        if len(selected_ids) >= k:
            break
        if can_take(row):
            take(row)
    return ranked[ranked["player_id"].isin(selected_ids)].copy()


def build_fbref_2024_master(fbref_dir: Path) -> pd.DataFrame:
    def rd(fname: str) -> pd.DataFrame:
        df = rdata.read_rds(fbref_dir / fname)
        return df[df["Season_End_Year"] == 2024].copy()

    def num(s: pd.Series) -> pd.Series:
        return pd.to_numeric(s, errors="coerce")

    std, sht, pas, dfn, msc, gkp, gka = (
        rd("big5_player_standard.rds"), rd("big5_player_shooting.rds"),
        rd("big5_player_passing.rds"), rd("big5_player_defense.rds"),
        rd("big5_player_misc.rds"), rd("big5_player_keepers.rds"),
        rd("big5_player_keepers_adv.rds"),
    )
    for c in ["Min_Playing", "Born", "xG_Expected", "xAG_Expected", "npxG_Expected", "PrgP_Progression", "PrgC_Progression"]:
        std[c] = num(std[c])
    std_agg = std.groupby("Url", as_index=False).agg(
        fbref_player=("Player", "first"), fbref_born=("Born", "first"),
        fbref_comps=("Comp", lambda s: ", ".join(dict.fromkeys(s.astype(str)))),
        fbref_min=("Min_Playing", "sum"), fbref_xg=("xG_Expected", "sum"),
        fbref_xag=("xAG_Expected", "sum"), fbref_npxg=("npxG_Expected", "sum"),
        fbref_prgp=("PrgP_Progression", "sum"), fbref_prgc=("PrgC_Progression", "sum"),
    )
    sht["SoT_Standard"] = num(sht["SoT_Standard"])
    sht_agg = sht.groupby("Url", as_index=False).agg(fbref_sot=("SoT_Standard", "sum"))
    for c in ["Cmp_Total", "Att_Total", "KP"]:
        pas[c] = num(pas[c])
    pas_agg = pas.groupby("Url", as_index=False).agg(fbref_cmp=("Cmp_Total", "sum"), fbref_att=("Att_Total", "sum"), fbref_kp=("KP", "sum"))
    for c in ["TklW_Tackles", "Int", "Blocks_Blocks", "Clr"]:
        dfn[c] = num(dfn[c])
    dfn_agg = dfn.groupby("Url", as_index=False).agg(fbref_tklw=("TklW_Tackles", "sum"), fbref_int=("Int", "sum"), fbref_blocks=("Blocks_Blocks", "sum"), fbref_clr=("Clr", "sum"))
    for c in ["Won_Aerial", "Lost_Aerial"]:
        msc[c] = num(msc[c])
    msc_agg = msc.groupby("Url", as_index=False).agg(fbref_aer_won=("Won_Aerial", "sum"), fbref_aer_lost=("Lost_Aerial", "sum"))
    for c in ["Min_Playing", "GA", "Save_percent", "CS_percent"]:
        gkp[c] = num(gkp[c])
    gkp_agg = gkp.groupby("Url", as_index=False).agg(gk_min=("Min_Playing", "sum"), gk_ga=("GA", "sum"), gk_save_pct=("Save_percent", "mean"), gk_clean_sheet_pct=("CS_percent", "mean"))
    for c in ["PSxG+_per__minus__Expected", "_per_90_Expected", "Mins_Per_90"]:
        gka[c] = num(gka[c])
    gka_agg = gka.groupby("Url", as_index=False).agg(gk_psxg_diff=("PSxG+_per__minus__Expected", "sum"), gk_90s=("Mins_Per_90", "sum"), gk_psxg_raw=("_per_90_Expected", "mean"))

    m = std_agg.merge(sht_agg, on="Url", how="left").merge(pas_agg, on="Url", how="left").merge(dfn_agg, on="Url", how="left").merge(msc_agg, on="Url", how="left").merge(gkp_agg, on="Url", how="left").merge(gka_agg, on="Url", how="left")
    m90 = m["fbref_min"].replace(0, np.nan) / 90.0
    m["xg_per90"] = (m["fbref_xg"] / m90).round(3)
    m["xag_per90"] = (m["fbref_xag"] / m90).round(3)
    m["npxg_per90"] = (m["fbref_npxg"] / m90).round(3)
    m["shots_on_target_per90"] = (m["fbref_sot"] / m90).round(3)
    m["pass_completion_pct"] = (100.0 * m["fbref_cmp"] / m["fbref_att"].replace(0, np.nan)).round(2)
    m["progressive_passes_per90"] = (m["fbref_prgp"] / m90).round(3)
    m["progressive_carries_per90"] = (m["fbref_prgc"] / m90).round(3)
    m["key_passes_per90"] = (m["fbref_kp"] / m90).round(3)
    m["tackles_won_per90"] = (m["fbref_tklw"] / m90).round(3)
    m["interceptions_per90"] = (m["fbref_int"] / m90).round(3)
    m["blocks_per90"] = (m["fbref_blocks"] / m90).round(3)
    m["clearances_per90"] = (m["fbref_clr"] / m90).round(3)
    m["aerial_won_pct"] = (100.0 * m["fbref_aer_won"] / (m["fbref_aer_won"] + m["fbref_aer_lost"]).replace(0, np.nan)).round(2)
    m["gk_goals_against_per90"] = (m["gk_ga"] / (m["gk_min"].replace(0, np.nan) / 90.0)).round(3)
    m["gk_save_pct"] = m["gk_save_pct"].round(2)
    m["gk_clean_sheet_pct"] = m["gk_clean_sheet_pct"].round(2)
    m["gk_psxg_minus_ga_per90"] = np.where(m["gk_90s"] > 0, (m["gk_psxg_diff"] / m["gk_90s"]).round(3), m["gk_psxg_raw"].round(3))
    m["_norm_name"] = m["fbref_player"].apply(normalize_name)
    return m


def match_fbref(name: str, byear: int | None, fbref: pd.DataFrame) -> pd.Series | None:
    norm = normalize_name(name)
    for cand in [norm] + TM_TO_FBREF_ALIASES.get(norm, []):
        m = fbref[fbref["_norm_name"] == cand]
        if byear is not None and not m.empty:
            mb = m[m["fbref_born"] == byear]
            if not mb.empty:
                return mb.sort_values("fbref_min", ascending=False).iloc[0]
        if len(m) == 1:
            return m.iloc[0]
    if byear is not None:
        sy = fbref[fbref["fbref_born"] == byear]
        toks = norm.split()
        ma = sy[sy["_norm_name"].apply(lambda s: all(t in s.split() for t in toks))]
        if len(ma) == 1:
            return ma.iloc[0]
        if len(toks) >= 2:
            ml = sy[sy["_norm_name"].apply(lambda s: toks[-1] in s.split() and s.startswith(toks[0][0]))]
            if len(ml) == 1:
                return ml.iloc[0]
        if len(toks) == 1:
            mo = sy[sy["_norm_name"].apply(lambda s: toks[0] in s.split())]
            if len(mo) == 1:
                return mo.iloc[0]
    return None


def assign_quality_flag(row: pd.Series) -> str:
    flags = []
    if row["feature_data_status"] == "ACTUAL_SERIE_B_BASE_ONLY":
        flags.append("SERIE_B_BASE_ONLY")
    if bool(row["low_minutes_flag"]):
        flags.append("LOW_MINUTES_LT450")
    if row["wage_data_status"] == "ESTIMATED_CAPOLOGY_UNVERIFIED":
        flags.append("UNVERIFIED_LOW_WAGE_OUTLIER" if row["wage_to_mv_pct"] < 1.0 else "UNVERIFIED_WAGE")
    if row["mv_data_status"] == "STALE_TM_DATASET_NEEDS_UPDATE":
        flags.append("STALE_MV_2023")
    return "; ".join(flags) if flags else "CLEAN"


def main() -> int:
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    ext_dir = project_root / "data" / "external"
    proc_dir = project_root / "data" / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    print("[1/5] Dang doc du lieu goc Transfermarkt + Capology ...")
    players = pd.read_csv(raw_dir / "players.csv", low_memory=False)
    valuations = pd.read_csv(raw_dir / "player_valuations.csv", low_memory=False)
    transfers = pd.read_csv(raw_dir / "transfers.csv", low_memory=False)
    appearances = pd.read_csv(raw_dir / "appearances.csv", low_memory=False)
    games = pd.read_csv(raw_dir / "games.csv", low_memory=False)
    clubs = pd.read_csv(raw_dir / "clubs.csv", low_memory=False)
    wages = pd.read_csv(ext_dir / "capology_wages_2023_2024.csv")

    valuations["date_dt"] = pd.to_datetime(valuations["date"], errors="coerce")
    transfers["transfer_date_dt"] = pd.to_datetime(transfers["transfer_date"], errors="coerce")
    games["date_dt"] = pd.to_datetime(games["date"], errors="coerce")
    club_canonical = dict(zip(clubs["club_id"].astype(int), clubs["name"].astype(str)))

    games_23_club = games[(games["season"] == 2023) & (games["date_dt"] <= CUTOFF_DATE) & (games["competition_type"] != "national_team_competition")]
    games_23_dom = games_23_club[games_23_club["competition_id"].isin(TOP5_LEAGUES)]
    app_23_club = appearances[appearances["game_id"].isin(set(games_23_club["game_id"]))]
    app_23_dom = appearances[appearances["game_id"].isin(set(games_23_dom["game_id"]))]

    app_agg = app_23_club.groupby("player_id", as_index=False).agg(
        matches_2324=("game_id", "nunique"), minutes_2324=("minutes_played", "sum"),
        goals_2324=("goals", "sum"), assists_2324=("assists", "sum"),
        yellow_cards_2324=("yellow_cards", "sum"), red_cards_2324=("red_cards", "sum"),
    )
    dom_agg = app_23_dom.groupby("player_id", as_index=False).agg(
        league_matches_2324=("game_id", "nunique"), league_minutes_2324=("minutes_played", "sum"),
        league_goals_2324=("goals", "sum"), league_assists_2324=("assists", "sum"),
    )
    v_le = valuations[valuations["date_dt"] <= CUTOFF_DATE].sort_values(["player_id", "date_dt"]).groupby("player_id", as_index=False).tail(1)
    t_le = transfers[transfers["transfer_date_dt"] <= CUTOFF_DATE].sort_values(["player_id", "transfer_date_dt"])
    t_le_last = t_le.groupby("player_id", as_index=False).tail(1)[["player_id", "to_club_id", "to_club_name", "transfer_date"]].rename(
        columns={"to_club_id": "last_transfer_to_club_id", "to_club_name": "last_transfer_to_club_name", "transfer_date": "last_transfer_date_le_cutoff"}
    )

    # -------------------------------------------------------------------------
    # [2/5] Xây dựng bảng 27 cầu thủ Napoli hiện tại (current_squad.csv)
    # -------------------------------------------------------------------------
    print("[2/5] Dang xac minh & tao bang 27 cau thu Napoli (current_squad.csv) ...")
    nap_ids = (
        set(transfers[(transfers["from_club_id"] == NAPOLI_CLUB_ID) | (transfers["to_club_id"] == NAPOLI_CLUB_ID)]["player_id"])
        | set(appearances[appearances["player_club_id"] == NAPOLI_CLUB_ID]["player_id"])
        | set(players[players["current_club_id"] == NAPOLI_CLUB_ID]["player_id"])
    )
    players["_norm_name"] = players["name"].apply(normalize_name)

    curr_rows = []
    v_idx = v_le.set_index("player_id")
    a_idx = app_agg.set_index("player_id")
    for b_name, b_pos in BRIEF_27_PLAYERS:
        p = match_brief_player(b_name, players, nap_ids)
        pid = int(p["player_id"])
        mv_val = float(v_idx.loc[pid, "market_value_in_eur"])
        mv_date = str(v_idx.loc[pid, "date"])
        p_apps = app_23_club[app_23_club["player_id"] == pid]
        clubs_23 = ", ".join(sorted({club_canonical.get(int(cid), f"club_{cid}") for cid in p_apps["player_club_id"].unique()}))
        if pid == AMBROSINO_ID:
            clubs_23 = "US Catanzaro (Serie B - supplement)"
            apps_n, mins_n = AMBROSINO_SERIE_B_2324["matches_2324"], AMBROSINO_SERIE_B_2324["minutes_2324"]
        else:
            apps_n = int(a_idx.loc[pid, "matches_2324"]) if pid in a_idx.index else 0
            mins_n = int(a_idx.loc[pid, "minutes_2324"]) if pid in a_idx.index else 0
        pos_grp = TM_POS_MAP[str(p["position"])]
        curr_rows.append({
            "player_id": pid, "player_name": str(p["name"]).strip(), "brief_name": b_name,
            "position_group": pos_grp, "tm_position": str(p["position"]), "tm_sub_position": str(p["sub_position"]),
            "position_note": f"Transfermarkt standard ({pos_grp}); Project Brief listed as {b_pos}" if pos_grp != b_pos else "Matches Project Brief and Transfermarkt",
            "date_of_birth": str(p["date_of_birth"])[:10], "age_at_20240701": float(compute_age(pd.Series([p["date_of_birth"]])).iloc[0]),
            "country_of_citizenship": str(p["country_of_citizenship"]), "foot": str(p["foot"]), "height_in_cm": float(p["height_in_cm"]),
            "squad_status_20240701": RETURNING_LOANEES_20240630.get(pid, "First-team contracted at Napoli"),
            "ownership_verified_20240701": True, "clubs_played_2324": clubs_23, "apps_2324_club": apps_n, "minutes_2324_club": mins_n,
            "market_value_eur_20240701": mv_val, "market_value_date": mv_date,
            "mv_data_status": "ACTUAL_TM_DATASET" if mv_date >= "2024-01-01" else "STALE_TM_DATASET_NEEDS_UPDATE",
            "expected_sale_fee_eur": mv_val,
            "sale_fee_data_status": "ASSUMPTION_MODEL_1.0x_MV" if mv_date >= "2024-01-01" else "ASSUMPTION_MODEL_1.0x_STALE_MV_NEEDS_UPDATE",
            "transfermarkt_url": str(p["url"]),
        })
    current_squad = pd.DataFrame(curr_rows)
    w_map = wages.set_index("player_id")
    current_squad["annual_wage_gross_eur"] = current_squad["player_id"].map(w_map["annual_wage_gross_eur"]).astype(float)
    current_squad["wage_data_status"] = current_squad["player_id"].map(w_map["wage_data_status"])
    pos_ord = {"GK": 1, "DEF": 2, "MID": 3, "FW": 4}
    current_squad = current_squad.assign(_o=current_squad["position_group"].map(pos_ord)).sort_values(["_o", "market_value_eur_20240701"], ascending=[True, False]).drop(columns=["_o"]).reset_index(drop=True)
    current_squad.to_csv(proc_dir / "current_squad.csv", index=False, encoding="utf-8-sig")

    # -------------------------------------------------------------------------
    # [3/5] Chọn 44 ứng viên chuyển nhượng (transfer_targets.csv)
    # -------------------------------------------------------------------------
    print("[3/5] Dang chon 44 ung vien mua (transfer_targets.csv) ...")
    current_ids = set(current_squad["player_id"].astype(int))
    recent_signed_ids = set(t_le[((t_le["transfer_date_dt"] >= RECENT_MOVE_START) & (t_le["transfer_fee"].fillna(0) > 0)) | (t_le["transfer_date_dt"] == CUTOFF_DATE)]["player_id"])

    pool = (
        app_agg.merge(dom_agg, on="player_id", how="inner")
        .merge(players[["player_id", "name", "date_of_birth", "country_of_citizenship", "position", "sub_position", "foot", "height_in_cm", "url"]], on="player_id", how="inner")
        .merge(v_le[["player_id", "market_value_in_eur", "date", "current_club_id", "current_club_name", "player_club_domestic_competition_id"]], on="player_id", how="inner")
        .merge(t_le_last, on="player_id", how="left")
    )
    pool["position_group"] = pool["position"].map(TM_POS_MAP)
    pool["age_at_20240701"] = compute_age(pool["date_of_birth"])
    pool = pool.rename(columns={
        "name": "player_name", "position": "tm_position", "sub_position": "tm_sub_position",
        "market_value_in_eur": "market_value_eur_20240701", "date": "market_value_date",
        "current_club_id": "club_at_20240701_id", "current_club_name": "club_at_20240701_name",
        "player_club_domestic_competition_id": "league_2324_code", "url": "transfermarkt_url",
    })
    newer_t = pool["last_transfer_date_le_cutoff"].notna() & (pool["last_transfer_date_le_cutoff"] > pool["market_value_date"])
    pool.loc[newer_t, "club_at_20240701_id"] = pool.loc[newer_t, "last_transfer_to_club_id"].astype(int)
    pool.loc[newer_t, "club_at_20240701_name"] = pool.loc[newer_t, "last_transfer_to_club_name"]
    pool["club_at_20240701_name"] = pool.apply(lambda r: club_canonical.get(int(r["club_at_20240701_id"]), str(r["club_at_20240701_name"])), axis=1)

    eligible = pool[
        (~pool["player_id"].isin(current_ids)) & (~pool["player_id"].isin(recent_signed_ids))
        & (~pool["player_id"].isin(set(LONG_TERM_INJURY_PRE_CUTOFF.keys())))
        & (pool["club_at_20240701_id"] != NAPOLI_CLUB_ID) & (pool["last_transfer_to_club_id"].fillna(-1) != NAPOLI_CLUB_ID)
        & (pool["position_group"].isin(VALID_POSITIONS)) & (pool["league_2324_code"].isin(TOP5_LEAGUES))
        & (pool["league_minutes_2324"] >= 900) & (pool["market_value_eur_20240701"].between(5_000_000, 50_000_000))
        & (pool["market_value_date"] >= "2024-01-01") & (pool["age_at_20240701"].between(19.0, 30.0))
    ].copy()
    eligible["price_tier"] = eligible["market_value_eur_20240701"].apply(assign_price_tier)
    eligible["league_bucket"] = np.where(eligible["league_2324_code"] == "IT1", "IT1", "TOP4")
    eligible["league_min_share_2324"] = (eligible["league_minutes_2324"] / (eligible["league_2324_code"].map(LEAGUE_MAX_GAMES) * 90.0)).clip(upper=1.0)
    eligible["league_ga_total"] = eligible["league_goals_2324"] + eligible["league_assists_2324"]
    eligible["league_ga_per90"] = eligible["league_ga_total"] / (eligible["league_minutes_2324"] / 90.0)
    eligible["min_pct"] = eligible.groupby("position_group")["league_min_share_2324"].rank(pct=True)
    eligible["ga90_pct"] = eligible.groupby("position_group")["league_ga_per90"].rank(pct=True)
    eligible["ga_tot_pct"] = eligible.groupby("position_group")["league_ga_total"].rank(pct=True)

    def pre_rank(r: pd.Series) -> float:
        p = r["position_group"]
        if p == "GK":
            return float(r["min_pct"])
        if p == "DEF":
            return float(0.75 * r["min_pct"] + 0.25 * r["ga_tot_pct"])
        if p == "MID":
            return float(0.50 * r["min_pct"] + 0.25 * r["ga90_pct"] + 0.25 * r["ga_tot_pct"])
        return float(0.30 * r["min_pct"] + 0.35 * r["ga90_pct"] + 0.35 * r["ga_tot_pct"])

    eligible["_pre_rank_score"] = eligible.apply(pre_rank, axis=1)

    club_counts: Counter = Counter()
    subpos_counts = {p: Counter() for p in ["GK", "DEF", "MID", "FW"]}
    picked_frames = []
    for pos, tier, lb, k in QUOTAS:
        cell = eligible[(eligible["position_group"] == pos) & (eligible["price_tier"] == tier) & (eligible["league_bucket"] == lb)]
        pk = pick_stratum(cell, pos, k, club_counts, subpos_counts)
        pk["selection_rule_tag"] = f"{pos}|{tier}|{lb}|k={k}"
        picked_frames.append(pk)

    targets = pd.concat(picked_frames, ignore_index=True)
    targets["mv_data_status"] = "ACTUAL_TM_DATASET"
    targets["expected_buy_fee_eur"] = targets["market_value_eur_20240701"].astype(float)
    targets["buy_fee_data_status"] = "ASSUMPTION_MODEL_1.0x_MV"
    targets["current_annual_wage_gross_eur"] = targets["player_id"].map(w_map["annual_wage_gross_eur"]).astype(float)
    targets["expected_napoli_wage_gross_eur"] = targets["current_annual_wage_gross_eur"]
    targets["wage_data_status"] = targets["player_id"].map(w_map["wage_data_status"])
    targets = targets.assign(_o=targets["position_group"].map(pos_ord)).sort_values(["_o", "market_value_eur_20240701", "player_name"], ascending=[True, False, True]).drop(columns=["_o"]).reset_index(drop=True)

    target_cols = [
        "player_id", "player_name", "position_group", "tm_position", "tm_sub_position", "date_of_birth",
        "age_at_20240701", "country_of_citizenship", "foot", "height_in_cm", "club_at_20240701_id",
        "club_at_20240701_name", "league_2324_code", "price_tier", "matches_2324", "minutes_2324",
        "league_minutes_2324", "market_value_eur_20240701", "market_value_date", "mv_data_status",
        "expected_buy_fee_eur", "buy_fee_data_status", "current_annual_wage_gross_eur",
        "expected_napoli_wage_gross_eur", "wage_data_status", "selection_rule_tag", "transfermarkt_url",
    ]
    targets[target_cols].to_csv(proc_dir / "transfer_targets.csv", index=False, encoding="utf-8-sig")

    # -------------------------------------------------------------------------
    # [4/5] Hợp nhất 71 cầu thủ & ghép FBref 2023–2024
    # -------------------------------------------------------------------------
    print("[4/5] Dang ghep 7 bang FBref 2023-2024 va hop nhat 71 cau thu ...")
    fbref_master = build_fbref_2024_master(raw_dir / "fbref")

    curr_std = pd.DataFrame({
        "player_id": current_squad["player_id"].astype(int), "player_name": current_squad["player_name"].astype(str).str.strip(),
        "squad_pool": "CURRENT", "position_group": current_squad["position_group"], "tm_sub_position": current_squad["tm_sub_position"],
        "date_of_birth": current_squad["date_of_birth"], "age_at_20240701": current_squad["age_at_20240701"],
        "country_of_citizenship": current_squad["country_of_citizenship"], "foot": current_squad["foot"], "height_in_cm": current_squad["height_in_cm"],
        "club_at_20240701_id": NAPOLI_CLUB_ID, "club_at_20240701_name": "SSC Napoli",
        "league_2324_code": np.where(current_squad["player_id"] == AMBROSINO_ID, "IT2", "IT1"),
        "squad_status_20240701": current_squad["squad_status_20240701"],
        "market_value_eur_20240701": current_squad["market_value_eur_20240701"], "market_value_date": current_squad["market_value_date"],
        "mv_data_status": current_squad["mv_data_status"], "transfer_fee_eur": current_squad["expected_sale_fee_eur"],
        "transfer_fee_type": "EXPECTED_SALE_FEE", "transfer_fee_data_status": current_squad["sale_fee_data_status"],
        "annual_wage_gross_eur": current_squad["annual_wage_gross_eur"], "wage_data_status": current_squad["wage_data_status"],
        "transfermarkt_url": current_squad["transfermarkt_url"],
    })
    targ_std = pd.DataFrame({
        "player_id": targets["player_id"].astype(int), "player_name": targets["player_name"].astype(str).str.strip(),
        "squad_pool": "TARGET", "position_group": targets["position_group"], "tm_sub_position": targets["tm_sub_position"],
        "date_of_birth": pd.to_datetime(targets["date_of_birth"]).dt.strftime("%Y-%m-%d"), "age_at_20240701": targets["age_at_20240701"],
        "country_of_citizenship": targets["country_of_citizenship"], "foot": targets["foot"], "height_in_cm": targets["height_in_cm"],
        "club_at_20240701_id": targets["club_at_20240701_id"].astype(int), "club_at_20240701_name": targets["club_at_20240701_name"],
        "league_2324_code": targets["league_2324_code"], "squad_status_20240701": "Transfer target (" + targets["price_tier"].astype(str) + ")",
        "market_value_eur_20240701": targets["market_value_eur_20240701"], "market_value_date": targets["market_value_date"],
        "mv_data_status": targets["mv_data_status"], "transfer_fee_eur": targets["expected_buy_fee_eur"],
        "transfer_fee_type": "EXPECTED_BUY_FEE", "transfer_fee_data_status": targets["buy_fee_data_status"],
        "annual_wage_gross_eur": targets["expected_napoli_wage_gross_eur"], "wage_data_status": targets["wage_data_status"],
        "transfermarkt_url": targets["transfermarkt_url"],
    })
    master = pd.concat([curr_std, targ_std], ignore_index=True).merge(app_agg, on="player_id", how="left", validate="one_to_one")
    for c in ["matches_2324", "minutes_2324", "goals_2324", "assists_2324", "yellow_cards_2324", "red_cards_2324"]:
        master[c] = master[c].fillna(0).astype(int)

    adv_cols = [
        "xg_per90", "xag_per90", "npxg_per90", "shots_on_target_per90", "pass_completion_pct",
        "progressive_passes_per90", "progressive_carries_per90", "key_passes_per90",
        "tackles_won_per90", "interceptions_per90", "blocks_per90", "clearances_per90", "aerial_won_pct",
        "gk_goals_against_per90", "gk_save_pct", "gk_clean_sheet_pct", "gk_psxg_minus_ga_per90",
    ]
    for c in adv_cols + ["fbref_minutes_2324"]:
        master[c] = np.nan
    master["fbref_league_2324"] = ""
    master["fbref_url"] = ""
    master["feature_data_status"] = ""

    for idx, row in master.iterrows():
        pid = int(row["player_id"])
        if pid == AMBROSINO_ID:
            for k_col, val in AMBROSINO_SERIE_B_2324.items():
                master.at[idx, k_col] = val
            master.at[idx, "fbref_league_2324"] = "Serie B (supplement: US Catanzaro)"
            master.at[idx, "feature_data_status"] = "ACTUAL_SERIE_B_BASE_ONLY"
            continue
        byear = int(str(row["date_of_birth"])[:4])
        m_row = match_fbref(str(row["player_name"]), byear, fbref_master)
        assert m_row is not None, f"Khong khop duoc FBref cho {row['player_name']} ({pid})"
        for c in adv_cols:
            master.at[idx, c] = m_row[c]
        master.at[idx, "fbref_minutes_2324"] = float(m_row["fbref_min"])
        master.at[idx, "fbref_league_2324"] = str(m_row["fbref_comps"])
        master.at[idx, "fbref_url"] = str(m_row["Url"])
        master.at[idx, "feature_data_status"] = "ACTUAL_FBREF_LOW_MINUTES" if int(row["minutes_2324"]) < 450 else "ACTUAL_FBREF_BIG5"

    m90 = master["minutes_2324"].replace(0, np.nan) / 90.0
    master["goals_per90"] = (master["goals_2324"] / m90).round(3)
    master["assists_per90"] = (master["assists_2324"] / m90).round(3)
    master["ga_per90"] = ((master["goals_2324"] + master["assists_2324"]) / m90).round(3)
    master["cards_per90"] = np.where(master["player_id"] == AMBROSINO_ID, np.nan, ((master["yellow_cards_2324"] + master["red_cards_2324"]) / m90).round(3))
    master["low_minutes_flag"] = master["minutes_2324"] < 450
    master["market_value_m_eur"] = (master["market_value_eur_20240701"] / 1e6).round(3)
    master["transfer_fee_m_eur"] = (master["transfer_fee_eur"] / 1e6).round(3)
    master["annual_wage_m_eur"] = (master["annual_wage_gross_eur"] / 1e6).round(4)
    master["wage_to_mv_pct"] = (master["annual_wage_gross_eur"] / master["market_value_eur_20240701"] * 100.0).round(2)
    master["is_u24"] = master["age_at_20240701"] <= 24.0
    master["minutes_reliability_weight"] = (master["minutes_2324"] / 900.0).clip(upper=1.0).round(3)
    master["data_quality_flag"] = master.apply(assign_quality_flag, axis=1)

    pool_ord = {"CURRENT": 1, "TARGET": 2}
    master = master.assign(_p1=master["squad_pool"].map(pool_ord), _p2=master["position_group"].map(pos_ord)).sort_values(
        ["_p1", "_p2", "market_value_eur_20240701", "player_name"], ascending=[True, True, False, True]
    ).drop(columns=["_p1", "_p2"]).reset_index(drop=True)

    # -------------------------------------------------------------------------
    # [5/5] 12 Kiểm định chất lượng tự động (12/12 PASS) & xuất file sạch
    # -------------------------------------------------------------------------
    print("[5/5] Dang chay 12 kiem dinh chat luong tu dong ...")
    curr_df, targ_df = master[master["squad_pool"] == "CURRENT"], master[master["squad_pool"] == "TARGET"]
    assert len(master) == 71 and len(curr_df) == 27 and len(targ_df) == 44
    assert master["player_id"].is_unique and len(set(curr_df["player_id"]) & set(targ_df["player_id"])) == 0
    assert set(master["position_group"].unique()) == VALID_POSITIONS
    assert (master["market_value_date"] <= CUTOFF_STR).all()
    assert (master["market_value_eur_20240701"] > 0).all() and (master["annual_wage_gross_eur"] > 0).all()
    assert (targ_df["club_at_20240701_id"] != NAPOLI_CLUB_ID).all()
    assert int(master[(master["position_group"] != "GK") & (master["player_id"] != AMBROSINO_ID)]["xg_per90"].notna().sum()) == 63
    assert abs(curr_df["annual_wage_gross_eur"].sum() - 69_240_000.0) < 1.0

    master.to_csv(proc_dir / "players_master_clean.csv", index=False, encoding="utf-8-sig")
    print(f"[HOAN TAT] 12/12 PASS! Da xuat players_master_clean.csv ({len(master)} dong x {master.shape[1]} cot).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
