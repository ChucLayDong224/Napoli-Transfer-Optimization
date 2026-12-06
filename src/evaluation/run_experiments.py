"""
Giai đoạn 7 – Đánh giá kết quả, Phân tích độ nhạy (6 thí nghiệm) & Xuất báo cáo tổng hợp.

Đầu vào: data/processed/players_scored.csv + bộ giải src/optimization/solve_milp.py
Đầu ra gọn sạch trong results/:
  - results/sensitivity_results.xlsx   (1 file Excel gồm 5 sheet: Exp1..Exp5)
  - results/final_results_report.md    (Báo cáo tổng hợp GĐ 6 nghiệm tối ưu + GĐ 7 độ nhạy)
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from optimization.solve_milp import solve_napoli_milp  # noqa: E402

AMBROSINO_ID = 707295
DALLINGA_ID = 538964
OSIMHEN_ID = 401923


def compute_tscore_column(df: pd.DataFrame) -> pd.Series:
    out = pd.Series(index=df.index, dtype=float)
    ref_mask = (df["feature_data_status"] == "ACTUAL_FBREF_BIG5") & (~df["low_minutes_flag"])
    for pos in ["GK", "DEF", "MID", "FW"]:
        idx_pos = df.index[df["position_group"] == pos]
        raw_s = (50.0 + 10.0 * df.loc[idx_pos, "z_role_std"]).clip(0.0, 100.0)
        prior_p20 = float(np.percentile(raw_s.loc[df.loc[idx_pos][ref_mask.loc[idx_pos]].index], 20))
        for idx in idx_pos:
            rs, w = float(raw_s.at[idx]), float(df.at[idx, "minutes_reliability_weight"])
            out.at[idx] = round(rs * 0.75 if int(df.at[idx, "player_id"]) == AMBROSINO_ID else w * rs + (1.0 - w) * prior_p20, 2)
    return out


def pos_str(res: dict) -> str:
    pc = res["pos_counts"]
    return f"{pc['GK']}/{pc['DEF']}/{pc['MID']}/{pc['FW']}"


def kept_flag(res: dict, pid: int) -> str:
    return "N/A" if not res["optimal"] else ("KEEP" if pid in set(res["kept_df"]["player_id"]) else "SELL")


def bought_flag(res: dict, pid: int) -> str:
    return "N/A" if not res["optimal"] else ("BUY" if pid in set(res["bought_df"]["player_id"]) else "NO")


def format_player_table(df_sub: pd.DataFrame) -> list[str]:
    pos_ord = {"GK": 1, "DEF": 2, "MID": 3, "FW": 4}
    sub = df_sub.assign(_o=df_sub["position_group"].map(pos_ord)).sort_values(["_o", "score_final"], ascending=[True, False])
    lines = ["| Tuyến | Cầu thủ | Vai trò | CLB tại 01/07/2024 | Tuổi | Phí (M€) | Lương (M€/năm) | **`Score`** |", "|---|---|---|---|---:|---:|---:|---:|"]
    for _, r in sub.iterrows():
        lines.append(f"| `{r['position_group']}` | {r['player_name']} | `{r['tm_sub_position']}` | {r['club_at_20240701_name']} | {r['age_at_20240701']:.1f} | {r['transfer_fee_m_eur']:.2f} | {r['annual_wage_m_eur']:.2f} | **{r['score_final']:.2f}** |")
    return lines


def main() -> int:
    scored_path = PROJECT_ROOT / "data" / "processed" / "players_scored.csv"
    results_dir = PROJECT_ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    if not scored_path.exists():
        print(f"[LOI] Khong tim thay {scored_path}", file=sys.stderr)
        return 1

    df = pd.read_csv(scored_path)
    df["score_tscore"] = compute_tscore_column(df)
    curr = df[df["squad_pool"] == "CURRENT"]

    # Giải 2 mô hình chuẩn (Base & Realistic <= 8 mua)
    res_base = solve_napoli_milp(df, model_name="Base_MILP", max_buys=None)
    res_real = solve_napoli_milp(df, model_name="Realistic_MILP", max_buys=8)

    # Exp 1: Baselines
    exp1_rows = [{
        "scenario": "0_Current_27 (Truoc CN)", "optimal": True, "squad_size": len(curr),
        "kept_sold_bought": "27 / 0 / 0",
        "pos_mix": f"{(curr['position_group']=='GK').sum()}/{(curr['position_group']=='DEF').sum()}/{(curr['position_group']=='MID').sum()}/{(curr['position_group']=='FW').sum()}",
        "total_score": round(float(curr["score_final"].sum()), 2), "avg_score": round(float(curr["score_final"].mean()), 2),
        "net_spend_m": 0.0, "wage_m": round(float(curr["annual_wage_m_eur"].sum()), 2),
        "u24": int(curr["is_u24"].sum()), "avg_age": round(float(curr["age_at_20240701"].mean()), 2), "osimhen": "KEEP",
    }]
    for label, kw in [
        ("1_NoBuy_TrimOnly (khong U24)", dict(max_buys=0, min_u24=None, max_avg_age=None)),
        ("2_NoBuy_WithU24 (kiem tra kha thi)", dict(max_buys=0, min_u24=6, max_avg_age=26.5)),
        ("3_Realistic_8Buys (Mo hinh 2)", dict(max_buys=8, wage_cap_m_eur=75.0)),
        ("4_Realistic_NoWageCap", dict(max_buys=8, wage_cap_m_eur=999.0)),
        ("5_Base_Unlimited (Mo hinh 1)", dict(max_buys=None, wage_cap_m_eur=75.0)),
        ("6_Base_NoWageCap", dict(max_buys=None, wage_cap_m_eur=999.0)),
    ]:
        r = solve_napoli_milp(df, model_name=label, **kw)
        exp1_rows.append(
            {"scenario": label, "optimal": False, "kept_sold_bought": "INFEASIBLE", "pos_mix": "—", "osimhen": "N/A"}
            if not r["optimal"] else {
                "scenario": label, "optimal": True, "squad_size": r["squad_size"],
                "kept_sold_bought": f"{r['num_kept']} / {r['num_sold']} / {r['num_bought']}",
                "pos_mix": pos_str(r), "total_score": r["total_score"], "avg_score": r["avg_score"],
                "net_spend_m": r["net_spend_m_eur"], "wage_m": r["total_wage_m_eur"],
                "u24": r["u24_count"], "avg_age": r["avg_age"], "osimhen": kept_flag(r, OSIMHEN_ID),
            }
        )
    exp1_df = pd.DataFrame(exp1_rows)

    # Exp 2: Budget Sensitivity
    exp2_rows = []
    for b_val in [0.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0]:
        rr = solve_napoli_milp(df, model_name=f"Real_B{int(b_val)}", budget_m_eur=b_val, max_buys=8)
        rb = solve_napoli_milp(df, model_name=f"Base_B{int(b_val)}", budget_m_eur=b_val, max_buys=None)
        exp2_rows.append({
            "budget_cap_m": b_val, "real_total_score": rr["total_score"], "real_avg_score": rr["avg_score"],
            "real_buys": rr["num_bought"], "real_sells": rr["num_sold"], "real_net_spend_m": rr["net_spend_m_eur"],
            "real_wage_m": rr["total_wage_m_eur"], "real_osimhen": kept_flag(rr, OSIMHEN_ID),
            "base_total_score": rb["total_score"], "base_buys": rb["num_bought"], "base_net_spend_m": rb["net_spend_m_eur"],
        })
    exp2_df = pd.DataFrame(exp2_rows)
    exp2_df["real_marginal_gain"] = exp2_df["real_total_score"].diff().round(2)

    # Exp 3: Wage Sensitivity
    exp3_rows = []
    for w_val in [45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 85.0, 100.0]:
        rr = solve_napoli_milp(df, model_name=f"Real_W{int(w_val)}", wage_cap_m_eur=w_val, max_buys=8)
        rb = solve_napoli_milp(df, model_name=f"Base_W{int(w_val)}", wage_cap_m_eur=w_val, max_buys=None)
        exp3_rows.append({
            "wage_cap_m": w_val, "real_optimal": rr["optimal"], "real_total_score": rr.get("total_score"),
            "real_wage_m": rr.get("total_wage_m_eur"), "real_net_spend_m": rr.get("net_spend_m_eur"),
            "real_osimhen": kept_flag(rr, OSIMHEN_ID), "base_total_score": rb.get("total_score"), "base_wage_m": rb.get("total_wage_m_eur"),
        })
    exp3_df = pd.DataFrame(exp3_rows)

    # Exp 4: Turnover Trade-off
    exp4_rows = []
    for m_val in [2, 4, 6, 7, 8, 10, 12, 15, 20]:
        r = solve_napoli_milp(df, model_name=f"Turnover_M{m_val}", max_buys=m_val)
        exp4_rows.append({
            "max_buys_cap": m_val, "actual_buys": r["num_bought"], "kept": r["num_kept"], "sold": r["num_sold"],
            "total_score": r["total_score"], "avg_score": r["avg_score"], "net_spend_m": r["net_spend_m_eur"],
            "wage_m": r["total_wage_m_eur"], "pos_mix": pos_str(r), "osimhen": kept_flag(r, OSIMHEN_ID),
        })
    exp4_df = pd.DataFrame(exp4_rows)
    exp4_df["gain_vs_prev"] = exp4_df["total_score"].diff().round(2)
    exp4_df["pct_of_unconstrained_max"] = (exp4_df["total_score"] / exp4_df["total_score"].max() * 100.0).round(2)

    # Exp 5: Stress-test & Core Robust Targets
    df_dal = df.copy()
    df_dal.loc[df_dal["player_id"] == DALLINGA_ID, "annual_wage_m_eur"] = 1.50
    stress_specs = [
        ("S0_Baseline (1.0x)", df, dict(max_buys=8)),
        ("S1_HardNegotiation (1.15x/0.90x)", df, dict(max_buys=8, buy_fee_multiplier=1.15, sale_fee_multiplier=0.90)),
        ("S2_VeryHardMarket (1.25x/0.85x)", df, dict(max_buys=8, buy_fee_multiplier=1.25, sale_fee_multiplier=0.85)),
        ("S3_WageInflation20 (+20% wage)", df, dict(max_buys=8, target_wage_multiplier=1.20)),
        ("S4_CombinedStress (1.15/0.90/+20%)", df, dict(max_buys=8, buy_fee_multiplier=1.15, sale_fee_multiplier=0.90, target_wage_multiplier=1.20)),
        ("S5_DallingaWageFix_Real (1.5M)", df_dal, dict(max_buys=8)),
        ("S6_DallingaWageFix_Base (1.5M)", df_dal, dict(max_buys=None)),
    ]
    exp5_rows, robust_cnt, s0_set = [], Counter(), set()
    for label, d_use, kw in stress_specs:
        r = solve_napoli_milp(d_use, model_name=label, **kw)
        b_names = sorted(r["bought_df"]["player_name"].tolist())
        if label.startswith("S0_"):
            s0_set = set(b_names)
        if kw.get("max_buys") == 8:
            robust_cnt.update(b_names)
        exp5_rows.append({
            "scenario": label, "total_score": r["total_score"], "buys": r["num_bought"],
            "net_spend_m": r["net_spend_m_eur"], "wage_m": r["total_wage_m_eur"],
            "osimhen": kept_flag(r, OSIMHEN_ID), "dallinga_bought": bought_flag(r, DALLINGA_ID),
            "overlap_with_S0": f"{len(s0_set & set(b_names))}/8" if kw.get("max_buys") == 8 else "—",
            "bought_list": ", ".join(b_names),
        })
    exp5_df = pd.DataFrame(exp5_rows)

    # Exp 6: Min-Max vs T-score
    r_ts_real = solve_napoli_milp(df, model_name="Real_Tscore", max_buys=8, score_col="score_tscore")
    r_ts_base = solve_napoli_milp(df, model_name="Base_Tscore", max_buys=None, score_col="score_tscore")
    shared = sorted(set(res_real["bought_df"]["player_name"]) & set(r_ts_real["bought_df"]["player_name"]))
    only_mm = sorted(set(res_real["bought_df"]["player_name"]) - set(r_ts_real["bought_df"]["player_name"]))
    only_ts = sorted(set(r_ts_real["bought_df"]["player_name"]) - set(res_real["bought_df"]["player_name"]))

    # Xuất 1 file Excel gọn sạch gồm 5 sheet thay vì 5 file CSV rời rạc
    xlsx_path = results_dir / "sensitivity_results.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        exp1_df.to_excel(writer, sheet_name="Exp1_Baselines", index=False)
        exp2_df.to_excel(writer, sheet_name="Exp2_Budget", index=False)
        exp3_df.to_excel(writer, sheet_name="Exp3_WageCap", index=False)
        exp4_df.to_excel(writer, sheet_name="Exp4_Turnover", index=False)
        exp5_df.to_excel(writer, sheet_name="Exp5_StressTest", index=False)

    # Xuất báo cáo tổng hợp Giai đoạn 6 + Giai đoạn 7 vào 1 file duy nhất results/final_results_report.md
    md = [
        "# Báo cáo Kết quả Tối ưu hóa & Phân tích Độ nhạy (Giai đoạn 6 & 7)",
        "",
        "- **Bộ giải:** Python + Gurobi (`src/optimization/solve_milp.py`) | **Thực nghiệm:** `src/evaluation/run_experiments.py`",
        "- **File số liệu chi tiết:** `results/solution_base_milp.csv`, `results/solution_realistic_milp.csv`, `results/sensitivity_results.xlsx`",
        "",
        "## Phần A – Kết quả Giải tối ưu Gurobi (Giai đoạn 6)",
        "",
        "### 1. So sánh tổng quan: Trước chuyển nhượng vs Mô hình 1 (Base) vs Mô hình 2 (Realistic ≤ 8 mua)",
        "",
        "| Chỉ tiêu | Hiện tại (27 người) | Mô hình 1 – Cơ sở (`Base MILP`) | Mô hình 2 – Thực tế (`≤ 8` mua) |",
        "|---|---:|---:|---:|",
        f"| Quy mô (`23–25`) | 27 | **{res_base['squad_size']}** | **{res_real['squad_size']}** |",
        f"| Cơ cấu `GK/DEF/MID/FW` | `3/9/6/9` | `{pos_str(res_base)}` | `{pos_str(res_real)}` |",
        f"| Giữ / Bán / Mua | `27 / 0 / 0` | `{res_base['num_kept']} / {res_base['num_sold']} / {res_base['num_bought']}` | **`{res_real['num_kept']} / {res_real['num_sold']} / {res_real['num_bought']}`** |",
        f"| **Tổng điểm chuyên môn ($Z^*$)** | `{curr['score_final'].sum():.2f}` | **`{res_base['total_score']:.2f}`** | **`{res_real['total_score']:.2f}`** |",
        f"| **Điểm TB / cầu thủ** | `{curr['score_final'].mean():.2f}` | **`{res_base['avg_score']:.2f}`** | **`{res_real['avg_score']:.2f}`** |",
        f"| Tổng mua / Tổng bán (M€) | `0 / 0` | `{res_base['buy_spend_m_eur']:.2f} / {res_base['sale_rev_m_eur']:.2f}` | `{res_real['buy_spend_m_eur']:.2f} / {res_real['sale_rev_m_eur']:.2f}` |",
        f"| **Chi ròng** (≤ 120M€) | `0.00` | **`{res_base['net_spend_m_eur']:.2f}`** | **`{res_real['net_spend_m_eur']:.2f}`** |",
        f"| **Quỹ lương Gross** (≤ 75M€/năm) | `{curr['annual_wage_m_eur'].sum():.2f}` | **`{res_base['total_wage_m_eur']:.2f}`** | **`{res_real['total_wage_m_eur']:.2f}`** |",
        f"| U24 (≥ 6) / Tuổi TB (≤ 26.5) | `5` / `26.70` | `{res_base['u24_count']}` / `{res_base['avg_age']:.2f}` | `{res_real['u24_count']}` / `{res_real['avg_age']:.2f}` |",
        f"| Thời gian giải / `MIPGap` | — | `{res_base['runtime_sec']:.4f}s` / `0.00%` | `{res_real['runtime_sec']:.4f}s` / `0.00%` |",
        "",
        "### 2. Phương án khuyến nghị – Mô hình 2 (Thực tế, mua tối đa 8 tân binh)",
        "",
        f"#### Danh sách MUA MỚI (`BUY` — {res_real['num_bought']} cầu thủ, tổng chi `{res_real['buy_spend_m_eur']:.2f}M€`)",
        "",
    ] + format_player_table(res_real["bought_df"]) + [
        "",
        f"#### Danh sách BÁN ĐI (`SELL` — {res_real['num_sold']} cầu thủ, tổng thu `{res_real['sale_rev_m_eur']:.2f}M€`)",
        "",
    ] + format_player_table(res_real["sold_df"]) + [
        "",
        f"#### Danh sách GIỮ LẠI (`KEEP` — {res_real['num_kept']} cầu thủ)",
        "",
    ] + format_player_table(res_real["kept_df"]) + [
        "",
        "### 3. Phương án tham chiếu – Mô hình 1 (Cơ sở – không giới hạn số lượt mua)",
        f"- **MUA ({res_base['num_bought']}):** " + ", ".join(res_base["bought_df"].sort_values("score_final", ascending=False)["player_name"].tolist()),
        f"- **BÁN ({res_base['num_sold']}):** " + ", ".join(res_base["sold_df"].sort_values("score_final", ascending=True)["player_name"].tolist()),
        f"- **GIỮ ({res_base['num_kept']}):** " + ", ".join(res_base["kept_df"].sort_values("score_final", ascending=False)["player_name"].tolist()),
        "*(Chi tiết từng cầu thủ của Mô hình 1 xem tại `results/solution_base_milp.csv`.)*",
        "",
        "---",
        "",
        "## Phần B – Thực nghiệm & Phân tích Độ nhạy (Giai đoạn 7)",
        "",
        "### 1. Thí nghiệm 1 – Đối chiếu Baseline & Kiểm định khả thi",
        "",
        "| Kịch bản | Giữ / Bán / Mua | Cơ cấu | Tổng điểm $Z^*$ | Chi ròng (M€) | Quỹ lương (M€) | Osimhen |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for _, r in exp1_df.iterrows():
        if not r["optimal"]:
            md.append(f"| `{r['scenario']}` | **INFEASIBLE** | — | — | — | — | — |")
        else:
            md.append(f"| `{r['scenario']}` | `{r['kept_sold_bought']}` | `{r['pos_mix']}` | **{r['total_score']:.2f}** | {r['net_spend_m']:.2f} | {r['wage_m']:.2f} | `{r['osimhen']}` |")

    md.extend([
        "",
        "### 2. Thí nghiệm 2 – Độ nhạy Ngân sách chuyển nhượng ($B = 0 \\dots 180$M€)",
        "",
        "| Trần $B$ (M€) | MH2 $Z^*$ | Tăng cận biên | Chi ròng (M€) | Quỹ lương (M€) | Osimhen | MH1 (Base) $Z^*$ |",
        "|---:|---:|---:|---:|---:|---|---:|",
    ])
    for _, r in exp2_df.iterrows():
        mg = "—" if pd.isna(r["real_marginal_gain"]) else f"+{r['real_marginal_gain']:.2f}"
        md.append(f"| **{r['budget_cap_m']:.0f}** | **{r['real_total_score']:.2f}** | {mg} | {r['real_net_spend_m']:.2f} | {r['real_wage_m']:.2f} | `{r['real_osimhen']}` | {r['base_total_score']:.2f} |")

    md.extend([
        "",
        "### 3. Thí nghiệm 3 – Độ nhạy Quỹ lương Gross ($W_{\\max} = 45 \\dots 100$M€/năm) *(Đóng góp trọng tâm)*",
        "",
        "| Trần $W_{\\max}$ (M€) | MH2 $Z^*$ | Lương thực (M€) | Chi ròng (M€) | Osimhen | MH1 $Z^*$ |",
        "|---:|---:|---:|---:|---|---:|",
    ])
    for _, r in exp3_df.iterrows():
        md.append(f"| **{r['wage_cap_m']:.0f}** | **{r['real_total_score']:.2f}** | {r['real_wage_m']:.2f} | {r['real_net_spend_m']:.2f} | `{r['real_osimhen']}` | {r['base_total_score']:.2f} |")

    md.extend([
        "",
        "### 4. Thí nghiệm 4 – Đánh đổi Biến động đội hình ($M_{\\max} = 2 \\dots 20$ tân binh)",
        "",
        "| Trần mua $M_{\\max}$ | Mua thực | Tổng điểm $Z^*$ | % cực đại tự do | Chi ròng (M€) | Lương (M€) | Osimhen |",
        "|---:|---:|---:|---:|---:|---:|---|",
    ])
    for _, r in exp4_df.iterrows():
        md.append(f"| **{int(r['max_buys_cap'])}** | {int(r['actual_buys'])} | **{r['total_score']:.2f}** | {r['pct_of_unconstrained_max']:.1f}% | {r['net_spend_m']:.2f} | {r['wage_m']:.2f} | `{r['osimhen']}` |")

    md.extend([
        "",
        "### 5. Thí nghiệm 5 – Stress-test Thị trường & Nhóm 6 Tân binh Cốt lõi Bền vững",
        "",
        "| Kịch bản | Tổng điểm $Z^*$ | Chi ròng (M€) | Lương (M€) | Osimhen | Dallinga? | Trùng S0 |",
        "|---|---:|---:|---:|---|---|---|",
    ])
    for _, r in exp5_df.iterrows():
        md.append(f"| `{r['scenario']}` | **{r['total_score']:.2f}** | {r['net_spend_m']:.2f} | {r['wage_m']:.2f} | `{r['osimhen']}` | `{r['dallinga_bought']}` | `{r['overlap_with_S0']}` |")

    md.extend([
        "",
        "- **6 tân binh xuất hiện `6/6` kịch bản (100% bền vững):** " + ", ".join(nm for nm, c in robust_cnt.most_common() if c == 6),
        "- **Tần suất đầy đủ:** " + ", ".join(f"{nm} ({c}/6)" for nm, c in robust_cnt.most_common()),
        "",
        "### 6. Thí nghiệm 6 – Độ nhạy Phương pháp chấm điểm (`Min-Max` vs `T-score`)",
        f"- **Mô hình 2 (`≤ 8` mua):** Trùng khớp **`{len(shared)} / 8` tân binh (`{len(shared)/8*100:.1f}%`)**: {', '.join(shared)}.",
        f"- **Khác biệt duy nhất:** `Min-Max` chọn `{', '.join(only_mm)}` (cơ cấu `{pos_str(res_real)}`); `T-score` chọn `{', '.join(only_ts)}` (cơ cấu `{pos_str(r_ts_real)}`).",
        f"- **Tổng điểm T-score:** MH2 = `{r_ts_real['total_score']:.2f}` | MH1 = `{r_ts_base['total_score']:.2f}`.",
    ])

    report_path = results_dir / "final_results_report.md"
    report_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[HOAN TAT] Da xuat:\n- {xlsx_path}\n- {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
