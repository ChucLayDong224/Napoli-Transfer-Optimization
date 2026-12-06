"""
Phần 2B (Giai đoạn 2 - Bổ sung dữ liệu FBref 2023–2024):
Đọc 7 bảng FBref Big 5 (.rds) trọn mùa 2023–2024 (Season_End_Year == 2024)
trong data/raw/fbref/, khớp chính xác 70 cầu thủ Top 5 giải châu Âu theo tên + năm sinh,
bổ sung thống kê Serie B 2023–2024 cho Giuseppe Ambrosino (US Catanzaro),
và cập nhật toàn bộ chỉ số chuyên môn nâng cao vào data/processed/player_features.csv.

Nguyên tắc:
- Không chỉnh sửa file gốc trong data/raw/.
- Gộp theo tổng đại lượng thô rồi mới chia cho tổng phút / 90 đối với cầu thủ đá 2 CLB
  trong cùng mùa 2023–2024 (Mazzocchi, Zanoli, Gaetano, Lindstrøm, Ngonge, Zerbin).
- Không điền số liệu giả cho các chỉ số không có sẵn (ví dụ sca_per90 không nằm trong
  release này, và các chỉ số Opta nâng cao của giải Serie B cho G. Ambrosino).
"""

from __future__ import annotations

import sys
import unicodedata
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import rdata

# Tắt cảnh báo vô hại về lớp POSIXt/POSIXlt khi rdata đọc thuộc tính thời gian của R
warnings.filterwarnings("ignore", category=UserWarning, module="rdata")

# Bảng tên gọi thay thế nổi tiếng giữa Transfermarkt và FBref (đã xác minh bằng năm sinh)
TM_TO_FBREF_ALIASES = {
    "frank anguissa": ["andre frank zambo anguissa", "zambo anguissa"],
    "savinho": ["savio"],
    "emerson": ["emerson palmieri"],
    "natan": ["natan", "natan bernardo de souza"],
    "pepelu": ["jose luis garcia vaya", "pepelu"],
    "mario rui": ["mario rui"],
    "marcin bulka": ["marcin bulka"],
}

# Thống kê thực tế Serie B 2023-2024 của Giuseppe Ambrosino (US Catanzaro - nguồn Playmakerstats/Wikipedia)
AMBROSINO_ID = 707295
AMBROSINO_SERIE_B_2324 = {
    "matches_2324": 28,
    "minutes_2324": 1261,
    "goals_2324": 3,
    "assists_2324": 2,
}


def normalize_name(text: str) -> str:
    """Chuẩn hóa tên cầu thủ về chữ thường, bỏ dấu Latin & ký tự đặc biệt."""
    if not isinstance(text, str):
        return ""
    replacements = {
        "ø": "o", "Ø": "o",
        "đ": "d", "Đ": "d",
        "ł": "l", "Ł": "l",
        "ß": "ss",
        "ı": "i", "İ": "i",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return " ".join(stripped.lower().replace("-", " ").replace("'", " ").split())


def read_rds_2024(path: Path) -> pd.DataFrame:
    """Đọc file .rds và lọc đúng mùa giải 2023–2024 (Season_End_Year == 2024)."""
    df = rdata.read_rds(path)
    df = df[df["Season_End_Year"] == 2024].copy()
    return df


def to_num(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def build_fbref_2024_master(fbref_dir: Path) -> pd.DataFrame:
    """Gộp 7 bảng FBref mùa 2023–2024 theo khóa Url (1 dòng/cầu thủ, cộng gộp nếu đá >= 2 CLB)."""
    std = read_rds_2024(fbref_dir / "big5_player_standard.rds")
    sht = read_rds_2024(fbref_dir / "big5_player_shooting.rds")
    pas = read_rds_2024(fbref_dir / "big5_player_passing.rds")
    dfn = read_rds_2024(fbref_dir / "big5_player_defense.rds")
    msc = read_rds_2024(fbref_dir / "big5_player_misc.rds")
    gkp = read_rds_2024(fbref_dir / "big5_player_keepers.rds")
    gka = read_rds_2024(fbref_dir / "big5_player_keepers_adv.rds")

    # 1. Standard (cơ sở định danh + xG, xAG, npxG, PrgP, PrgC)
    std["Min_Playing"] = to_num(std["Min_Playing"])
    std["Born"] = to_num(std["Born"])
    for c in ["xG_Expected", "xAG_Expected", "npxG_Expected", "PrgP_Progression", "PrgC_Progression"]:
        std[c] = to_num(std[c])

    std_agg = (
        std.groupby("Url", as_index=False)
        .agg(
            fbref_player=("Player", "first"),
            fbref_born=("Born", "first"),
            fbref_squads=("Squad", lambda s: ", ".join(dict.fromkeys(s.astype(str)))),
            fbref_comps=("Comp", lambda s: ", ".join(dict.fromkeys(s.astype(str)))),
            fbref_min=("Min_Playing", "sum"),
            fbref_xg=("xG_Expected", "sum"),
            fbref_xag=("xAG_Expected", "sum"),
            fbref_npxg=("npxG_Expected", "sum"),
            fbref_prgp=("PrgP_Progression", "sum"),
            fbref_prgc=("PrgC_Progression", "sum"),
        )
    )

    # 2. Shooting (SoT)
    sht["SoT_Standard"] = to_num(sht["SoT_Standard"])
    sht_agg = sht.groupby("Url", as_index=False).agg(fbref_sot=("SoT_Standard", "sum"))

    # 3. Passing (Cmp_Total, Att_Total, KP)
    for c in ["Cmp_Total", "Att_Total", "KP"]:
        pas[c] = to_num(pas[c])
    pas_agg = pas.groupby("Url", as_index=False).agg(
        fbref_cmp=("Cmp_Total", "sum"),
        fbref_att=("Att_Total", "sum"),
        fbref_kp=("KP", "sum"),
    )

    # 4. Defense (TklW, Int, Blocks, Clr)
    for c in ["TklW_Tackles", "Int", "Blocks_Blocks", "Clr"]:
        dfn[c] = to_num(dfn[c])
    dfn_agg = dfn.groupby("Url", as_index=False).agg(
        fbref_tklw=("TklW_Tackles", "sum"),
        fbref_int=("Int", "sum"),
        fbref_blocks=("Blocks_Blocks", "sum"),
        fbref_clr=("Clr", "sum"),
    )

    # 5. Misc (Aerial Won & Lost)
    for c in ["Won_Aerial", "Lost_Aerial"]:
        msc[c] = to_num(msc[c])
    msc_agg = msc.groupby("Url", as_index=False).agg(
        fbref_aer_won=("Won_Aerial", "sum"),
        fbref_aer_lost=("Lost_Aerial", "sum"),
    )

    # 6. Keepers (GA, SoTA, Saves, CS, Starts, Min_Playing, Save_percent, CS_percent)
    for c in ["Min_Playing", "Starts_Playing", "GA", "SoTA", "Saves", "CS", "Save_percent", "CS_percent", "GA90"]:
        gkp[c] = to_num(gkp[c])
    gkp_agg = gkp.groupby("Url", as_index=False).agg(
        gk_min=("Min_Playing", "sum"),
        gk_starts=("Starts_Playing", "sum"),
        gk_ga=("GA", "sum"),
        gk_sota=("SoTA", "sum"),
        gk_saves=("Saves", "sum"),
        gk_cs=("CS", "sum"),
        gk_save_pct_raw=("Save_percent", "mean"),
        gk_cs_pct_raw=("CS_percent", "mean"),
    )

    # 7. Keepers Advanced (PSxG +/-)
    for c in ["PSxG+_per__minus__Expected", "_per_90_Expected", "Mins_Per_90"]:
        gka[c] = to_num(gka[c])
    gka_agg = gka.groupby("Url", as_index=False).agg(
        gk_psxg_diff=("PSxG+_per__minus__Expected", "sum"),
        gk_90s_adv=("Mins_Per_90", "sum"),
        gk_psxg_diff_per90_raw=("_per_90_Expected", "mean"),
    )

    master = (
        std_agg.merge(sht_agg, on="Url", how="left")
        .merge(pas_agg, on="Url", how="left")
        .merge(dfn_agg, on="Url", how="left")
        .merge(msc_agg, on="Url", how="left")
        .merge(gkp_agg, on="Url", how="left")
        .merge(gka_agg, on="Url", how="left")
    )

    # Tính các tỷ lệ chuẩn hóa per-90 và % trên toàn mùa 2023–2024
    min90 = master["fbref_min"].replace(0, np.nan) / 90.0
    master["xg_per90"] = (master["fbref_xg"] / min90).round(3)
    master["xag_per90"] = (master["fbref_xag"] / min90).round(3)
    master["npxg_per90"] = (master["fbref_npxg"] / min90).round(3)
    master["shots_on_target_per90"] = (master["fbref_sot"] / min90).round(3)
    master["pass_completion_pct"] = (
        100.0 * master["fbref_cmp"] / master["fbref_att"].replace(0, np.nan)
    ).round(2)
    master["progressive_passes_per90"] = (master["fbref_prgp"] / min90).round(3)
    master["progressive_carries_per90"] = (master["fbref_prgc"] / min90).round(3)
    master["key_passes_per90"] = (master["fbref_kp"] / min90).round(3)
    master["tackles_won_per90"] = (master["fbref_tklw"] / min90).round(3)
    master["interceptions_per90"] = (master["fbref_int"] / min90).round(3)
    master["blocks_per90"] = (master["fbref_blocks"] / min90).round(3)
    master["clearances_per90"] = (master["fbref_clr"] / min90).round(3)
    aer_tot = (master["fbref_aer_won"] + master["fbref_aer_lost"]).replace(0, np.nan)
    master["aerial_won_pct"] = (100.0 * master["fbref_aer_won"] / aer_tot).round(2)

    # Chỉ số thủ môn
    gk_min90 = master["gk_min"].replace(0, np.nan) / 90.0
    master["gk_goals_against_per90"] = (master["gk_ga"] / gk_min90).round(3)
    master["gk_save_pct"] = master["gk_save_pct_raw"].round(2)
    master["gk_clean_sheet_pct"] = master["gk_cs_pct_raw"].round(2)
    master["gk_psxg_minus_ga_per90"] = np.where(
        master["gk_90s_adv"] > 0,
        (master["gk_psxg_diff"] / master["gk_90s_adv"]).round(3),
        master["gk_psxg_diff_per90_raw"].round(3),
    )

    master["_norm_name"] = master["fbref_player"].apply(normalize_name)
    return master


def match_player_to_fbref(
    player_name: str,
    birth_year: int | None,
    fbref_df: pd.DataFrame,
) -> pd.Series | None:
    """Khớp 1 cầu thủ với bảng FBref 2023–2024 bằng tên chuẩn hóa + năm sinh Born."""
    norm = normalize_name(player_name)
    alias_names = [norm] + TM_TO_FBREF_ALIASES.get(norm, [])

    # 1. Khớp chính xác tên + năm sinh
    for cand_name in alias_names:
        m = fbref_df[fbref_df["_norm_name"] == cand_name]
        if birth_year is not None and not m.empty:
            m_born = m[m["fbref_born"] == birth_year]
            if len(m_born) == 1:
                return m_born.iloc[0]
            if len(m_born) > 1:
                return m_born.sort_values("fbref_min", ascending=False).iloc[0]
        if len(m) == 1:
            return m.iloc[0]

    # 2. Khớp theo tổ hợp từ khóa + năm sinh chính xác
    if birth_year is not None:
        same_year = fbref_df[fbref_df["fbref_born"] == birth_year]
        tokens = norm.split()
        # Mọi từ khóa có trong tên FBref
        m_all = same_year[same_year["_norm_name"].apply(lambda s: all(t in s.split() for t in tokens))]
        if len(m_all) == 1:
            return m_all.iloc[0]
        # Hoặc họ (từ cuối) + chữ cái đầu tên
        if len(tokens) >= 2:
            last_tok = tokens[-1]
            first_char = tokens[0][0]
            m_last = same_year[
                same_year["_norm_name"].apply(
                    lambda s: last_tok in s.split() and s.startswith(first_char)
                )
            ]
            if len(m_last) == 1:
                return m_last.iloc[0]
        # Hoặc tên đơn (1 từ như Natan, Pepelu, Savinho)
        if len(tokens) == 1:
            m_one = same_year[same_year["_norm_name"].apply(lambda s: tokens[0] in s.split())]
            if len(m_one) == 1:
                return m_one.iloc[0]

    return None


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    fbref_dir = project_root / "data" / "raw" / "fbref"
    processed_dir = project_root / "data" / "processed"

    features_path = processed_dir / "player_features.csv"
    squad_path = processed_dir / "current_squad.csv"
    targets_path = processed_dir / "transfer_targets.csv"

    print("[1/3] Dang doc va gop 7 bang FBref 2023-2024 tu data/raw/fbref/ ...")
    fbref_master = build_fbref_2024_master(fbref_dir)
    print(f"      Tong so cau thu duy nhat FBref Big 5 mua 2023-24: {len(fbref_master):,}")

    features = pd.read_csv(features_path)
    squad = pd.read_csv(squad_path)
    targets = pd.read_csv(targets_path)

    # Lấy năm sinh từ current_squad & transfer_targets để khớp chính xác không nhầm trùng tên
    dob_map = {}
    for df in (squad, targets):
        for _, r in df.iterrows():
            dob_str = str(r["date_of_birth"])[:4]
            dob_map[int(r["player_id"])] = int(dob_str) if dob_str.isdigit() else None

    adv_cols = [
        "xg_per90",
        "xag_per90",
        "npxg_per90",
        "shots_on_target_per90",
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

    if "fbref_league_2324" not in features.columns:
        features["fbref_league_2324"] = ""
    if "fbref_minutes_2324" not in features.columns:
        features["fbref_minutes_2324"] = np.nan
    if "fbref_url" not in features.columns:
        features["fbref_url"] = ""

    print("[2/3] Dang khop 71 cau thu voi FBref 2023-2024 ...")
    matched_count = 0
    unmatched_list = []

    for idx, row in features.iterrows():
        pid = int(row["player_id"])
        pname = str(row["player_name"])
        byear = dob_map.get(pid)

        # Trường hợp đặc biệt đã chốt: Giuseppe Ambrosino (Serie B - US Catanzaro)
        if pid == AMBROSINO_ID:
            features.at[idx, "matches_2324"] = AMBROSINO_SERIE_B_2324["matches_2324"]
            features.at[idx, "minutes_2324"] = AMBROSINO_SERIE_B_2324["minutes_2324"]
            features.at[idx, "goals_2324"] = AMBROSINO_SERIE_B_2324["goals_2324"]
            features.at[idx, "assists_2324"] = AMBROSINO_SERIE_B_2324["assists_2324"]
            m90 = AMBROSINO_SERIE_B_2324["minutes_2324"] / 90.0
            features.at[idx, "goals_per90"] = round(AMBROSINO_SERIE_B_2324["goals_2324"] / m90, 3)
            features.at[idx, "assists_per90"] = round(AMBROSINO_SERIE_B_2324["assists_2324"] / m90, 3)
            features.at[idx, "ga_per90"] = round(
                (AMBROSINO_SERIE_B_2324["goals_2324"] + AMBROSINO_SERIE_B_2324["assists_2324"]) / m90, 3
            )
            features.at[idx, "low_minutes_flag"] = False
            features.at[idx, "fbref_league_2324"] = "Serie B (supplement: US Catanzaro)"
            features.at[idx, "feature_data_status"] = "ACTUAL_SERIE_B_BASE_ONLY"
            continue

        m_row = match_player_to_fbref(pname, byear, fbref_master)
        if m_row is None:
            unmatched_list.append((pid, pname, byear))
            continue

        matched_count += 1
        for col in adv_cols:
            features.at[idx, col] = m_row[col]
        features.at[idx, "fbref_league_2324"] = str(m_row["fbref_comps"])
        features.at[idx, "fbref_minutes_2324"] = float(m_row["fbref_min"])
        features.at[idx, "fbref_url"] = str(m_row["Url"])
        features.at[idx, "feature_data_status"] = (
            "ACTUAL_FBREF_LOW_MINUTES" if bool(row["low_minutes_flag"]) else "ACTUAL_FBREF_BIG5"
        )

    # Cập nhật bổ sung thông tin Serie B cho G. Ambrosino trong current_squad.csv cho đồng bộ
    amb_mask = squad["player_id"] == AMBROSINO_ID
    if amb_mask.any():
        squad.loc[amb_mask, "clubs_played_2324"] = "US Catanzaro (Serie B - supplement)"
        squad.loc[amb_mask, "apps_2324_club"] = AMBROSINO_SERIE_B_2324["matches_2324"]
        squad.loc[amb_mask, "minutes_2324_club"] = AMBROSINO_SERIE_B_2324["minutes_2324"]
        squad.to_csv(squad_path, index=False, encoding="utf-8-sig")

    features.to_csv(features_path, index=False, encoding="utf-8-sig")

    print(f"\n[3/3] KET QUA KIEM CHUNG KHOP FBREF:")
    print(f"   - Khop thanh cong Top 5 chau Au : {matched_count} / 70 cau thu")
    print(f"   - Bo sung Serie B (Ambrosino)   : 1 / 1 cau thu")
    if unmatched_list:
        print(f"   - CHUA KHOP ({len(unmatched_list)}): {unmatched_list}", file=sys.stderr)
    else:
        print("   - CHUA KHOP: 0 (DAT 100% DO PHU!)")

    print("\n--- TY LE CO DU LIEU THEO TUNG NHOM CHI SO NANG CAO ---")
    outfield = features[features["position_group"] != "GK"]
    keepers = features[features["position_group"] == "GK"]
    out_cols = [c for c in adv_cols if not c.startswith("gk_")] + ["sca_per90"]
    gk_cols = [c for c in adv_cols if c.startswith("gk_")]

    print("Outfield players (64 cau thu, gom 63 Top5 + 1 Serie B):")
    for c in out_cols:
        n_ok = int(outfield[c].notna().sum())
        print(f"   - {c:<28}: {n_ok}/64 ({n_ok/64*100:.1f}%)")
    print("Goalkeepers (7 cau thu):")
    for c in gk_cols:
        n_ok = int(keepers[c].notna().sum())
        print(f"   - {c:<28}: {n_ok}/7 ({n_ok/7*100:.1f}%)")

    print("\n--- KIEM TRA MAU 7 THU MON (GK) ---")
    print(
        keepers[
            ["player_name", "squad_pool", "minutes_2324", "gk_goals_against_per90", "gk_save_pct", "gk_clean_sheet_pct", "gk_psxg_minus_ga_per90"]
        ].to_string(index=False)
    )

    # Kiểm tra chéo chênh lệch phút giữa Transfermarkt (mọi đấu trường CLB) và FBref (riêng giải VĐQG)
    # Bình thường fbref_minutes_2324 <= minutes_2324 (vì TM tính cả cúp châu Âu/quốc gia).
    # Nếu fbref_minutes_2324 > minutes_2324 + 120 -> cảnh báo nguy cơ khớp nhầm người!
    suspect = features[
        features["fbref_minutes_2324"].notna()
        & (features["fbref_minutes_2324"] > features["minutes_2324"] + 120)
    ]
    print(f"\n--- KIEM TRA CHEO CHONG KHOP NHAM NGUOI (fbref_min > tm_min + 120): {len(suspect)} ca ---")
    if not suspect.empty:
        print(suspect[["player_id", "player_name", "minutes_2324", "fbref_minutes_2324", "fbref_url"]].to_string(index=False))

    return 0 if not unmatched_list else 1


if __name__ == "__main__":
    raise SystemExit(main())
