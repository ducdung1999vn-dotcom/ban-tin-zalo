"""Bản thử: in giá đọc được từ từng nguồn. Không gửi gì vào Zalo, không dùng Bot Token."""
import datetime, json, re, urllib.request

def tai(u, h={}):
    r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', **h})
    with urllib.request.urlopen(r, timeout=30) as x:
        return x.read().decode('utf-8', 'replace')

def yahoo(s):
    j = json.loads(tai(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=1y&interval=1d'))['chart']['result'][0]
    g = j['meta'].get('gmtoffset', 0)
    c = [(datetime.datetime.fromtimestamp(t + g, datetime.timezone.utc).strftime('%Y-%m-%d'), v)
         for t, v in zip(j['timestamp'], j['indicators']['quote'][0]['close']) if v is not None]
    return j['meta'].get('shortName'), j['meta'].get('currency'), len(c), c[0], c[-7:]

def sina(s):
    t = tai(f'https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_x=/InnerFuturesNewService.getDailyKLine?symbol={s}',
            {'Referer': 'https://finance.sina.com.cn'})
    d = json.loads(t[t.index('(') + 1:t.rindex(')')])
    return len(d), [(x['d'], x['c']) for x in d[-7:]]

def quanh(u, mau, truoc=200, sau=700):
    t = tai(u); m = re.search(mau, t)
    return len(t), t[max(0, m.start() - truoc):m.start() + sau] if m else 'không thấy'

VIEC = [(yahoo, (s,)) for s in ('GC=F', 'BZ=F', 'CL=F', 'HRC=F', 'TIO=F', 'MTF=F', 'ZR=F', 'UFV=F', 'ZC=F', 'SB=F', 'CT=F', 'LBR=F',
                                 'DX-Y.NYB', '%5ETNX', 'VND=X')]
VIEC += [(sina, (s,)) for s in ('RB0', 'I0', 'SP0', 'RU0', 'NR0', 'NI0')]
VIEC += [(quanh, ('https://steelonline.vn/price-list', r'D10 CB300')), (quanh, ('https://steelonline.vn/price-list', r'Miền Bắc 30 ngày qua', 1500, 200)),
         (quanh, ('https://chogia.vn/ngoai-te/usd-cho-den/', r'Giá bán')),
         (quanh, ('https://markets.ft.com/data/commodities/tearsheet/historical?s=100586175', r'2026</span>'))]
for f, a in VIEC:
    try:
        print('>>', a[0], f(*a))
    except Exception as e:
        print('>>', a[0], 'LỖI', repr(e)[:160])
