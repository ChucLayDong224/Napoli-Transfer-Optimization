"""
Bước 2 (Giai đoạn 2 - Thu thập dữ liệu):
Tải các file CSV gốc từ kho dữ liệu công khai Transfermarkt Datasets
(https://github.com/dcaribou/transfermarkt-datasets - nguồn gốc của Kaggle Player Scores)
vào thư mục data/raw/ và lưu nhật ký nguồn/ngày tải.

Nguyên tắc:
- Không chỉnh sửa nội dung dữ liệu gốc (chỉ giải nén .csv.gz -> .csv nguyên bản).
- Không ghi đè file đã tồn tại trừ khi người dùng truyền cờ --force.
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

# Đường dẫn gốc công khai của dự án dcaribou/transfermarkt-datasets trên Cloudflare R2
BASE_URL = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"

# Các bảng chính phục vụ dự án:
# - 5 bảng cốt lõi yêu cầu trong Bước 3: players, appearances, player_valuations, transfers, clubs
# - 2 bảng bổ trợ quan trọng để lọc chính xác mùa giải 2023-2024: games, competitions
TABLES = [
    "players",
    "appearances",
    "player_valuations",
    "transfers",
    "clubs",
    "competitions",
    "games",
]


def download_and_extract_table(
    table_name: str,
    raw_dir: Path,
    force: bool = False,
    timeout: int = 120,
) -> dict:
    """Tải file <table_name>.csv.gz và giải nén nguyên bản thành <table_name>.csv."""
    url = f"{BASE_URL}/{table_name}.csv.gz"
    csv_path = raw_dir / f"{table_name}.csv"
    tmp_gz_path = raw_dir / f"{table_name}.csv.gz.tmp"

    if csv_path.exists() and not force:
        print(f"[BO QUA] {csv_path.name} da ton tai ({csv_path.stat().st_size:,} bytes).")
        return {
            "table": table_name,
            "file": csv_path.name,
            "url": url,
            "status": "skipped_existing",
            "size_bytes": csv_path.stat().st_size,
        }

    print(f"[DANG TAI] {table_name}.csv.gz ...")
    request = Request(url, headers={"User-Agent": "Napoli-Transfer-Optimization/1.0"})

    try:
        with urlopen(request, timeout=timeout) as response:
            last_modified = response.headers.get("Last-Modified")
            with open(tmp_gz_path, "wb") as gz_out:
                shutil.copyfileobj(response, gz_out)

        # Giải nén .csv.gz -> .csv nguyên bản theo từng khối byte (không qua Pandas/Excel)
        with gzip.open(tmp_gz_path, "rb") as gz_in, open(csv_path, "wb") as csv_out:
            shutil.copyfileobj(gz_in, csv_out)

        size_bytes = csv_path.stat().st_size
        print(f"[HOAN TAT] {csv_path.name} ({size_bytes / (1024 * 1024):.2f} MB)")

        return {
            "table": table_name,
            "file": csv_path.name,
            "url": url,
            "status": "downloaded",
            "http_last_modified": last_modified,
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            "size_bytes": size_bytes,
        }
    except HTTPError as err:
        print(f"[LOI HTTP {err.code}] Khong tai duoc {url}: {err.reason}", file=sys.stderr)
        return {"table": table_name, "url": url, "status": f"http_error_{err.code}"}
    except URLError as err:
        print(f"[LOI MANG] Khong ket noi duoc toi {url}: {err.reason}", file=sys.stderr)
        return {"table": table_name, "url": url, "status": "network_error", "error": str(err.reason)}
    except Exception as err:  # pylint: disable=broad-except
        print(f"[LOI] Khong xu ly duoc {table_name}: {err}", file=sys.stderr)
        return {"table": table_name, "url": url, "status": "error", "error": str(err)}
    finally:
        # Xóa file nén tạm để giữ thư mục data/raw/ gọn gàng
        if tmp_gz_path.exists():
            tmp_gz_path.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Tải dữ liệu CSV gốc từ dcaribou/transfermarkt-datasets vào data/raw/."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Ghi đè các file CSV đã có sẵn trong data/raw/.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    results = []
    has_error = False

    for table in TABLES:
        info = download_and_extract_table(table, raw_dir, force=args.force)
        results.append(info)
        if info["status"] not in ("downloaded", "skipped_existing"):
            has_error = True

    manifest = {
        "source_name": "Transfermarkt Datasets (dcaribou/transfermarkt-datasets / Kaggle Player Scores)",
        "source_repo": "https://github.com/dcaribou/transfermarkt-datasets",
        "kaggle_mirror": "https://www.kaggle.com/datasets/davidcariboo/player-scores",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "tables": results,
    }

    manifest_path = raw_dir / "download_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"\nDa luu nhat ky tai du lieu tai: {manifest_path}")
    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
