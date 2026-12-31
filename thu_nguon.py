"""Bản thử đọc trang lãi suất liên ngân hàng. Không gửi Zalo, không dùng Bot Token."""
import html, re, urllib.request
for u in ('https://nmquan.vn/robots.txt','https://dulieukinhte.com/robots.txt','https://nmquan.vn/data/lai-suat/lien-ngan-hang','https://dulieukinhte.com/du-lieu/lai-suat-dieu-hanh-lien-ngan-hang-391'):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
        t = r.read().decode('utf-8', 'replace'); print('KQ', u, r.status, len(t))
        if 'robots' in u: print('RB', repr(t[:900])); continue
        dong = re.findall(r'<tr\b.*?</tr>', t, re.S); print('KQ so dong', len(dong))
        n = 0
        for i, d in enumerate(dong):
            s = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in re.findall(r'<t[hd]\b[^>]*>(.*?)</t[hd]>', d, re.S)]
            if i < 4 or re.search(r'qua đêm|3 tháng', ' '.join(s[:2]), re.I) or re.search(r'\d\d-\d\d-\d{4}', s[0] if s else ''):
                n += 1
                if n < 22: print('DG', i, len(s), s[:14])
        for m in list(re.finditer(r'2026-12-2[89]|29-12-2026|29/12/2026', t))[:6]: print('NG', repr(t[max(0, m.start()-120):m.end()+120]))
    except Exception as e: print('KQ', u, 'LỖI', repr(e)[:200])
