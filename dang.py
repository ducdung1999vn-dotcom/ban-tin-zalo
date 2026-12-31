"""Đưa ảnh bản tin lên kho để bot gửi vào Zalo, rồi chờ kết quả.

  python3 dang.py <sang|hang|phien> <YYYY-MM-DD> <ảnh.png> "<chú thích>" [<ảnh 2> "<chú thích 2>" ...]

Chạy trong bản clone của kho. Mỗi loại chỉ gửi một lần mỗi ngày.
"""
import json
import os
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

from PIL import Image

GOC = Path(__file__).resolve().parent
REPO = "ducdung1999vn-dotcom/ban-tin-zalo"

# Lời chào gửi trước ảnh buổi sáng; thứ Hai dùng câu "tuần mới".
LOI_CHAO = ("Chào buổi sáng ace 🌤️\n"
            "Chúc cả nhà {} mới vui vẻ, nhiều năng lượng và gặp nhiều may mắn 🍀 🍀 🍀")


def ghi_lai_suat():
    """Lãi suất liên ngân hàng do lịch Morning Note đọc được: lưu vào kho cho ảnh giá hàng hoá. Số lạ thì bỏ qua."""
    try:
        moi, f = json.loads(os.environ.get("LAI_SUAT") or "{}"), GOC / "lai-suat.json"
        kho = json.loads(f.read_text()) if f.exists() else {}
        for khoa in ("qua_dem", "3_thang"):
            for d, v in (moi.get(khoa) or {}).items():
                if re.fullmatch(r"20\d\d-\d\d-\d\d", d) and isinstance(v, (int, float)) and 0 < v < 30:
                    kho.setdefault(khoa, {})[d] = v
        if moi:
            f.write_text(json.dumps(kho, indent=0))
    except (ValueError, AttributeError, TypeError) as e:
        print(f"Bỏ qua lãi suất: {e}")


def loi_chao(ngay):
    return LOI_CHAO.format("tuần" if date.fromisoformat(ngay).weekday() == 0 else "ngày")


def chay(*lenh):
    kq = subprocess.run(lenh, cwd=GOC, capture_output=True, text=True)
    if kq.returncode:
        sys.exit(f"LỖI khi chạy {' '.join(lenh[:3])}: {(kq.stderr or kq.stdout).strip()}")
    return kq.stdout.strip()


def main():
    ts = sys.argv[1:]
    if (len(ts) < 4 or len(ts) % 2 or ts[0] not in ("sang", "hang", "phien")
            or not re.fullmatch(r"\d{4}-\d\d-\d\d", ts[1])):
        sys.exit(__doc__)
    loai, ngay = ts[:2]
    cap = list(zip(ts[2::2], ts[3::2]))

    chay("git", "pull", "--ff-only", "origin", "main")
    thu_muc = GOC / "anh" / ngay
    if list(thu_muc.glob(f"{loai}-*.jpg")):
        sys.exit(f"DỪNG: bản tin '{loai}' ngày {ngay} đã được gửi trước đó, không gửi lại.")

    thu_muc.mkdir(parents=True, exist_ok=True)
    anh = []
    for i, (nguon, chu_thich) in enumerate(cap, 1):
        file = f"anh/{ngay}/{loai}-{i}.jpg"
        Image.open(nguon).convert("RGB").save(GOC / file, quality=90, optimize=True)
        anh.append({"file": file, "chu_thich": chu_thich})
    lenh = {"ngay": ngay, "loai": loai, "anh": anh}
    if loai == "sang":
        lenh["loi_chao"] = loi_chao(ngay)
    tin_kem = os.environ.get("TIN_KEM", "").strip()
    if tin_kem:
        lenh["loi_chao"] = "\n\n".join(x for x in (lenh.get("loi_chao"), tin_kem) if x)
    (GOC / "lenh-gui.json").write_text(json.dumps(lenh, ensure_ascii=False, indent=1), encoding="utf-8")

    ghi_lai_suat()
    chay("git", "add", "lenh-gui.json", *(["lai-suat.json"] if (GOC / "lai-suat.json").exists() else []), *[a["file"] for a in anh])
    chay("git", "commit", "-m", f"Bản tin {loai} {ngay}")
    chay("git", "push", "origin", "HEAD:main")
    sha = chay("git", "rev-parse", "HEAD")
    print("Đã đưa ảnh lên kho, đang chờ bot gửi...", flush=True)

    duong = f"repos/{REPO}/actions"
    for _ in range(40):
        time.sleep(6)
        kq = subprocess.run(["gh", "api", f"{duong}/runs?head_sha={sha}"], capture_output=True, text=True)
        if kq.returncode:
            continue
        ds = json.loads(kq.stdout)["workflow_runs"]
        if ds and ds[0]["status"] == "completed":
            viec = json.loads(chay("gh", "api", f"{duong}/runs/{ds[0]['id']}/jobs"))["jobs"][0]["id"]
            for dong in chay("gh", "api", f"{duong}/jobs/{viec}/logs").splitlines():
                if "Nhóm " in dong or "##[error]" in dong:
                    print(dong.split(" ", 1)[-1])
            if ds[0]["conclusion"] == "success":
                print("THÀNH CÔNG: Zalo đã nhận đủ ảnh.")
                return
            sys.exit("LỖI: bot chưa gửi được đủ ảnh, xem các dòng trên.")
    sys.exit("CHƯA RÕ: chờ quá lâu chưa có kết quả. Không gửi lại để tránh trùng ảnh.")


if __name__ == "__main__":
    main()
