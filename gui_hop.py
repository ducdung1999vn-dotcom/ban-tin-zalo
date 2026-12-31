"""Dùng cho lịch "Gửi Zalo": kiểm tra lệnh và ảnh lấy từ Hộp ảnh rồi gọi dang.py.

  python3 gui_hop.py <sang|hang|phien> <lenh.json> <ảnh 1> [<ảnh 2> ...]

lenh.json: {"ngay": "YYYY-MM-DD", "anh": [{"file", "chu_thich", "sha256"}, ...], "tin": "tin chữ gửi trước ảnh (tùy chọn)",
            "lai_suat": {"qua_dem": {"YYYY-MM-DD": số}, "3_thang": {...}} (tùy chọn)}
Mã thoát 3 = lệnh chưa phải của hôm nay (bản tin chưa xong hoặc ngày nghỉ).
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("sang", "hang", "phien"):
        sys.exit(__doc__)
    loai, lenh = sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    hom_nay = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
    if lenh.get("ngay") != hom_nay or not lenh.get("anh"):
        print(f"CHƯA CÓ: hộp ảnh đang là bản tin ngày {lenh.get('ngay')}, hôm nay là {hom_nay}.")
        sys.exit(3)
    if len(sys.argv) == 3:
        print("SẴN SÀNG, cần tải: " + " ".join(a["file"] for a in lenh["anh"]))
        return
    theo_sha = {hashlib.sha256(Path(p).read_bytes()).hexdigest(): p for p in sys.argv[3:]}
    ts = []
    for a in lenh["anh"]:
        if a["sha256"] not in theo_sha:
            sys.exit(f"LỖI: thiếu ảnh {a['file']} hoặc ảnh tải về không khớp bản gốc.")
        ts += [theo_sha[a["sha256"]], a["chu_thich"]]
    moi_truong = {**os.environ, "TIN_KEM": lenh.get("tin", ""), "LAI_SUAT": json.dumps(lenh.get("lai_suat") or {})}
    sys.exit(subprocess.run([sys.executable, str(Path(__file__).with_name("dang.py")), loai, lenh["ngay"], *ts],
                            env=moi_truong).returncode)


if __name__ == "__main__":
    main()
