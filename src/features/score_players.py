"""
Giai đoạn 4 – Chấm điểm chuyên môn cầu thủ theo vai trò (Cách B + Min-Max [0, 100]).

Đầu vào: data/processed/players_master_clean.csv (71 cầu thủ)
Đầu ra:  data/processed/players_scored.csv       (71 cầu thủ, có cột score_final thang 0–100)
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd

AMBROSINO_ID = 707295
SERIE_B_ADJUSTMENT_FACTOR = 0.75
Z_CLIP = 2.5


def assign_role_group(row: pd.Series) -> str:
    pos, sub = str(row["position_group"]), str(row["tm_sub_position"])
    if pos == "GK":
        return "GK"
    if pos == "DEF":
        return "DEF_CB" if sub == "Centre-Back" else "DEF_FB"
    if pos == "MID":
        return "MID_DM_CM" if sub in ("Defensive Midfield", "Central Midfield") else "MID_AM_RM"
    if pos == "FW":
        return "FW_CF" if sub in ("Centre-Forward", "Second Striker") else "FW_WINGER"
    raise ValueError(f"Vi tri khong hop le: {pos} / {sub}")


ROLE_WEIGHTS: dict[str, dict[str, float]] = {
    "GK": {"gk_psxg_minus_ga_per90": 0.35, "gk_save_pct": 0.30, "gk_goals_against_per90": -0.20, "gk_clean_sheet_pct": 0.15},
    "DEF_CB": {"tackles_won_per90": 0.20, "interceptions_per90": 0.20, "blocks_per90": 0.15, "clearances_per90": 0.15, "aerial_won_pct": 0.15, "pass_completion_pct": 0.10, "progressive_passes_per90": 0.05},
    "DEF_FB": {"tackles_won_per90": 0.20, "interceptions_per90": 0.15, "blocks_per90": 0.10, "progressive_passes_per90": 0.15, "progressive_carries_per90": 0.15, "xag_per90": 0.15, "key_passes_per90": 0.10},
    "MID_DM_CM": {"pass_completion_pct": 0.20, "progressive_passes_per90": 0.20, "progressive_carries_per90": 0.15, "tackles_won_per90": 0.15, "interceptions_per90": 0.15, "xag_per90": 0.10, "key_passes_per90": 0.05},
    "MID_AM_RM": {"xag_per90": 0.25, "key_passes_per90": 0.20, "npxg_per90": 0.15, "progressive_carries_per90": 0.15, "progressive_passes_per90": 0.15, "pass_completion_pct": 0.10},
    "FW_CF": {"npxg_per90": 0.30, "goals_per90": 0.25, "shots_on_target_per90": 0.20, "xag_per90": 0.10, "assists_per90": 0.05, "aerial_won_pct": 0.10},
    "FW_WINGER": {"npxg_per90": 0.20, "goals_per90": 0.15, "shots_on_target_per90": 0.10, "xag_per90": 0.20, "assists_per90": 0.10, "key_passes_per90": 0.10, "progressive_carries_per90": 0.15},
}


def main() -> int:
    project_root = Path(__file__).resolve().parents[2]
    proc_dir = project_root / "data" / "processed"
    clean_path = proc_dir / "players_master_clean.csv"
    if not clean_path.exists():
        print(f"[LOI] Khong tim thay {clean_path}. Hay chay src/data/prepare_dataset.py truoc.", file=sys.stderr)
        return 1

    for role, wmap in ROLE_WEIGHTS.items():
        assert abs(sum(abs(v) for v in wmap.values()) - 1.0) < 1e-9, f"Tong trong so {role} != 1.0"

    df = pd.read_csv(clean_path)
    df["role_group"] = df.apply(assign_role_group, axis=1)
    ref_mask = (df["feature_data_status"] == "ACTUAL_FBREF_BIG5") & (~df["low_minutes_flag"])

    for c in ["z_composite_raw", "z_role_std", "score_raw_minmax", "score_prior_p20", "score_final"]:
        df[c] = np.nan
    df["scoring_method_note"] = ""

    # Bước 1 & 2: Z-score có trọng số trong từng vai trò -> chuẩn hóa theo vai trò
    for role, wmap in ROLE_WEIGHTS.items():
        role_all = df.index[df["role_group"] == role]
        role_ref = df[(df["role_group"] == role) & ref_mask]
        stats = {}
        for col in wmap:
            vals = role_ref[col].dropna()
            sd = float(vals.std(ddof=0))
            stats[col] = (float(vals.mean()), sd if (sd > 0 and not np.isnan(sd)) else 1.0)

        for idx in role_all:
            if int(df.at[idx, "player_id"]) == AMBROSINO_ID:
                continue
            tot_z, tot_w, partial = 0.0, 0.0, False
            for col, wt in wmap.items():
                val = df.at[idx, col]
                if pd.isna(val):
                    partial = True
                    continue
                mu, sd = stats[col]
                z = float(np.clip((1.0 if wt >= 0 else -1.0) * (float(val) - mu) / sd, -Z_CLIP, Z_CLIP))
                tot_z += abs(wt) * z
                tot_w += abs(wt)
            df.at[idx, "z_composite_raw"] = tot_z / tot_w if tot_w > 0 else 0.0
            df.at[idx, "scoring_method_note"] = (
                "PARTIAL_METRICS_WITH_SHRINKAGE" if partial
                else ("FULL_METRICS_WITH_SHRINKAGE" if df.at[idx, "minutes_reliability_weight"] < 1.0 else "FULL_METRICS_TOP5")
            )

        ref_z = df.loc[(df["role_group"] == role) & ref_mask, "z_composite_raw"].dropna()
        z_mu, z_sd = float(ref_z.mean()), float(ref_z.std(ddof=0))
        z_sd = z_sd if (z_sd > 0 and not np.isnan(z_sd)) else 1.0
        for idx in role_all:
            if pd.notna(df.at[idx, "z_composite_raw"]):
                df.at[idx, "z_role_std"] = (df.at[idx, "z_composite_raw"] - z_mu) / z_sd

    # Xử lý riêng Giuseppe Ambrosino (Serie B): fallback từ goals_per90 (75%) + assists_per90 (25%)
    amb_idxs = df.index[df["player_id"] == AMBROSINO_ID].tolist()
    if amb_idxs:
        amb_idx = amb_idxs[0]
        cf_ref = df[(df["role_group"] == "FW_CF") & ref_mask]
        g_mu, g_sd = float(cf_ref["goals_per90"].mean()), float(cf_ref["goals_per90"].std(ddof=0))
        a_mu, a_sd = float(cf_ref["assists_per90"].mean()), float(cf_ref["assists_per90"].std(ddof=0))
        z_g = float(np.clip((float(df.at[amb_idx, "goals_per90"]) - g_mu) / g_sd, -Z_CLIP, Z_CLIP))
        z_a = float(np.clip((float(df.at[amb_idx, "assists_per90"]) - a_mu) / a_sd, -Z_CLIP, Z_CLIP))
        cf_base = 0.75 * ((cf_ref["goals_per90"] - g_mu) / g_sd).clip(-Z_CLIP, Z_CLIP) + 0.25 * ((cf_ref["assists_per90"] - a_mu) / a_sd).clip(-Z_CLIP, Z_CLIP)
        amb_raw = 0.75 * z_g + 0.25 * z_a
        df.at[amb_idx, "z_composite_raw"] = amb_raw
        df.at[amb_idx, "z_role_std"] = (amb_raw - float(cf_base.mean())) / float(cf_base.std(ddof=0))
        df.at[amb_idx, "scoring_method_note"] = f"SERIE_B_BASE_FALLBACK_x{SERIE_B_ADJUSTMENT_FACTOR}"

    # Bước 3 & 4: Min-Max [0, 100] theo 4 tuyến chính + co giãn mẫu nhỏ (< 900p) + hệ số Serie B
    for pos in ["GK", "DEF", "MID", "FW"]:
        pos_all = df.index[df["position_group"] == pos]
        pos_ref_z = df.loc[(df["position_group"] == pos) & ref_mask, "z_role_std"].dropna()
        z_min, z_max = float(pos_ref_z.min()), float(pos_ref_z.max())
        span = (z_max - z_min) if z_max > z_min else 1.0

        for idx in pos_all:
            df.at[idx, "score_raw_minmax"] = round(float(np.clip((float(df.at[idx, "z_role_std"]) - z_min) / span * 100.0, 0.0, 100.0)), 2)

        prior = float(np.percentile(df.loc[(df["position_group"] == pos) & ref_mask, "score_raw_minmax"], 20))
        for idx in pos_all:
            raw_s, w = float(df.at[idx, "score_raw_minmax"]), float(df.at[idx, "minutes_reliability_weight"])
            df.at[idx, "score_prior_p20"] = round(prior, 2)
            df.at[idx, "score_final"] = round(raw_s * SERIE_B_ADJUSTMENT_FACTOR if int(df.at[idx, "player_id"]) == AMBROSINO_ID else w * raw_s + (1.0 - w) * prior, 2)

    df["pos_rank"] = df.groupby("position_group")["score_final"].rank(ascending=False, method="min").astype(int)
    df["score_per_m_fee"] = (df["score_final"] / df["transfer_fee_m_eur"]).round(2)
    df["score_per_m_wage"] = (df["score_final"] / df["annual_wage_m_eur"]).round(2)
    df["z_composite_raw"] = df["z_composite_raw"].round(4)
    df["z_role_std"] = df["z_role_std"].round(4)

    assert df["score_final"].notna().all() and df["score_final"].between(0.0, 100.0).all()
    out_path = proc_dir / "players_scored.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"[HOAN TAT] Da xuat {out_path} ({len(df)} cau thu, thang diem 0-100).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
