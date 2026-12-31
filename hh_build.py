# Ảnh "Giá hàng hoá" gửi nhóm Zalo (người dùng yêu cầu 30/12/2026).
# Dùng: python3 hh_build.py raw.json <YYYY-MM-DD> <HH:MM> out.html [tin.txt]
# raw.json: cùng dạng với bao_cao_gia_bang.py: {"<khoa>": {"v", "d": "YYYY-MM-DD", "1D": [giá, ngày], "1W": [...], "YTD": [...],
#           "s": [giá ~23 phiên gần nhất] (tùy chọn, để vẽ đường nhỏ)}}
# Ngưỡng biến động mạnh giống báo cáo giá Word (xem NGUONG).
import json, sys
from decimal import Decimal, ROUND_HALF_UP
from datetime import date
R = json.load(open(sys.argv[1], encoding='utf-8'))
NGAY = date.fromisoformat(sys.argv[2]); GIO = sys.argv[3]
# Danh mục theo file Word "Báo cáo giá cả nguyên vật liệu" (người dùng yêu cầu 30/12/2026) + vàng, dầu Brent.
# (khóa, tên, đơn vị, số chữ số thập phân, loại): hang = hàng hoá, fx = tỷ giá (%), ls = lãi suất (điểm phần trăm)
NHOM = [
    ('VÀNG VÀ NĂNG LƯỢNG', [('gold', 'Vàng thế giới', 'USD/ounce', 1, 'hang'), ('brent', 'Dầu Brent', 'USD/thùng', 2, 'hang'),
        ('wti', 'Dầu WTI', 'USD/thùng', 2, 'hang'), ('fo', 'Dầu FO Singapore', 'USD/tấn', 2, 'hang')]),
    ('NGÀNH THÉP', [('steel', 'Thép thanh (Thượng Hải)', 'CNY/tấn', 0, 'hang'), ('hrc', 'Thép cuộn HRC (Mỹ)', 'USD/tấn', 0, 'hang'),
        ('coal', 'Than', 'USD/tấn', 1, 'hang'), ('iron', 'Quặng sắt', 'USD/tấn', 1, 'hang'), ('steelvn', 'Thép Hòa Phát D10 (miền Bắc)', 'đồng/kg', 0, 'hang')]),
    ('NÔNG NGHIỆP', [('pig', 'Heo hơi trong nước', 'đồng/kg', 0, 'hang'), ('rice', 'Gạo', 'USD/cwt', 2, 'hang'), ('urea', 'Phân urê', 'USD/tấn', 1, 'hang'),
        ('corn', 'Ngô', 'US cent/giạ', 1, 'hang'), ('sugar', 'Đường thế giới', 'US cent/pound', 2, 'hang')]),
    ('NGUYÊN LIỆU KHÁC', [('cotton', 'Bông (cotton) Mỹ', 'US cent/pound', 2, 'hang'), ('pulp', 'Bột giấy Trung Quốc', 'CNY/tấn', 0, 'hang'),
        ('phosphorus', 'Photpho vàng', 'CNY/tấn', 0, 'hang'), ('rubber', 'Cao su (Thượng Hải)', 'CNY/tấn', 0, 'hang'), ('nickel', 'Nickel (Thượng Hải)', 'CNY/tấn', 0, 'hang'),
        ('lumber', 'Gỗ xẻ', 'USD/1.000 board feet', 1, 'hang')]),
    ('VẬN TẢI', [('baltic', 'Cước tàu hàng rời (Baltic Dry)', 'điểm', 0, 'hang'), ('container', 'Cước tàu container (CCFI)', 'điểm', 0, 'hang')]),
    ('TỶ GIÁ VÀ LÃI SUẤT', [('usdvnd', 'USD/VND', 'đồng', 0, 'fx'), ('chogia', 'USD chợ đen (giá bán)', 'đồng', 0, 'fx'), ('dxy', 'Chỉ số USD (DXY)', 'điểm', 2, 'fx'),
        ('lnh_on', 'Lãi suất liên ngân hàng qua đêm', '%/năm', 2, 'ls'), ('interbank', 'Lãi suất liên ngân hàng 3 tháng', '%/năm', 2, 'ls'), ('vn10y', 'Trái phiếu Chính phủ VN 10 năm', '%/năm', 2, 'ls'),
        ('us10y', 'Trái phiếu Mỹ 10 năm', '%/năm', 2, 'ls')]),
]
NGUONG = {'hang': (3.0, 7.0), 'fx': (0.5, 1.0), 'ls': (0.15, 0.30)}
# Mục nguồn không có số thì không vẽ dòng, chỉ in ra "THIẾU" để báo người dùng.
THIEU = [m[1] for _, ds in NHOM for m in ds if (R.get(m[0]) or {}).get('v') is None]
NHOM = [(n, [m for m in ds if (R.get(m[0]) or {}).get('v') is not None]) for n, ds in NHOM]
NHOM = [(n, ds) for n, ds in NHOM if ds]
# Lãi suất qua đêm dao động rất mạnh hằng ngày nên có ngưỡng riêng (điểm phần trăm).
NGUONG_RIENG = {'lnh_on': (2.0, 3.0)}
LOAI = {m[0]: m[4] for _, ds in NHOM for m in ds}
TAT = [m[:4] for _, ds in NHOM for m in ds]
GRN, RED = '#16a34a', '#dc2626'

def vn(x, d): return f'{Decimal(str(x)).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP):,}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def pct(k, p):
    r = R.get(k)
    if not r or r.get('v') is None or not r.get(p) or not r[p][0]: return None
    if LOAI[k] == 'ls': return round(r['v'] - r[p][0], 2)
    return round((r['v'] / r[p][0] - 1) * 100, 2 if LOAI[k] == 'fx' else 1)
def cl(x): return '' if not x else ('up' if x > 0 else 'dn')
def do(x, k): return vn(abs(x), 1 if LOAI[k] == 'hang' else 2) + (' điểm %' if LOAI[k] == 'ls' else '%')
def sg(x, k): return '—' if x is None else ('+' if x > 0 else '−' if x < 0 else '') + (vn(abs(x), 2) if LOAI[k] == 'ls' else do(x, k))
def spark(s):
    if not s or len(s) < 15: return ''
    lo, hi = min(s), max(s); w, h = 150, 34
    p = [(4 + i * (w - 8) / (len(s) - 1), h - 5 - (v - lo) / ((hi - lo) or 1) * (h - 10)) for i, v in enumerate(s)]
    c = GRN if s[-1] > s[0] else RED if s[-1] < s[0] else '#9aa3b8'
    return (f'<svg width="{w}" height="{h}"><polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in p)}" fill="none" stroke="{c}" '
            f'stroke-width="2.2" stroke-linejoin="round"/><circle cx="{p[-1][0]:.1f}" cy="{p[-1][1]:.1f}" r="3.4" fill="{c}"/></svg>')

manh = []
for k, ten, dv, d in TAT:
    a, b = pct(k, '1D'), pct(k, '1W')
    ly = [(x, t) for x, t, n in ((a, 'trong 1 ngày', NGUONG_RIENG.get(k, NGUONG[LOAI[k]])[0]), (b, 'trong 1 tuần', NGUONG_RIENG.get(k, NGUONG[LOAI[k]])[1])) if x is not None and abs(x) >= n and not R[k].get('khong_bao')]
    if ly: manh.append((k, ten, dv, d, ly))
nong = {m[0] for m in manh}

rows = ''
for nhom, ds in NHOM:
    rows += f'<tr class="g"><td colspan="6">{nhom}</td></tr>'
    for k, ten, dv, d, _ in ds:
        r = R.get(k)
        co = bool(r) and r.get('v') is not None
        nd = f' · {r["d"][8:]}/{r["d"][5:7]}' if co and r.get('d') else ''
        o = lambda p: f'<td class="n {cl(pct(k, p))}">{sg(pct(k, p), k)}</td>'
        rows += (f'<tr class="{"hot" if k in nong else ""}"><td><b>{ten}</b><small>{dv}{nd}</small></td>'
                 f'<td class="n v">{vn(r["v"], d) if co else "—"}</td>{o("1D")}{o("1W")}{o("YTD")}<td class="s">{spark(r.get("s")) if co else ""}</td></tr>')

if manh:
    li = ''
    for k, ten, dv, d, ly in manh:
        ct = ' và '.join(f'<b class="{cl(x)}">{"tăng" if x > 0 else "giảm"} {do(x, k)}</b> {t}' for x, t in ly)
        li += f'<li><b>{ten}</b> {ct}, hiện {vn(R[k]["v"], d)}{"" if dv[0] == "%" else " "}{dv}.</li>'
    canh = f'<div class="card al"><div class="t">Lưu ý: biến động mạnh</div><ul>{li}</ul></div>'
else:
    canh = '<div class="card ok"><b>Không có mặt hàng nào biến động mạnh.</b> Ngưỡng hàng hoá: ±3% trong 1 ngày hoặc ±7% trong 1 tuần.</div>'

thu = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật'][NGAY.weekday()]
nguon = ', '.join(n for n, k in (('Yahoo Finance', 'wti'), ('Sina Finance (sàn Thượng Hải)', 'steel'), ('SteelOnline (thép Hòa Phát)', 'steelvn'), ('Financial Times (dầu FO)', 'fo'), ('NHNN qua Dữ Liệu Kinh Tế - dulieukinhte.com và báo chí (lãi suất liên ngân hàng)', 'lnh_on')) if k in LOAI)
html = f'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;font-family:Inter,"Noto Sans",Arial,sans-serif;background:#f3f5fa;color:#1f2a44}}
.top{{height:118px;background:linear-gradient(105deg,#1c2541,#2a2350);position:relative;padding:26px 34px;color:#fff}}
.top::after{{content:"";position:absolute;left:0;right:0;bottom:0;height:6px;background:linear-gradient(90deg,#f05a22,#e3262f 50%,#b81d2b)}}
.brand{{font-weight:900;font-size:30px;letter-spacing:.5px}}.brand span{{color:#f5733a}}
.brand small{{display:block;font-size:17px;font-weight:500;color:#cbd2e4;margin-top:4px}}
.date{{position:absolute;right:34px;top:26px;text-align:right}}.date em{{font-style:normal;font-size:17px;font-weight:700;color:#f5733a;letter-spacing:1.5px}}
.date b{{display:block;font-size:28px;font-weight:800;margin-top:4px}}
.wrap{{padding:22px 28px 0}}
.card{{background:#fff;border-radius:16px;box-shadow:0 2px 10px rgba(28,37,65,.08);padding:18px 22px;margin-bottom:16px}}
.al{{border-left:8px solid #e3262f}}.ok{{font-size:20px;line-height:1.5}}
.t{{font-size:24px;font-weight:800;color:#e3262f;margin-bottom:8px}}
ul{{list-style:none}}li{{font-size:22px;line-height:1.5;margin-bottom:4px}}
.up{{color:{GRN}}}.dn{{color:{RED}}}
table{{width:100%;border-collapse:collapse}}
th{{font-size:16px;font-weight:700;color:#6b7280;text-align:right;padding:4px 10px 10px}}th:first-child{{text-align:left}}th:last-child{{text-align:center}}
td{{padding:5px 10px;border-top:1px solid #eef0f5;font-size:21px;vertical-align:middle}}
td b{{display:block;font-size:20px;line-height:1.25;color:#1c2541;white-space:nowrap}}td small{{display:block;font-size:15px;line-height:1.25;color:#6b7280}}
.n{{text-align:right;font-weight:700;white-space:nowrap}}.v{{font-size:23px;font-weight:800;color:#1c2541}}.s{{text-align:center;width:170px}}.s svg{{display:inline-block;vertical-align:middle}}
.g td{{font-size:16px;font-weight:800;letter-spacing:1px;color:#f05a22;background:#fff7f3;padding:3px 10px;border-top:0}}
.hot td{{background:#fff1f1}}
.ft{{margin:0 28px;padding:14px 20px;border-radius:12px;background:#1c2541;color:#fff;display:flex;justify-content:space-between;align-items:center}}
.ft b{{font-size:22px;color:#f5733a}}.ft span{{font-size:17px;color:#cbd2e4}}
.src{{font-size:15px;color:#6b7280;margin:12px 28px 0;padding-bottom:22px;line-height:1.5}}
</style></head><body>
<div class="top"><div class="brand">ĐỨC DŨNG <span>ENTERPRISING</span><small>Hàng hoá · Tỷ giá · Lãi suất</small></div>
<div class="date"><em>GIÁ HÀNG HOÁ</em><b>{thu}, {NGAY:%d/%m/%Y}</b></div></div>
<div class="wrap">{canh}
<div class="card"><table><tr><th>Mặt hàng</th><th>Giá</th><th>1 ngày</th><th>1 tuần</th><th>Từ đầu năm</th><th>1 tháng qua</th></tr>{rows}</table></div></div>
<div class="ft"><span>Tư vấn đầu tư · Hotline/Zalo</span><b>0968.598.975</b></div>
<div class="src">Nguồn: {nguon} · Cập nhật lúc {GIO} · Ngày cạnh đơn vị là ngày của mức giá. Riêng lãi suất, mức thay đổi tính bằng điểm phần trăm.<br>Thông tin chỉ mang tính tham khảo, không phải khuyến nghị đầu tư.</div>
</body></html>'''
open(sys.argv[4], 'w', encoding='utf-8').write(html)
for k, ten, *_ in TAT:
    print(ten, (R.get(k) or {}).get('v'), sg(pct(k, '1D'), k), sg(pct(k, '1W'), k), sg(pct(k, 'YTD'), k))
print('BIẾN ĐỘNG MẠNH:', '; '.join(f'{m[1]} ' + ', '.join(f'{sg(x, m[0])} {t}' for x, t in m[4]) for m in manh) or 'không có')
print('THIẾU:', ', '.join(THIEU) or 'không')
tin = f'Giá hàng hoá {NGAY:%d/%m/%Y}\n'
if manh:
    tin += '⚠️ Lưu ý: biến động mạnh\n' + '\n'.join(
        f'{"🔺" if ly[0][0] > 0 else "🔻"} {ten} ' + ' và '.join(f'{"tăng" if x > 0 else "giảm"} {do(x, k)} {lt}' for x, lt in ly)
        + f', hiện {vn(R[k]["v"], d)}{"" if dv[0] == "%" else " "}{dv}' for k, ten, dv, d, ly in manh)
else:
    tin += 'Không có mặt hàng nào biến động mạnh.'
if len(sys.argv) > 5:
    open(sys.argv[5], 'w', encoding='utf-8').write(tin)
