"""
Phần 1 (Bổ sung dữ liệu Giai đoạn 2):
Ghép dữ liệu lương Gross hằng năm mùa 2023–2024 (từ Capology/FBref)
vào data/processed/current_squad.csv (27 cầu thủ) và data/processed/transfer_targets.csv (44 ứng viên).

Quy ước đã chốt:
- Đơn vị quỹ lương: Gross (trước thuế, EUR/năm).
- Với cầu thủ hiện tại: dùng trực tiếp annual_wage_gross_eur (nhãn ESTIMATED_CAPOLOGY).
- Với ứng viên mua: Baseline expected_napoli_wage_gross_eur = current_annual_wage_gross_eur
  (hệ số tăng lương khi chuyển CLB sẽ được kiểm tra trong Phân tích độ nhạy Giai đoạn 7).
"""

from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    processed_dir = project_root / "data" / "processed"

    wages_path = processed_dir / "capology_wages_2023_2024.csv"
    squad_path = processed_dir / "current_squad.csv"
    targets_path = processed_dir / "transfer_targets.csv"

    for p in (wages_path, squad_path, targets_path):
        if not p.exists():
            print(f"[LOI] Khong tim thay file: {p}", file=sys.stderr)
            return 1

    wages = pd.read_csv(wages_path)
    squad = pd.read_csv(squad_path)
    targets = pd.read_csv(targets_path)

    # Kiểm tra toàn vẹn khóa player_id
    assert wages["player_id"].is_unique, "LOI: player_id trung lap trong capology_wages_2023_2024.csv"
    assert wages["annual_wage_gross_eur"].notna().all(), "LOI: Co gia tri luong bi thieu trong bang wages"
    assert (wages["annual_wage_gross_eur"] > 0).all(), "LOI: Co gia tri luong <= 0"

    wage_map = wages.set_index("player_id")

    # 1. Cập nhật current_squad.csv
    missing_curr = set(squad["player_id"]) - set(wage_map.index)
    if missing_curr:
        print(f"[LOI] Thieu luong cho {len(missing_curr)} cau thu hien tai: {missing_curr}", file=sys.stderr)
        return 1

    squad["annual_wage_gross_eur"] = squad["player_id"].map(wage_map["annual_wage_gross_eur"]).astype(float)
    squad["wage_data_status"] = squad["player_id"].map(wage_map["wage_data_status"])
    squad.to_csv(squad_path, index=False, encoding="utf-8-sig")

    # 2. Cập nhật transfer_targets.csv
    missing_targ = set(targets["player_id"]) - set(wage_map.index)
    if missing_targ:
        print(f"[LOI] Thieu luong cho {len(missing_targ)} ung vien mua: {missing_targ}", file=sys.stderr)
        return 1

    targets["current_annual_wage_gross_eur"] = (
        targets["player_id"].map(wage_map["annual_wage_gross_eur"]).astype(float)
    )
    # Baseline: giữ bằng lương hiện tại 2023-24 (sẽ chạy sensitivity +10%/+20% ở Giai đoạn 7)
    targets["expected_napoli_wage_gross_eur"] = targets["current_annual_wage_gross_eur"]
    targets["wage_data_status"] = targets["player_id"].map(wage_map["wage_data_status"])
    targets.to_csv(targets_path, index=False, encoding="utf-8-sig")

    # Báo cáo kiểm chứng tài chính
    total_curr_wage = squad["annual_wage_gross_eur"].sum()
    total_curr_mv = squad["market_value_eur_20240701"].sum()

    print("=== BAO CAO KIEM CHUNG LUONG GROSS 2023-2024 (CAPOLOGY/FBREF) ===")
    print(f"1. Doi hinh hien tai SSC Napoli ({len(squad)} cau thu):")
    print(f"   - Tong quy luong Gross hien tai : {total_curr_wage:,.0f} EUR/nam ({total_curr_wage/1e6:.2f}M EUR)")
    print(f"   - Nguong toi da Project Brief   : 75,000,000 EUR/nam (du dia truoc khi ban: {(75e6 - total_curr_wage)/1e6:.2f}M EUR)")
    print(f"   - Tong gia tri thi truong (MV)  : {total_curr_mv:,.0f} EUR ({total_curr_mv/1e6:.2f}M EUR)")
    print("   - Quy luong theo tuyen (EUR):")
    by_pos_curr = squad.groupby("position_group")["annual_wage_gross_eur"].agg(["count", "sum", "mean"])
    print(by_pos_curr.to_string())

    print(f"\n2. Tap 44 ung vien mua ({len(targets)} cau thu):")
    print(
        f"   - Luong Gross TB / Trung vi     : "
        f"{targets['current_annual_wage_gross_eur'].mean()/1e6:.2f}M / "
        f"{targets['current_annual_wage_gross_eur'].median()/1e6:.2f}M EUR/nam"
    )
    print(
        f"   - Min / Max                     : "
        f"{targets['current_annual_wage_gross_eur'].min():,.0f} / "
        f"{targets['current_annual_wage_gross_eur'].max():,.0f} EUR/nam"
    )
    by_pos_targ = targets.groupby("position_group")["current_annual_wage_gross_eur"].agg(["count", "min", "median", "mean", "max"])
    print(by_pos_targ.to_string())

    unverified = wages[wages["wage_data_status"] != "ESTIMATED_CAPOLOGY"]
    print(f"\n3. Cac ban ghi gan nhan UNVERIFIED ({len(unverified)}/71):")
    print(unverified[["player_id", "player_name", "squad_pool", "annual_wage_gross_eur", "notes"]].to_string(index=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
