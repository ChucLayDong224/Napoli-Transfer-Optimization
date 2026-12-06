"""
Bước 3 (Giai đoạn 2 - Thu thập dữ liệu):
Khảo sát schema thực tế của các bảng CSV gốc trong data/raw/.

Chức năng:
- Đọc toàn bộ các bảng cốt lõi (players, appearances, player_valuations, transfers, clubs)
  và bảng bổ trợ (games, competitions) ở chế độ CHỈ ĐỌC.
- Kiểm tra số dòng, số cột, kiểu dữ liệu, số lượng và tỷ lệ giá trị thiếu (missing values).
- Kiểm tra tính duy nhất của khóa chính (Primary Key) và tỷ lệ khớp khóa liên kết (Foreign Key).
- Kiểm tra phạm vi thời gian (ngày/mùa giải) để chuẩn bị cắt mốc 01/07/2024.
- Xuất báo cáo Markdown chi tiết ra docs/raw_schema_report.md.
"""

from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd

# Thứ tự các bảng cần khảo sát (5 bảng cốt lõi trước, 2 bảng bổ trợ sau)
TABLE_SPECS = [
    {
        "name": "players",
        "role": "Bảng cốt lõi — Thông tin định danh, vị trí, ngày sinh và thuộc tính cầu thủ",
        "pk_candidates": [["player_id"]],
        "date_cols": ["date_of_birth", "contract_expiration_date"],
        "season_cols": ["last_season"],
    },
    {
        "name": "appearances",
        "role": "Bảng cốt lõi — Thống kê ra sân từng trận của cầu thủ (phút, bàn, kiến tạo, thẻ)",
        "pk_candidates": [["appearance_id"], ["game_id", "player_id"]],
        "date_cols": ["date"],
        "season_cols": [],
    },
    {
        "name": "player_valuations",
        "role": "Bảng cốt lõi — Lịch sử định giá thị trường (EUR) của cầu thủ theo từng mốc ngày",
        "pk_candidates": [["player_id", "date"]],
        "date_cols": ["date"],
        "season_cols": [],
    },
    {
        "name": "transfers",
        "role": "Bảng cốt lõi — Lịch sử chuyển nhượng và cho mượn cầu thủ giữa các CLB",
        "pk_candidates": [["player_id", "transfer_date", "from_club_id", "to_club_id"]],
        "date_cols": ["transfer_date"],
        "season_cols": ["transfer_season"],
    },
    {
        "name": "clubs",
        "role": "Bảng cốt lõi — Danh mục câu lạc bộ và thông tin tổng quan CLB",
        "pk_candidates": [["club_id"]],
        "date_cols": [],
        "season_cols": ["last_season"],
    },
    {
        "name": "games",
        "role": "Bảng bổ trợ — Thông tin trận đấu kèm cột mùa giải (season) để lọc chính xác 2023–2024",
        "pk_candidates": [["game_id"]],
        "date_cols": ["date"],
        "season_cols": ["season"],
    },
    {
        "name": "competitions",
        "role": "Bảng bổ trợ — Danh mục giải đấu (Serie A, Champions League, Coppa Italia...)",
        "pk_candidates": [["competition_id"]],
        "date_cols": [],
        "season_cols": [],
    },
]


def format_sample(series: pd.Series) -> str:
    """Lấy 1 giá trị mẫu không bị thiếu để minh họa nội dung cột."""
    non_null = series.dropna()
    if non_null.empty:
        return "(toàn bộ bị thiếu)"
    val = str(non_null.iloc[0]).replace("\n", " ").replace("|", "/")
    return val[:45] + ("..." if len(val) > 45 else "")


def check_pk(df: pd.DataFrame, cols: list[str]) -> str:
    """Kiểm tra một tổ hợp cột có thể làm khóa chính (không null và duy nhất) hay không."""
    missing_cols = [c for c in cols if c not in df.columns]
    if missing_cols:
        return f"`{', '.join(cols)}`: không tồn tại cột {missing_cols}"

    null_rows = int(df[cols].isna().any(axis=1).sum())
    dup_rows = int(df.duplicated(subset=cols, keep=False).sum())
    if null_rows == 0 and dup_rows == 0:
        return f"`({', '.join(cols)})`: **DUY NHẤT & KHÔNG THIẾU** (đạt chuẩn khóa chính)"
    return (
        f"`({', '.join(cols)})`: không hoàn toàn duy nhất "
        f"(dòng có null: {null_rows:,}, dòng trùng lặp: {dup_rows:,})"
    )


def summarize_time_range(df: pd.DataFrame, date_cols: list[str], season_cols: list[str]) -> list[str]:
    """Tóm tắt khoảng thời gian min/max của các cột ngày và mùa giải."""
    lines = []
    for col in date_cols:
        if col in df.columns:
            parsed = pd.to_datetime(df[col], errors="coerce")
            valid = parsed.dropna()
            if not valid.empty:
                lines.append(
                    f"- Cột ngày `{col}`: từ `{valid.min().date()}` đến `{valid.max().date()}` "
                    f"(hợp lệ: {len(valid):,}/{len(df):,})"
                )
    for col in season_cols:
        if col in df.columns:
            valid = df[col].dropna()
            if not valid.empty:
                unique_vals = sorted(valid.astype(str).unique())
                preview = f"{unique_vals[0]} -> {unique_vals[-1]}"
                lines.append(
                    f"- Cột mùa giải `{col}`: {len(unique_vals)} giá trị duy nhất (`{preview}`)"
                )
    return lines


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    report_path = project_root / "docs" / "raw_schema_report.md"

    if not raw_dir.exists():
        print(f"[LOI] Khong tim thay thu muc {raw_dir}", file=sys.stderr)
        return 1

    loaded_dfs: dict[str, pd.DataFrame] = {}
    md_lines: list[str] = [
        "# Báo cáo khảo sát Schema thực tế (Bước 3 – Giai đoạn 2)",
        "",
        "Tài liệu này được sinh tự động bởi `src/inspect_raw_schema.py` từ các tệp CSV gốc trong `data/raw/` (nguồn: `dcaribou/transfermarkt-datasets` / Kaggle Player Scores, không chỉnh sửa dữ liệu gốc).",
        "",
        "## 1. Tổng quan các bảng trong `data/raw/`",
        "",
        "| Bảng | Vai trò | Số dòng | Số cột | Dung lượng RAM (MB) |",
        "|---|---|---:|---:|---:|",
    ]

    # Bước 1: Đọc toàn bộ các bảng và kiểm tra lỗi file
    for spec in TABLE_SPECS:
        name = spec["name"]
        csv_path = raw_dir / f"{name}.csv"
        if not csv_path.exists():
            print(f"[CANH BAO] Khong tim thay file {csv_path}", file=sys.stderr)
            continue

        try:
            df = pd.read_csv(csv_path, low_memory=False)
        except Exception as err:  # pylint: disable=broad-except
            print(f"[LOI] Khong doc duoc {csv_path}: {err}", file=sys.stderr)
            return 1

        loaded_dfs[name] = df
        mem_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)
        md_lines.append(
            f"| `{name}.csv` | {spec['role']} | {len(df):,} | {df.shape[1]} | {mem_mb:.1f} |"
        )
        print(f"[DA DOC] {name}.csv: {len(df):,} dong x {df.shape[1]} cot ({mem_mb:.1f} MB)")

    # Bước 2: Phân tích chi tiết từng bảng
    md_lines.extend(["", "## 2. Chi tiết Schema từng bảng", ""])

    for spec in TABLE_SPECS:
        name = spec["name"]
        if name not in loaded_dfs:
            continue
        df = loaded_dfs[name]

        md_lines.append(f"### 2.{TABLE_SPECS.index(spec) + 1}. Bảng `{name}.csv`")
        md_lines.append(f"- **Ý nghĩa:** {spec['role']}")
        md_lines.append(f"- **Kích thước:** `{len(df):,}` dòng × `{df.shape[1]}` cột")

        # Kiểm tra khóa chính
        md_lines.append("- **Kiểm tra khóa chính (Primary Key):**")
        for pk_cols in spec["pk_candidates"]:
            md_lines.append(f"  - {check_pk(df, pk_cols)}")

        # Kiểm tra phạm vi thời gian
        time_lines = summarize_time_range(df, spec["date_cols"], spec["season_cols"])
        if time_lines:
            md_lines.append("- **Phạm vi thời gian:**")
            for tl in time_lines:
                md_lines.append(f"  {tl}")

        # Bảng chi tiết từng cột
        md_lines.extend(
            [
                "",
                "| Cột | Kiểu dữ liệu | Giá trị thiếu | Tỷ lệ thiếu (%) | Số giá trị duy nhất | Ví dụ mẫu |",
                "|---|---|---:|---:|---:|---|",
            ]
        )
        total_rows = len(df)
        for col in df.columns:
            missing = int(df[col].isna().sum())
            missing_pct = (missing / total_rows * 100.0) if total_rows > 0 else 0.0
            nunique = int(df[col].nunique(dropna=True))
            sample = format_sample(df[col])
            md_lines.append(
                f"| `{col}` | `{df[col].dtype}` | {missing:,} | {missing_pct:.2f}% | {nunique:,} | `{sample}` |"
            )
        md_lines.append("")

    # Bước 3: Kiểm tra khóa liên kết giữa các bảng (Referential Integrity)
    md_lines.extend(["## 3. Kiểm tra khóa liên kết (Foreign Keys)", ""])
    fk_checks = [
        ("appearances", "player_id", "players", "player_id"),
        ("appearances", "game_id", "games", "game_id"),
        ("appearances", "player_club_id", "clubs", "club_id"),
        ("player_valuations", "player_id", "players", "player_id"),
        ("transfers", "player_id", "players", "player_id"),
        ("transfers", "from_club_id", "clubs", "club_id"),
        ("transfers", "to_club_id", "clubs", "club_id"),
        ("players", "current_club_id", "clubs", "club_id"),
        ("games", "competition_id", "competitions", "competition_id"),
    ]
    md_lines.extend(
        [
            "| Bảng nguồn | Cột khóa ngoại | Bảng đích | Cột đích | Tỷ lệ khớp (theo ID duy nhất) | Ghi chú |",
            "|---|---|---|---|---:|---|",
        ]
    )
    for src_t, src_c, dst_t, dst_c in fk_checks:
        if src_t in loaded_dfs and dst_t in loaded_dfs:
            src_df, dst_df = loaded_dfs[src_t], loaded_dfs[dst_t]
            if src_c in src_df.columns and dst_c in dst_df.columns:
                src_ids = set(src_df[src_c].dropna().unique())
                dst_ids = set(dst_df[dst_c].dropna().unique())
                matched = len(src_ids & dst_ids)
                pct = (matched / len(src_ids) * 100.0) if src_ids else 0.0
                unmatched = len(src_ids - dst_ids)
                note = "Khớp hoàn toàn" if unmatched == 0 else f"{unmatched:,} ID ngoài phạm vi top giải đấu trong bảng đích"
                md_lines.append(
                    f"| `{src_t}` | `{src_c}` | `{dst_t}` | `{dst_c}` | {pct:.2f}% ({matched:,}/{len(src_ids):,}) | {note} |"
                )

    # Bước 4: Kiểm tra định danh SSC Napoli và độ phủ dữ liệu mùa 2023-2024
    md_lines.extend(["", "## 4. Kiểm tra định danh SSC Napoli & độ phủ mùa 2023–2024", ""])
    if "clubs" in loaded_dfs:
        clubs_df = loaded_dfs["clubs"]
        napoli_rows = clubs_df[
            clubs_df["name"].astype(str).str.contains("Napoli", case=False, na=False)
        ]
        md_lines.append("**Kết quả tìm kiếm `'Napoli'` trong `clubs.csv`:**")
        md_lines.append("")
        if not napoli_rows.empty:
            cols_show = [c for c in ["club_id", "club_code", "name", "domestic_competition_id", "last_season"] if c in clubs_df.columns]
            md_lines.append("| " + " | ".join(cols_show) + " |")
            md_lines.append("|" + "|".join(["---"] * len(cols_show)) + "|")
            for _, row in napoli_rows.iterrows():
                md_lines.append("| " + " | ".join(str(row[c]) for c in cols_show) + " |")
        else:
            md_lines.append("- Không tìm thấy dòng nào chứa 'Napoli'.")

    if "games" in loaded_dfs and "appearances" in loaded_dfs:
        games_df = loaded_dfs["games"]
        app_df = loaded_dfs["appearances"]
        g23 = games_df[games_df["season"] == 2023]
        g23_dates = pd.to_datetime(g23["date"], errors="coerce").dropna()
        md_lines.extend(
            [
                "",
                "**Kiểm tra quy ước cột `season` trong `games.csv`:**",
                f"- Với `season == 2023`: có `{len(g23):,}` trận đấu, ngày từ `{g23_dates.min().date()}` đến `{g23_dates.max().date()}` (xác nhận `season = 2023` tương ứng mùa giải **2023–2024**).",
            ]
        )
        # Số bản ghi appearances thuộc mùa 2023-2024
        app_23 = app_df[app_df["game_id"].isin(set(g23["game_id"]))]
        md_lines.append(
            f"- Trong `appearances.csv`: có `{len(app_23):,}` lượt ra sân thuộc mùa `2023–2024` của `{app_23['player_id'].nunique():,}` cầu thủ."
        )

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"\n[HOAN TAT] Da xuat bao cao schema tai: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
