"""Bản thử: xem GitHub có đọc được trang lãi suất của Ngân hàng Nhà nước không. Không gửi gì vào Zalo, không dùng Bot Token."""
import html, re, urllib.request
for u in ('https://sbv.gov.vn/vi/l%C3%A3i-su%E1%BA%A5t1', 'https://sbv.gov.vn/en/l%C3%A3i-su%E1%BA%A5t1'):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
        t = r.read().decode('utf-8', 'replace')
        s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', t, flags=re.S)))
        i = s.find('Qua đêm'); print('KQ', u, r.status, len(t), i, s[max(0, i - 250):i + 500])
        j = t.find('Qua đêm'); print('MA', repr(t[max(0, j - 200):j + 900]))
    except Exception as e: print('KQ', u, 'LỖI', repr(e)[:200])
