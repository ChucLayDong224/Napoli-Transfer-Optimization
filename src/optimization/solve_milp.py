"""
Giai đoạn 6 – Mô hình & Bộ giải MILP (0-1 ILP) bằng Python + Gurobi.

Triển khai theo đặc tả tại docs/milp_model_and_scoring.md:
  - Mô hình 1 (Base_MILP): R1..R7 (logic giữ/bán, ngân sách <= 120M€, quỹ lương <= 75M€/năm,
    quy mô 23–25, cơ cấu GK/DEF/MID/FW, U24 >= 6, tuổi TB <= 26.5).
  - Mô hình 2 (Realistic_MILP): R1..R7 + R8 (mua mới tối đa 8 tân binh).

Đầu vào: data/processed/players_scored.csv
Đầu ra:  results/solution_base_milp.csv, results/solution_realistic_milp.csv
"""

from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd
import gurobipy as gp
from gurobipy import GRB

DEFAULT_POS_BOUNDS: dict[str, tuple[int, int]] = {
    "GK": (2, 3),
    "DEF": (7, 9),
    "MID": (6, 9),
    "FW": (4, 6),
}


def solve_napoli_milp(
    df: pd.DataFrame,
    model_name: str = "Base_MILP",
    budget_m_eur: float = 120.0,
    wage_cap_m_eur: float = 75.0,
    squad_min: int = 23,
    squad_max: int = 25,
    pos_bounds: dict[str, tuple[int, int]] | None = None,
    min_u24: int | None = 6,
    max_avg_age: float | None = 26.5,
    max_buys: int | None = None,
    buy_fee_multiplier: float = 1.0,
    sale_fee_multiplier: float = 1.0,
    target_wage_multiplier: float = 1.0,
    score_col: str = "score_final",
    verbose: bool = False,
) -> dict:
    """Xây dựng và giải bài toán tối ưu chuyển nhượng 0-1 ILP bằng Gurobi."""
    if pos_bounds is None:
        pos_bounds = DEFAULT_POS_BOUNDS

    curr = df[df["squad_pool"] == "CURRENT"].copy().reset_index(drop=True)
    targ = df[df["squad_pool"] == "TARGET"].copy().reset_index(drop=True)

    I = curr["player_id"].astype(int).tolist()
    J = targ["player_id"].astype(int).tolist()

    S_i = dict(zip(curr["player_id"].astype(int), curr[score_col].astype(float)))
    S_j = dict(zip(targ["player_id"].astype(int), targ[score_col].astype(float)))
    R_i = dict(zip(curr["player_id"].astype(int), curr["transfer_fee_m_eur"].astype(float) * sale_fee_multiplier))
    C_j = dict(zip(targ["player_id"].astype(int), targ["transfer_fee_m_eur"].astype(float) * buy_fee_multiplier))
    W_i = dict(zip(curr["player_id"].astype(int), curr["annual_wage_m_eur"].astype(float)))
    W_j = dict(zip(targ["player_id"].astype(int), targ["annual_wage_m_eur"].astype(float) * target_wage_multiplier))
    A_i = dict(zip(curr["player_id"].astype(int), curr["age_at_20240701"].astype(float)))
    A_j = dict(zip(targ["player_id"].astype(int), targ["age_at_20240701"].astype(float)))
    pos_i = dict(zip(curr["player_id"].astype(int), curr["position_group"].astype(str)))
    pos_j = dict(zip(targ["player_id"].astype(int), targ["position_group"].astype(str)))
    u24_i = set(curr[curr["is_u24"] == True]["player_id"].astype(int))
    u24_j = set(targ[targ["is_u24"] == True]["player_id"].astype(int))

    with gp.Env(empty=True) as env:
        env.setParam("OutputFlag", 1 if verbose else 0)
        env.start()
        model = gp.Model(model_name, env=env)

        k = model.addVars(I, vtype=GRB.BINARY, name="keep")
        s = model.addVars(I, vtype=GRB.BINARY, name="sell")
        b = model.addVars(J, vtype=GRB.BINARY, name="buy")

        model.setObjective(
            gp.quicksum(S_i[i] * k[i] for i in I) + gp.quicksum(S_j[j] * b[j] for j in J),
            GRB.MAXIMIZE,
        )

        # R1–R8
        model.addConstrs((k[i] + s[i] == 1 for i in I), name="R1_keep_or_sell")
        model.addConstr(gp.quicksum(C_j[j] * b[j] for j in J) - gp.quicksum(R_i[i] * s[i] for i in I) <= budget_m_eur, name="R2_budget")
        model.addConstr(gp.quicksum(W_i[i] * k[i] for i in I) + gp.quicksum(W_j[j] * b[j] for j in J) <= wage_cap_m_eur, name="R3_wage")
        total_squad = gp.quicksum(k[i] for i in I) + gp.quicksum(b[j] for j in J)
        model.addConstr(total_squad >= squad_min, name="R4a_squad_min")
        model.addConstr(total_squad <= squad_max, name="R4b_squad_max")
        for p, (lp, up) in pos_bounds.items():
            p_expr = gp.quicksum(k[i] for i in I if pos_i[i] == p) + gp.quicksum(b[j] for j in J if pos_j[j] == p)
            model.addConstr(p_expr >= lp, name=f"R5_min_{p}")
            model.addConstr(p_expr <= up, name=f"R5_max_{p}")
        if min_u24 is not None:
            model.addConstr(gp.quicksum(k[i] for i in I if i in u24_i) + gp.quicksum(b[j] for j in J if j in u24_j) >= min_u24, name="R6a_min_u24")
        if max_avg_age is not None:
            model.addConstr(gp.quicksum((A_i[i] - max_avg_age) * k[i] for i in I) + gp.quicksum((A_j[j] - max_avg_age) * b[j] for j in J) <= 0.0, name="R6b_max_age")
        if max_buys is not None:
            model.addConstr(gp.quicksum(b[j] for j in J) <= max_buys, name="R8_max_buys")

        model.optimize()
        if model.Status != GRB.OPTIMAL:
            return {"model_name": model_name, "status": model.Status, "optimal": False, "runtime_sec": float(model.Runtime)}

        kept_ids = [i for i in I if k[i].X > 0.5]
        sold_ids = [i for i in I if s[i].X > 0.5]
        bought_ids = [j for j in J if b[j].X > 0.5]

        kept_df = curr[curr["player_id"].isin(kept_ids)].copy().assign(decision="KEEP")
        sold_df = curr[curr["player_id"].isin(sold_ids)].copy().assign(decision="SELL")
        bought_df = targ[targ["player_id"].isin(bought_ids)].copy().assign(decision="BUY")
        final_df = pd.concat([kept_df, bought_df], ignore_index=True)

        total_score = float(final_df[score_col].sum())
        buy_spend = float(sum(C_j[j] for j in bought_ids))
        sale_rev = float(sum(R_i[i] for i in sold_ids))
        net_spend = buy_spend - sale_rev
        total_wage = float(sum(W_i[i] for i in kept_ids) + sum(W_j[j] for j in bought_ids))
        squad_size = len(final_df)
        u24_count = int(final_df["is_u24"].sum())
        avg_age = float(final_df["age_at_20240701"].mean())
        pos_counts = final_df["position_group"].value_counts().reindex(["GK", "DEF", "MID", "FW"], fill_value=0).to_dict()

        # Kiểm định hậu nghiệm độc lập toàn bộ ràng buộc
        eps = 1e-6
        assert abs(total_score - float(model.ObjVal)) < 1e-4
        assert len(kept_ids) + len(sold_ids) == len(I) and not (set(kept_ids) & set(sold_ids))
        assert net_spend <= budget_m_eur + eps and total_wage <= wage_cap_m_eur + eps
        assert squad_min <= squad_size <= squad_max
        for p, (lp, up) in pos_bounds.items():
            assert lp <= pos_counts[p] <= up
        if min_u24 is not None:
            assert u24_count >= min_u24
        if max_avg_age is not None:
            assert avg_age <= max_avg_age + eps
        if max_buys is not None:
            assert len(bought_ids) <= max_buys

        return {
            "model_name": model_name, "status": model.Status, "optimal": True,
            "mip_gap": float(model.MIPGap), "runtime_sec": float(model.Runtime),
            "num_vars": int(model.NumVars), "num_constrs": int(model.NumConstrs),
            "total_score": round(total_score, 2), "avg_score": round(total_score / squad_size, 2),
            "squad_size": squad_size, "num_kept": len(kept_ids), "num_sold": len(sold_ids), "num_bought": len(bought_ids),
            "buy_spend_m_eur": round(buy_spend, 2), "sale_rev_m_eur": round(sale_rev, 2),
            "net_spend_m_eur": round(net_spend, 2), "budget_slack_m_eur": round(budget_m_eur - net_spend, 2),
            "total_wage_m_eur": round(total_wage, 2), "wage_slack_m_eur": round(wage_cap_m_eur - total_wage, 2),
            "u24_count": u24_count, "avg_age": round(avg_age, 2), "pos_counts": pos_counts,
            "kept_df": kept_df, "sold_df": sold_df, "bought_df": bought_df, "final_squad_df": final_df,
        }


def main() -> int:
    project_root = Path(__file__).resolve().parents[2]
    scored_path = project_root / "data" / "processed" / "players_scored.csv"
    results_dir = project_root / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    if not scored_path.exists():
        print(f"[LOI] Khong tim thay {scored_path}. Hay chay src/features/score_players.py truoc.", file=sys.stderr)
        return 1

    df = pd.read_csv(scored_path)
    res_base = solve_napoli_milp(df, model_name="Base_MILP", max_buys=None)
    res_real = solve_napoli_milp(df, model_name="Realistic_MILP", max_buys=8)

    out_cols = [
        "player_id", "player_name", "squad_pool", "decision", "position_group", "tm_sub_position",
        "club_at_20240701_name", "age_at_20240701", "is_u24", "transfer_fee_m_eur",
        "annual_wage_m_eur", "score_final", "data_quality_flag",
    ]
    for res, fname in [(res_base, "solution_base_milp.csv"), (res_real, "solution_realistic_milp.csv")]:
        pd.concat([res["kept_df"], res["sold_df"], res["bought_df"]], ignore_index=True)[out_cols].to_csv(
            results_dir / fname, index=False, encoding="utf-8-sig"
        )
        print(f"[OPTIMAL] {res['model_name']}: Z*={res['total_score']:.2f} | Giu/Ban/Mua={res['num_kept']}/{res['num_sold']}/{res['num_bought']} | Net={res['net_spend_m_eur']:.2f}M | Luong={res['total_wage_m_eur']:.2f}M")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
