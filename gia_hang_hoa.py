"""Lấy giá hàng hoá từ các nguồn đọc được trên cloud, ghi raw.json cho hh_build.py.

  python3 gia_hang_hoa.py raw.json

Nguồn nào lỗi hoặc quá cũ thì bỏ mục đó. Biến động 1 ngày/1 tuần luôn tính trong CÙNG một hợp đồng tháng,
vì chuỗi "liên tục" nhảy giá mỗi khi đổi hợp đồng và sẽ gây báo động sai.
"""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parent
UTC = timezone.utc
HOM_NAY = (datetime.now(UTC) + timedelta(hours=7)).date()
MA_THANG = "FGHJKMNQUVXZ"
THEP = GOC / "gia-thep-hoa-phat.json"


def tai(url, dau={}):
    for lan in range(2):
        try:
            yc = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **dau})
            with urllib.request.urlopen(yc, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError:
            raise
        except OSError:
            if lan:
                raise
            time.sleep(3)


def yahoo(ma, ky="2y"):
    j = json.loads(tai(f"https://query1.finance.yahoo.com/v8/finance/chart/{ma}?range={ky}&interval=1d"))["chart"]["result"][0]
    lech = j["meta"].get("gmtoffset", 0)
    # Bỏ phiên đang giao dịch dở: chỉ dùng giá chốt.
    tai_san = datetime.now(UTC) + timedelta(seconds=lech)
    han = tai_san.date() if tai_san.hour >= 17 else tai_san.date() - timedelta(days=1)
    kq = {}
    for t, v in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        d = datetime.fromtimestamp(t + lech, UTC).date()
        if v is not None and d <= han:
            kq[d] = v
    return sorted(kq.items())


def hop_dong(cac_thang, truoc_ngay):
    """Tháng giao hàng gần nhất còn cách ít nhất `truoc_ngay` ngày."""
    y, m = HOM_NAY.year, HOM_NAY.month
    while True:
        if MA_THANG[m - 1] in cac_thang and (date(y, m, 1) - HOM_NAY).days >= truoc_ngay:
            return f"{MA_THANG[m - 1]}{y % 100:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def yahoo_hd(goc, san, cac_thang, truoc_ngay):
    return yahoo(f"{goc}{hop_dong(cac_thang, truoc_ngay)}.{san}", "3mo"), yahoo(f"{goc}=F")


def sina_ngay(ma):
    t = tai(f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_x=/InnerFuturesNewService.getDailyKLine?symbol={ma}",
            {"Referer": "https://finance.sina.com.cn"})
    ds = json.loads(t[t.index("(") + 1:t.rindex(")")]) or []
    return [(date.fromisoformat(x["d"]), float(x["c"])) for x in ds]


def sina(goc, cac_thang):
    """Hợp đồng chính = hợp đồng tháng có 3 giá chốt cuối trùng với chuỗi liên tục nhất."""
    lt = sina_ngay(f"{goc}0")
    tot, sai_so = None, None
    y, m = HOM_NAY.year, HOM_NAY.month
    for _ in range(11):
        if m in cac_thang:
            try:
                hd = sina_ngay(f"{goc}{y % 100:02d}{m:02d}")
                g = dict(hd)
                if len(hd) > 10 and lt[-1][0] in g:
                    s = abs(g[lt[-1][0]] / lt[-1][1] - 1)
                    if sai_so is None or s < sai_so:
                        tot, sai_so = hd, s
            except (OSError, ValueError, KeyError):
                pass
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    if sai_so is None or sai_so > 0.001:
        raise ValueError("không tìm được hợp đồng chính")
    return tot, lt


def dau_fo():
    t = tai("https://markets.ft.com/data/commodities/tearsheet/historical?s=100586175")
    ds = re.findall(r'below">\w+, (\w+ \d+, \d{4})</span>.*?</td><td>[^<]*</td><td>[^<]*</td><td>[^<]*</td><td>([\d,.]+)</td>', t)
    return sorted((datetime.strptime(d, "%B %d, %Y").date(), float(v.replace(",", ""))) for d, v in ds), None


def thep_hoa_phat():
    """Trang chỉ ghi giá hiện tại nên tự lưu lịch sử vào kho."""
    ls = json.loads(THEP.read_text())
    t = tai("https://steelonline.vn/price-list")
    i = t.index('name_dia">D10')
    v = float(re.search(r"\b\d{2}\.\d{3}\b", t[i:t.index("</tr>", i)]).group().replace(".", ""))
    cu = ls[max(ls)]
    if abs(v / cu - 1) > 0.15:
        raise ValueError(f"giá {v} lệch quá xa giá trước {cu}")
    ls[str(HOM_NAY)] = v
    THEP.write_text(json.dumps(dict(sorted(ls.items())[-400:]), indent=0))
    return sorted((date.fromisoformat(d), x) for d, x in ls.items()), None


LAI = GOC / "lai-suat.json"
_dlkt = {}


def du_lieu_kinh_te():
    """Bảng lãi suất liên ngân hàng (NHNN) trên dulieukinhte.com, đọc 1 lần mỗi ngày. Giấy phép CC BY 4.0, phải ghi nguồn."""
    if _dlkt:
        return _dlkt
    t = tai("https://dulieukinhte.com/du-lieu/lai-suat-dieu-hanh-lien-ngan-hang-391")
    chu = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    ngay, trong = [], False
    for dong in re.findall(r"<tr\b.*?</tr>", t, re.S):
        o = [chu(x) for x in re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", dong, re.S)]
        n = [(i, x) for i, x in enumerate(o) if re.fullmatch(r"\d{2}-\d{2}-\d{4}", x)]
        if len(n) > 3 and not ngay:
            ngay = [(i, datetime.strptime(x, "%d-%m-%Y").date()) for i, x in n]
            continue
        dau = " ".join(o[:2]).lower()
        if "thị trường liên ngân hàng" in dau:
            trong = True
        for ten, khoa in (("qua đêm", "qua_dem"), ("3 tháng", "3_thang")):
            if trong and khoa not in _dlkt and any(x.lower() == ten for x in o[:2]):
                _dlkt[khoa] = {d: float(o[i].replace(",", ".")) for i, d in ngay if i < len(o) and re.fullmatch(r"\d+([.,]\d+)?", o[i])}
    if not _dlkt:
        raise ValueError(f"không đọc được bảng ({len(t)} ký tự, {len(ngay)} ngày)")
    return _dlkt


def lai_suat(khoa):
    """Gộp trang Dữ Liệu Kinh Tế với số mới hơn do lịch Morning Note gửi về (lai-suat.json)."""
    ds = {}
    try:
        ds = dict(du_lieu_kinh_te().get(khoa, {}))
    except Exception as e:
        print(f"::warning::Dữ Liệu Kinh Tế: {type(e).__name__}: {str(e)[:150]}")
    if LAI.exists():
        for d, v in json.loads(LAI.read_text()).get(khoa, {}).items():
            ds.setdefault(date.fromisoformat(d), v)
    print(khoa, [(str(d), v) for d, v in sorted(ds.items())[-6:]])
    ds = sorted(ds.items())
    # Lưu lại để tính 1 tuần và từ đầu năm về sau.
    kho = json.loads(LAI.read_text()) if LAI.exists() else {}
    kho[khoa] = {str(d): v for d, v in ds[-420:]}
    LAI.write_text(json.dumps(kho, indent=0))
    return ds, ds


def mot(ma):
    ds = yahoo(ma)
    return ds, ds


# Các mục chỉ có chuỗi liên tục (urê, gỗ) dễ nhảy giá khi đổi hợp đồng: hiện số nhưng không báo "biến động mạnh".
MUC = {
    "gold": lambda: yahoo_hd("GC", "CMX", "GJMQZ", 3),
    "brent": lambda: yahoo_hd("BZ", "NYM", MA_THANG, 37),
    "wti": lambda: yahoo_hd("CL", "NYM", MA_THANG, 12),
    "fo": dau_fo,
    "steel": lambda: sina("RB", (1, 5, 10)),
    "hrc": lambda: yahoo_hd("HRC", "CMX", MA_THANG, 12),
    "iron": lambda: mot("TIO=F"),
    "steelvn": thep_hoa_phat,
    "rice": lambda: yahoo_hd("ZR", "CBT", "FHKNUX", 5),
    "urea": lambda: mot("UFV=F"),
    "corn": lambda: yahoo_hd("ZC", "CBT", "HKNUZ", 5),
    "sugar": lambda: yahoo_hd("SB", "NYB", "HKNV", 5),
    "cotton": lambda: yahoo_hd("CT", "NYB", "HKNZ", 5),
    "pulp": lambda: sina("SP", (1, 3, 5, 7, 9, 11)),
    "rubber": lambda: sina("RU", (1, 5, 9)),
    "nickel": lambda: sina("NI", range(1, 13)),
    "lumber": lambda: mot("LBR=F"),
    "usdvnd": lambda: mot("VND=X"),
    "dxy": lambda: mot("DX-Y.NYB"),
    "lnh_on": lambda: lai_suat("qua_dem"),
    "interbank": lambda: lai_suat("3_thang"),
    "us10y": lambda: mot("%5ETNX"),
}
KHONG_BAO = {"urea", "lumber"}


def tai_ngay(ds, moc, xa=10):
    truoc = [x for x in ds if x[0] <= moc]
    return truoc[-1] if truoc and (moc - truoc[-1][0]).days <= xa else None


def phien_truoc(ds, khoa):
    """Lãi suất hay bị khuyết ngày: chỉ tính 1D khi có đúng ngày làm việc liền trước."""
    d = ds[-1][0]
    if khoa in ("lnh_on", "interbank") and (d - ds[-2][0]).days > (3 if d.weekday() == 0 else 1):
        return None
    return ds[-2]


def main():
    raw = {}
    for khoa, lay in MUC.items():
        try:
            ds, dai = lay()
            d, v = ds[-1]
            if (HOM_NAY - d).days > 12:
                raise ValueError(f"số mới nhất đã cũ ({d})")
            ghi = lambda x: x and [x[1], str(x[0])]
            raw[khoa] = {"v": v, "d": str(d), "1D": ghi(phien_truoc(ds, khoa)), "1W": ghi(tai_ngay(ds, d - timedelta(days=7))),
                         "YTD": ghi(tai_ngay(dai, date(d.year - 1, 12, 31))) if dai else None,
                         "s": [x[1] for x in ds[-23:]], "khong_bao": khoa in KHONG_BAO}
        except Exception as e:  # một nguồn hỏng không được làm hỏng cả bản tin
            print(f"::warning::{khoa}: bỏ qua ({type(e).__name__}: {str(e)[:150]})")
    Path(sys.argv[1]).write_text(json.dumps(raw, ensure_ascii=False))
    print(f"Lấy được {len(raw)}/{len(MUC)} mục.")
    if len(raw) < 10 or not {"gold", "wti"} <= raw.keys():
        sys.exit("::error::Thiếu quá nhiều giá, hôm nay không gửi.")


if __name__ == "__main__":
    main()
