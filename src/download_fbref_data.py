"""
Phần 2A (Giai đoạn 2 - Bổ sung dữ liệu FBref 2023–2024):
Tải 7 bảng thống kê FBref trọn mùa Top 5 giải châu Âu từ kho mở học thuật
JaseZiv/worldfootballR_data (release fb_big5_advanced_season_stats) vào data/raw/fbref/.

Nguyên tắc:
- Lưu nguyên bản các file .rds trong data/raw/fbref/ (đã được .gitignore chặn).
- Không ghi đè nếu file đã tồn tại trừ khi truyền cờ --force.
- Ghi nhật ký nguồn, URL và thời điểm tải vào data/raw/fbref/download_manifest.json.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "https://github.com/JaseZiv/worldfootballR_data/releases/download/fb_big5_advanced_season_stats"

FBREF_FILES = [
    "big5_player_standard.rds",
    "big5_player_shooting.rds",
    "big5_player_passing.rds",
    "big5_player_defense.rds",
    "big5_player_misc.rds",
    "big5_player_keepers.rds",
    "big5_player_keepers_adv.rds",
]


def download_file(filename: str, out_dir: Path, force: bool = False, timeout: int = 120) -> dict:
    url = f"{BASE_URL}/{filename}"
    dest = out_dir / filename
    tmp_path = out_dir / f"{filename}.tmp"

    if dest.exists() and not force:
        print(f"[BO QUA] {filename} da ton tai ({dest.stat().st_size:,} bytes).")
        return {
            "file": filename,
            "url": url,
            "status": "skipped_existing",
            "size_bytes": dest.stat().st_size,
        }

    print(f"[DANG TAI] {filename} ...")
    req = Request(url, headers={"User-Agent": "Napoli-Transfer-Optimization/1.0"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            last_modified = resp.headers.get("Last-Modified")
            with open(tmp_path, "wb") as f_out:
                shutil.copyfileobj(resp, f_out)
        tmp_path.replace(dest)
        size_bytes = dest.stat().st_size
        print(f"[HOAN TAT] {filename} ({size_bytes / (1024 * 1024):.2f} MB)")
        return {
            "file": filename,
            "url": url,
            "status": "downloaded",
            "http_last_modified": last_modified,
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
            "size_bytes": size_bytes,
        }
    except (HTTPError, URLError) as err:
        print(f"[LOI] Khong tai duoc {url}: {err}", file=sys.stderr)
        return {"file": filename, "url": url, "status": "error", "error": str(err)}
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Tải 7 bảng FBref Big 5 (.rds) từ worldfootballR_data.")
    parser.add_argument("--force", action="store_true", help="Ghi đè file đã có.")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    out_dir = project_root / "data" / "raw" / "fbref"
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    has_error = False
    for fname in FBREF_FILES:
        info = download_file(fname, out_dir, force=args.force)
        results.append(info)
        if info["status"] not in ("downloaded", "skipped_existing"):
            has_error = True

    manifest = {
        "source_name": "FBref Big 5 Advanced Season Stats via JaseZiv/worldfootballR_data",
        "release_url": "https://github.com/JaseZiv/worldfootballR_data/releases/tag/fb_big5_advanced_season_stats",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": results,
    }
    manifest_path = out_dir / "download_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDa luu nhat ky tai FBref tai: {manifest_path}")
    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
