"""
Tải toàn bộ dữ liệu gốc (chưa chỉnh sửa) vào data/raw/:
  1. 7 bảng CSV từ Transfermarkt Datasets (dcaribou/transfermarkt-datasets / Kaggle Player Scores)
  2. 7 bảng RDS trọn mùa 2023–2024 từ FBref Big 5 (JaseZiv/worldfootballR_data)

Cách chạy:
  python src/data/download_data.py            # Chỉ tải các file chưa có
  python src/data/download_data.py --force    # Tải và ghi đè toàn bộ
"""

from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TM_BASE_URL = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
TM_TABLES = ["players", "appearances", "player_valuations", "transfers", "clubs", "competitions", "games"]

FBREF_BASE_URL = "https://github.com/JaseZiv/worldfootballR_data/releases/download/fb_big5_advanced_season_stats"
FBREF_FILES = [
    "big5_player_standard.rds",
    "big5_player_shooting.rds",
    "big5_player_passing.rds",
    "big5_player_defense.rds",
    "big5_player_misc.rds",
    "big5_player_keepers.rds",
    "big5_player_keepers_adv.rds",
]


def fetch_url_to_path(url: str, dest: Path, gunzip: bool = False, force: bool = False, timeout: int = 120) -> dict:
    if dest.exists() and not force:
        print(f"[BO QUA] {dest.name} da ton tai ({dest.stat().st_size / 1e6:.2f} MB).")
        return {"file": dest.name, "url": url, "status": "skipped_existing", "size_bytes": dest.stat().st_size}

    tmp = dest.with_suffix(dest.suffix + ".tmp")
    print(f"[DANG TAI] {dest.name} ...")
    req = Request(url, headers={"User-Agent": "Napoli-Transfer-Optimization/1.0"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            last_mod = resp.headers.get("Last-Modified")
            with open(tmp, "wb") as f_out:
                shutil.copyfileobj(resp, f_out)
        if gunzip:
            with gzip.open(tmp, "rb") as gz_in, open(dest, "wb") as csv_out:
                shutil.copyfileobj(gz_in, csv_out)
        else:
            tmp.replace(dest)
        size = dest.stat().st_size
        print(f"[HOAN TAT] {dest.name} ({size / 1e6:.2f} MB)")
        return {
            "file": dest.name,
            "url": url,
            "status": "downloaded",
            "http_last_modified": last_mod,
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            "size_bytes": size,
        }
    except (HTTPError, URLError, OSError) as err:
        print(f"[LOI] Khong tai duoc {url}: {err}", file=sys.stderr)
        return {"file": dest.name, "url": url, "status": "error", "error": str(err)}
    finally:
        if tmp.exists():
            tmp.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Tải dữ liệu gốc Transfermarkt CSV và FBref Big 5 RDS vào data/raw/.")
    parser.add_argument("--force", action="store_true", help="Ghi đè các file đã tồn tại.")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    fbref_dir = raw_dir / "fbref"
    raw_dir.mkdir(parents=True, exist_ok=True)
    fbref_dir.mkdir(parents=True, exist_ok=True)

    tm_results = [
        fetch_url_to_path(f"{TM_BASE_URL}/{t}.csv.gz", raw_dir / f"{t}.csv", gunzip=True, force=args.force)
        for t in TM_TABLES
    ]
    fb_results = [
        fetch_url_to_path(f"{FBREF_BASE_URL}/{f}", fbref_dir / f, gunzip=False, force=args.force)
        for f in FBREF_FILES
    ]

    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "transfermarkt_tables": tm_results,
        "fbref_files": fb_results,
    }
    (raw_dir / "download_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    errors = [x for x in tm_results + fb_results if x["status"] not in ("downloaded", "skipped_existing")]
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
