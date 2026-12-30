"""python3 nhan_tin.py <sang|chieu>: nếu lich-nhan.json có tin cho hôm nay và buổi này thì ghi vào lenh-gui.json.
Ghi thêm da-nhan.json để không gửi trùng. In "CÓ TIN" hoặc "KHÔNG CÓ TIN"."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ngay, buoi = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d"), sys.argv[1]
so = Path("da-nhan.json")
da = json.loads(so.read_text()) if so.exists() else []
tin = [x["tin"] for x in json.loads(Path("lich-nhan.json").read_text(encoding="utf-8")) if (x["ngay"], x["buoi"]) == (ngay, buoi)]
if not tin or f"{ngay} {buoi}" in da:
    print("KHÔNG CÓ TIN")
    sys.exit()
so.write_text(json.dumps(da + [f"{ngay} {buoi}"], indent=0))
Path("lenh-gui.json").write_text(json.dumps({"ngay": ngay, "loai": "tin", "loi_chao": "\n\n".join(tin), "anh": []}, ensure_ascii=False, indent=1), encoding="utf-8")
print("CÓ TIN")
