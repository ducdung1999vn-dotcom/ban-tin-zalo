"""Bản thử 2: xem cách trang SteelOnline ghi giá thép và tên hợp đồng tháng của Yahoo/Sina. Không gửi gì vào Zalo."""
import json, re, urllib.request
def tai(u, h={}):
    r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', **h})
    with urllib.request.urlopen(r, timeout=30) as x: return x.read().decode('utf-8', 'replace')
t = tai('https://steelonline.vn/price-list')
for m in list(re.finditer(r'15120|15\.120|15,120|D10', t))[:4]: print('THEP', m.start(), repr(t[max(0, m.start()-300):m.start()+200]))
for m in list(re.finditer(r'30 ng|new Chart|datasets', t))[:3]: print('CHART', m.start(), repr(t[max(0, m.start()-900):m.start()+500]))
for s in ('GCG27.CMX','BZH27.NYM','BZG27.NYM','CLG27.NYM','HRCF27.CMX','HRCG27.CMX','TIOF27.CMX','ZRH27.CBT','ZCH27.CBT','SBH27.NYB','CTH27.NYB','LBRH27.CME','UFVF27.CBT','UFVF27.CME'):
    try:
        j = json.loads(tai(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=3mo&interval=1d'))['chart']['result'][0]
        c = [round(v, 3) for v in j['indicators']['quote'][0]['close'] if v is not None]; print('HD', s, len(c), c[-7:])
    except Exception as e: print('HD', s, 'LỖI', repr(e)[:100])
for s in ('RB2705','RB2703','RU2705','SP2703','SP2705','NI2702','NI2701'):
    try:
        x = tai(f'https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_x=/InnerFuturesNewService.getDailyKLine?symbol={s}', {'Referer': 'https://finance.sina.com.cn'})
        d = json.loads(x[x.index('(')+1:x.rindex(')')]); print('HD', s, len(d), [(y['d'][5:], y['c'][:-4]) for y in d[-6:]])
    except Exception as e: print('HD', s, 'LỖI', repr(e)[:100])
