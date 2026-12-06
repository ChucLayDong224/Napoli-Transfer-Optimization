"""
Bước 4 (Giai đoạn 2 - Thu thập dữ liệu):
Kiểm chứng 27 cầu thủ sơ bộ của SSC Napoli tại thời điểm 01/07/2024
và quét ngược toàn bộ cầu thủ liên quan đến SSC Napoli (club_id = 6195) quanh mốc này.

Nguyên tắc:
- Chỉ đọc dữ liệu gốc từ data/raw/.
- Không dùng thương vụ phát sinh sau 01/07/2024 để thay thế trạng thái tại 01/07/2024.
  (Chỉ hiển thị thương vụ hè 2024 sau 01/07/2024 ở cột kiểm toán riêng để xác nhận
  tình trạng rời đi từ Napoli hay mới gia nhập Napoli sau mốc quyết định.)
- Báo cáo mọi mâu thuẫn giữa Project Brief và dữ liệu thực tế; không tự ý thêm/xóa cầu thủ.
"""

from __future__ import annotations

import sys
import unicodedata
from pathlib import Path
import pandas as pd

NAPOLI_CLUB_ID = 6195
CUTOFF_DATE = pd.Timestamp("2024-07-01")
SUMMER_END_AUDIT = pd.Timestamp("2024-09-15")

# Danh sách sơ bộ 27 cầu thủ từ mục 3 của Project_Brief_Napoli_Transfer_Optimization.md
BRIEF_27_PLAYERS = [
    # GK (3)
    ("Alex Meret", "GK"),
    ("Nikita Contini", "GK"),
    ("Elia Caprile", "GK"),
    # DEF (9)
    ("Giovanni Di Lorenzo", "DEF"),
    ("Amir Rrahmani", "DEF"),
    ("Leo Østigård", "DEF"),
    ("Natan", "DEF"),
    ("Juan Jesus", "DEF"),
    ("Mário Rui", "DEF"),
    ("Mathías Olivera", "DEF"),
    ("Pasquale Mazzocchi", "DEF"),
    ("Alessandro Zanoli", "DEF"),
    # MID (6)
    ("Stanislav Lobotka", "MID"),
    ("André-Frank Zambo Anguissa", "MID"),
    ("Jens Cajuste", "MID"),
    ("Jesper Lindstrøm", "MID"),
    ("Gianluca Gaetano", "MID"),
    ("Michael Folorunsho", "MID"),
    # FW (9)
    ("Victor Osimhen", "FW"),
    ("Khvicha Kvaratskhelia", "FW"),
    ("Matteo Politano", "FW"),
    ("Giacomo Raspadori", "FW"),
    ("Giovanni Simeone", "FW"),
    ("Cyril Ngonge", "FW"),
    ("Alessio Zerbin", "FW"),
    ("Walid Cheddira", "FW"),
    ("Giuseppe Ambrosino", "FW"),
]

# Bảng ánh xạ vị trí Transfermarkt -> nhóm vị trí dự án (GK/DEF/MID/FW)
TM_POS_MAP = {
    "Goalkeeper": "GK",
    "Defender": "DEF",
    "Midfield": "MID",
    "Attack": "FW",
}


def normalize_text(text: str) -> str:
    """Chuẩn hóa chữ thường và bỏ dấu tiếng Latin (kể cả ký tự Bắc Âu ø -> o)."""
    if not isinstance(text, str):
        return ""
    replacements = {
        "ø": "o",
        "Ø": "o",
        "đ": "d",
        "Đ": "d",
        "ł": "l",
        "Ł": "l",
        "ß": "ss",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return " ".join(stripped.lower().replace("-", " ").split())


def match_brief_player(
    brief_name: str,
    players_df: pd.DataFrame,
    napoli_related_ids: set[int],
) -> pd.DataFrame:
    """Tìm cầu thủ trong players.csv khớp tên (ưu tiên ứng viên có liên hệ với Napoli)."""
    norm_target = normalize_text(brief_name)
    tokens = norm_target.split()

    # 1. Khớp chính xác chuỗi chuẩn hóa
    exact = players_df[players_df["_norm_name"] == norm_target]
    if len(exact) == 1:
        return exact
    if len(exact) > 1:
        nap_exact = exact[exact["player_id"].isin(napoli_related_ids)]
        if not nap_exact.empty:
            return nap_exact
        return exact

    # 2. Khớp theo tên có chứa tất cả từ khóa chính (ví dụ 'Natan', 'Anguissa', 'Ostigard')
    mask_all = players_df["_norm_name"].apply(lambda s: all(tok in s.split() for tok in tokens))
    cand = players_df[mask_all]
    if cand.empty:
        # Thử khớp theo họ (từ cuối) kết hợp liên hệ Napoli
        last_tok = tokens[-1]
        cand = players_df[
            players_df["_norm_name"].str.contains(rf"\b{last_tok}\b", regex=True)
            & players_df["player_id"].isin(napoli_related_ids)
        ]

    if len(cand) > 1:
        nap_cand = cand[cand["player_id"].isin(napoli_related_ids)]
        if not nap_cand.empty:
            return nap_cand
    return cand


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    interim_dir = project_root / "data" / "interim"
    interim_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Dang doc du lieu goc tu data/raw/ ...")
    players = pd.read_csv(raw_dir / "players.csv", low_memory=False)
    transfers = pd.read_csv(raw_dir / "transfers.csv", low_memory=False)
    valuations = pd.read_csv(raw_dir / "player_valuations.csv", low_memory=False)
    appearances = pd.read_csv(raw_dir / "appearances.csv", low_memory=False)
    games = pd.read_csv(raw_dir / "games.csv", low_memory=False)
    clubs = pd.read_csv(raw_dir / "clubs.csv", low_memory=False)

    # Chuẩn hóa cột ngày
    transfers["transfer_date_dt"] = pd.to_datetime(transfers["transfer_date"], errors="coerce")
    valuations["date_dt"] = pd.to_datetime(valuations["date"], errors="coerce")
    appearances["date_dt"] = pd.to_datetime(appearances["date"], errors="coerce")
    games["date_dt"] = pd.to_datetime(games["date"], errors="coerce")

    # Tập trận đấu cấp CLB mùa 2023-2024 trước hoặc bằng 01/07/2024
    games_23_club = games[
        (games["season"] == 2023)
        & (games["date_dt"] <= CUTOFF_DATE)
        & (games["competition_type"] != "national_team_competition")
    ]
    app_23_club = appearances[appearances["game_id"].isin(set(games_23_club["game_id"]))].copy()
    club_name_map = dict(zip(clubs["club_id"], clubs["name"]))

    # Xác định tập mọi player_id từng có liên hệ với SSC Napoli (6195)
    nap_from_transfers = set(
        transfers[
            (transfers["from_club_id"] == NAPOLI_CLUB_ID)
            | (transfers["to_club_id"] == NAPOLI_CLUB_ID)
        ]["player_id"]
    )
    nap_from_app = set(appearances[appearances["player_club_id"] == NAPOLI_CLUB_ID]["player_id"])
    nap_from_players = set(players[players["current_club_id"] == NAPOLI_CLUB_ID]["player_id"])
    napoli_related_ids = nap_from_transfers | nap_from_app | nap_from_players

    players["_norm_name"] = players["name"].apply(normalize_text)

    print("[2/4] Dang doi chieu 27 cau thu so bo trong Project Brief ...")
    brief_records = []
    matched_brief_ids: set[int] = set()

    for brief_name, brief_pos in BRIEF_27_PLAYERS:
        cand = match_brief_player(brief_name, players, napoli_related_ids)
        if cand.empty:
            print(f"[CANH BAO] Khong tim thay: {brief_name}", file=sys.stderr)
            brief_records.append({"brief_name": brief_name, "brief_pos": brief_pos, "match_status": "NOT_FOUND"})
            continue
        if len(cand) > 1:
            print(f"[CANH BAO] Nhieu ung vien cho {brief_name}: {cand[['player_id', 'name', 'date_of_birth']].to_dict('records')}")

        row = cand.iloc[0]
        pid = int(row["player_id"])
        matched_brief_ids.add(pid)

        # Lịch sử chuyển nhượng <= 2024-07-01 (sắp theo ngày tăng dần)
        t_pre = transfers[
            (transfers["player_id"] == pid) & (transfers["transfer_date_dt"] <= CUTOFF_DATE)
        ].sort_values("transfer_date_dt")

        # Kiểm toán thương vụ sau 2024-07-01 đến 2024-09-15 (CHỈ ĐỂ KIỂM CHỨNG)
        t_post = transfers[
            (transfers["player_id"] == pid)
            & (transfers["transfer_date_dt"] > CUTOFF_DATE)
            & (transfers["transfer_date_dt"] <= SUMMER_END_AUDIT)
        ].sort_values("transfer_date_dt")

        last_pre_str = ""
        last_to_club_id = None
        last_to_club_name = ""
        last_pre_date = ""
        if not t_pre.empty:
            # Nếu có nhiều giao dịch cùng ngày 2024-06-30 hoặc 2024-07-01, liệt kê cả 2 gần nhất
            tail_pre = t_pre.tail(3)
            last_pre_str = " ; ".join(
                f"{r['transfer_date']}: {r['from_club_name']} -> {r['to_club_name']} (fee={r['transfer_fee']})"
                for _, r in tail_pre.iterrows()
            )
            last_row = t_pre.iloc[-1]
            last_to_club_id = int(last_row["to_club_id"])
            last_to_club_name = str(last_row["to_club_name"])
            last_pre_date = str(last_row["transfer_date"])

        post_str = " ; ".join(
            f"{r['transfer_date']}: {r['from_club_name']} -> {r['to_club_name']} (fee={r['transfer_fee']})"
            for _, r in t_post.iterrows()
        )

        # Định giá gần nhất <= 2024-07-01
        v_pre = valuations[
            (valuations["player_id"] == pid) & (valuations["date_dt"] <= CUTOFF_DATE)
        ].sort_values("date_dt")
        mv_val = None
        mv_date = ""
        mv_club = ""
        if not v_pre.empty:
            v_last = v_pre.iloc[-1]
            mv_val = int(v_last["market_value_in_eur"])
            mv_date = str(v_last["date"])
            mv_club = str(v_last["current_club_name"])

        # Thống kê ra sân mùa 2023-2024 (cấp CLB, <= 2024-07-01)
        p_app = app_23_club[app_23_club["player_id"] == pid]
        clubs_played = sorted(
            {club_name_map.get(cid, f"club_{cid}") for cid in p_app["player_club_id"].unique()}
        )
        mins_23 = int(p_app["minutes_played"].sum())
        apps_23 = int(len(p_app))

        tm_pos = str(row["position"])
        tm_pos_group = TM_POS_MAP.get(tm_pos, tm_pos)
        pos_mismatch = tm_pos_group != brief_pos

        brief_records.append(
            {
                "brief_name": brief_name,
                "brief_pos": brief_pos,
                "player_id": pid,
                "tm_name": row["name"],
                "date_of_birth": str(row["date_of_birth"])[:10],
                "tm_position": tm_pos,
                "tm_pos_group": tm_pos_group,
                "tm_sub_position": row["sub_position"],
                "pos_mismatch_vs_brief": pos_mismatch,
                "last_transfer_date_le_cutoff": last_pre_date,
                "club_by_last_transfer_le_cutoff": last_to_club_name,
                "club_id_by_last_transfer_le_cutoff": last_to_club_id,
                "recent_transfers_le_20240701": last_pre_str,
                "audit_summer24_transfers_gt_20240701": post_str,
                "mv_eur_le_20240701": mv_val,
                "mv_date_le_20240701": mv_date,
                "mv_club_at_date": mv_club,
                "apps_2324_club": apps_23,
                "minutes_2324_club": mins_23,
                "clubs_played_2324": ", ".join(clubs_played),
                "tm_url": row["url"],
            }
        )

    brief_df = pd.DataFrame(brief_records)
    out_brief_csv = interim_dir / "napoli_brief27_verification.csv"
    brief_df.to_csv(out_brief_csv, index=False, encoding="utf-8-sig")

    print("\n[3/4] Dang quet nguoc toan bo cau thu lien quan Napoli quanh moc 01/07/2024 ...")
    # Tập A: Last transfer <= 2024-07-01 có to_club_id == 6195
    t_le = transfers[transfers["transfer_date_dt"] <= CUTOFF_DATE].sort_values(["player_id", "transfer_date_dt"])
    last_t_per_player = t_le.groupby("player_id", as_index=False).tail(1)
    ids_last_to_nap = set(last_t_per_player[last_t_per_player["to_club_id"] == NAPOLI_CLUB_ID]["player_id"])

    # Tập B: Ra sân cho Napoli mùa 2023-2024 (<= 2024-07-01)
    ids_played_nap_23 = set(app_23_club[app_23_club["player_club_id"] == NAPOLI_CLUB_ID]["player_id"])

    # Tập C: Có giao dịch rời Napoli (from_club_id == 6195) trong khoảng 2024-07-02..2024-09-15
    t_summer_out = transfers[
        (transfers["from_club_id"] == NAPOLI_CLUB_ID)
        & (transfers["transfer_date_dt"] > CUTOFF_DATE)
        & (transfers["transfer_date_dt"] <= SUMMER_END_AUDIT)
    ]
    ids_summer_out_nap = set(t_summer_out["player_id"])

    # Tập D: Gia nhập Napoli (to_club_id == 6195) SAU 2024-07-01..2024-09-15 (tân binh hè 2024 - KHÔNG thuộc 01/07/2024)
    t_summer_in = transfers[
        (transfers["to_club_id"] == NAPOLI_CLUB_ID)
        & (transfers["transfer_date_dt"] > CUTOFF_DATE)
        & (transfers["transfer_date_dt"] <= SUMMER_END_AUDIT)
    ]
    ids_summer_in_nap = set(t_summer_in["player_id"])

    extra_ids = (ids_last_to_nap | ids_played_nap_23 | ids_summer_out_nap) - matched_brief_ids
    extra_records = []
    players_idx = players.set_index("player_id")

    for pid in sorted(extra_ids):
        if pid not in players_idx.index:
            continue
        prow = players_idx.loc[pid]
        t_pre = transfers[(transfers["player_id"] == pid) & (transfers["transfer_date_dt"] <= CUTOFF_DATE)].sort_values("transfer_date_dt")
        t_post = transfers[
            (transfers["player_id"] == pid)
            & (transfers["transfer_date_dt"] > CUTOFF_DATE)
            & (transfers["transfer_date_dt"] <= SUMMER_END_AUDIT)
        ].sort_values("transfer_date_dt")

        last_pre_to = t_pre.iloc[-1]["to_club_name"] if not t_pre.empty else ""
        last_pre_date = str(t_pre.iloc[-1]["transfer_date"]) if not t_pre.empty else ""
        pre_summary = " ; ".join(
            f"{r['transfer_date']}: {r['from_club_name']} -> {r['to_club_name']}"
            for _, r in t_pre.tail(2).iterrows()
        )
        post_summary = " ; ".join(
            f"{r['transfer_date']}: {r['from_club_name']} -> {r['to_club_name']} (fee={r['transfer_fee']})"
            for _, r in t_post.iterrows()
        )
        v_pre = valuations[(valuations["player_id"] == pid) & (valuations["date_dt"] <= CUTOFF_DATE)].sort_values("date_dt")
        mv_val = int(v_pre.iloc[-1]["market_value_in_eur"]) if not v_pre.empty else None

        # Lọc bớt cầu thủ đã giải nghệ/không hoạt động từ rất lâu (last_season < 2022 và không có giao dịch sau 2022)
        if int(prow["last_season"]) < 2022 and last_pre_date < "2022-01-01" and pid not in ids_played_nap_23 and pid not in ids_summer_out_nap:
            continue

        extra_records.append(
            {
                "player_id": pid,
                "name": prow["name"],
                "dob": str(prow["date_of_birth"])[:10],
                "position": prow["position"],
                "sub_position": prow["sub_position"],
                "last_season": int(prow["last_season"]),
                "in_last_to_nap_le_cutoff": pid in ids_last_to_nap,
                "played_nap_2324": pid in ids_played_nap_23,
                "departed_nap_summer24": pid in ids_summer_out_nap,
                "last_transfer_date_le_cutoff": last_pre_date,
                "last_to_club_le_cutoff": last_pre_to,
                "mv_eur_le_20240701": mv_val,
                "recent_transfers_le_20240701": pre_summary,
                "audit_summer24_transfers_gt_20240701": post_summary,
            }
        )

    extra_df = pd.DataFrame(extra_records).sort_values(
        by=["played_nap_2324", "departed_nap_summer24", "mv_eur_le_20240701"],
        ascending=[False, False, False],
        na_position="last",
    )
    out_extra_csv = interim_dir / "napoli_other_related_20240701.csv"
    extra_df.to_csv(out_extra_csv, index=False, encoding="utf-8-sig")

    # Lưu riêng danh sách tân binh hè 2024 gia nhập SAU 01/07/2024 để đối chiếu chống rò rỉ
    summer_in_df = t_summer_in[["player_id", "player_name", "transfer_date", "from_club_name", "to_club_name", "transfer_fee"]].sort_values("transfer_date")
    out_in_csv = interim_dir / "napoli_summer24_arrivals_after_cutoff.csv"
    summer_in_df.to_csv(out_in_csv, index=False, encoding="utf-8-sig")

    print("\n[4/4] TOM TAT KET QUA KIEM CHUNG 27 CAU THU BRIEF:")
    cols_print = [
        "brief_name",
        "player_id",
        "brief_pos",
        "tm_pos_group",
        "tm_sub_position",
        "club_by_last_transfer_le_cutoff",
        "last_transfer_date_le_cutoff",
        "mv_eur_le_20240701",
    ]
    print(brief_df[cols_print].to_string(index=False))

    print("\n--- CAU THU CO LECH VI TRI GIUA PROJECT BRIEF VA TRANSFERMARKT ---")
    mismatches = brief_df[brief_df["pos_mismatch_vs_brief"] == True]
    if mismatches.empty:
        print("(Khong co)")
    else:
        print(mismatches[["brief_name", "brief_pos", "tm_pos_group", "tm_sub_position"]].to_string(index=False))

    print("\n--- CAU THU TRONG BRIEF 27 MA LAST TRANSFER <= 2024-07-01 KHONG PHAI SSC NAPOLI ---")
    non_nap = brief_df[brief_df["club_id_by_last_transfer_le_cutoff"] != NAPOLI_CLUB_ID]
    if non_nap.empty:
        print("(Khong co - ca 27/27 deu co to_club_id = SSC Napoli <= 2024-07-01)")
    else:
        print(non_nap[["brief_name", "player_id", "last_transfer_date_le_cutoff", "club_by_last_transfer_le_cutoff", "recent_transfers_le_20240701", "audit_summer24_transfers_gt_20240701"]].to_string(index=False))

    print(f"\n--- QUET NGUOC: {len(extra_df)} CAU THU KHAC CO LIEN HE NAPOLI QUANH 01/07/2024 (TOP 30) ---")
    print(
        extra_df.head(30)[
            ["player_id", "name", "position", "played_nap_2324", "departed_nap_summer24", "last_to_club_le_cutoff", "last_transfer_date_le_cutoff", "mv_eur_le_20240701"]
        ].to_string(index=False)
    )

    print(f"\n--- TAN BINH GIA NHAP NAPOLI SAU 01/07/2024 (CHONG RO RI) ---")
    print(summer_in_df.to_string(index=False))

    print(f"\nDa luu bang kiem chung trung gian tai:\n- {out_brief_csv}\n- {out_extra_csv}\n- {out_in_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
