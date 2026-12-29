"""Gửi bản tin ảnh vào nhóm Zalo qua Zalo Bot Platform.

  python zalo.py kiem-tra    kiểm tra Bot Token, xem có webhook không
  python zalo.py ma-nhom     chờ tin nhắn nhắc tên bot, in ra mã nhóm
  python zalo.py gui         gửi các ảnh ghi trong lenh-gui.json

Kho này công khai nên nhật ký chạy ai cũng xem được:
không in token, nội dung tin nhắn hay tên người gửi.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://bot-api.zaloplatforms.com"
GIO_VN = timezone(timedelta(hours=7))


def loi(noi_dung):
    print(f"::error::{noi_dung}")
    sys.exit(1)


def goi(ham, du_lieu=None, timeout=60):
    token = os.environ.get("ZALO_BOT_TOKEN", "").strip()
    if not token:
        loi("Chưa có Bot Token (secret ZALO_BOT_TOKEN).")
    yeu_cau = urllib.request.Request(
        f"{API}/bot{token}/{ham}",
        data=json.dumps(du_lieu or {}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(yeu_cau, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except ValueError:
            return {"ok": False, "error_code": e.code, "description": "HTTP lỗi"}
    except (OSError, ValueError) as e:
        return {"ok": False, "error_code": None, "description": type(e).__name__}


def mo_ta_loi(kq):
    return f"mã {kq.get('error_code')}: {kq.get('description')}"


def kiem_tra():
    kq = goi("getMe")
    if not kq.get("ok"):
        loi(f"Bot Token không dùng được ({mo_ta_loi(kq)}).")
    print("Bot Token hợp lệ.")
    web = goi("getWebhookInfo")
    if web.get("ok") and (web.get("result") or {}).get("url"):
        print("::warning::Bot đang đặt webhook, chức năng ma-nhom sẽ không chạy.")


def tim_chat(du_lieu):
    """Tìm mọi mục 'chat' trong dữ liệu trả về, bất kể lồng ở đâu."""
    if isinstance(du_lieu, dict):
        chat = du_lieu.get("chat")
        if isinstance(chat, dict) and chat.get("id"):
            yield str(chat["id"]), str(chat.get("chat_type", "?"))
        for gia_tri in du_lieu.values():
            yield from tim_chat(gia_tri)
    elif isinstance(du_lieu, list):
        for muc in du_lieu:
            yield from tim_chat(muc)


def ma_nhom(giay=300):
    kiem_tra()
    print("Đang chờ: hãy vào nhóm Zalo, gõ @tên-bot và gửi một tin.", flush=True)
    da_thay, han, loi_cuoi = set(), time.time() + giay, None
    while time.time() < han:
        kq = goi("getUpdates", {"timeout": 30}, timeout=45)
        if not kq.get("ok"):
            loi_cuoi = mo_ta_loi(kq)
            time.sleep(2)
            continue
        for ma, loai in tim_chat(kq.get("result")):
            if ma not in da_thay:
                da_thay.add(ma)
                print(f"::notice::Loại {loai} - mã: {ma}", flush=True)
                if loai.upper() != "PRIVATE":
                    return
    if not da_thay:
        loi(f"Chưa nhận được tin nào. Phản hồi gần nhất: {loi_cuoi}")


def anh_san_sang(url):
    for lan in range(6):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                if r.status == 200:
                    return True
        except OSError:
            pass
        time.sleep(5)
    return False


def gui():
    with open("lenh-gui.json", encoding="utf-8") as f:
        lenh = json.load(f)
    nay = datetime.now(GIO_VN)
    # Cho phép cả hôm qua, phòng khi bản tin làm xong sau nửa đêm.
    hop_le = [(nay - timedelta(days=n)).strftime("%Y-%m-%d") for n in (0, 1)]
    if lenh.get("ngay") not in hop_le:
        loi(f"Lệnh gửi của ngày {lenh.get('ngay')} đã cũ: không gửi.")
    with open("nhom.json", encoding="utf-8") as f:
        nhom = [n["ma"] for n in json.load(f) if n.get("gui")]
    if not nhom:
        loi("Chưa có nhóm nào được bật trong nhom.json.")
    if not lenh.get("anh") and not lenh.get("loi_chao"):
        loi("Lệnh gửi không có ảnh hay tin nhắn nào.")

    goc = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{os.environ['GITHUB_SHA']}/"
    anh = [(goc + a["file"], a.get("chu_thich", "")) for a in lenh.get("anh", [])]
    # Kiểm tra đủ ảnh trước, để không gửi dở dang.
    for url, _ in anh:
        if not anh_san_sang(url):
            loi(f"Không mở được ảnh {url}")

    hong = 0
    for thu_tu, ma in enumerate(nhom, 1):
        if lenh.get("loi_chao"):
            kq = goi("sendMessage", {"chat_id": ma, "text": lenh["loi_chao"][:2000]})
            if kq.get("ok"):
                print(f"Nhóm {thu_tu}, lời chào: đã gửi")
            else:
                hong += 1
                print(f"::error::Nhóm {thu_tu}, lời chào: lỗi {mo_ta_loi(kq)}")
            time.sleep(2)  # để lời chào hiện trước ảnh
        for so, (url, chu_thich) in enumerate(anh, 1):
            tin = {"chat_id": ma, "photo": url}
            if chu_thich:
                tin["caption"] = chu_thich[:2000]
            # Không tự gửi lại khi lỗi: có thể ảnh đã tới nơi, gửi lại sẽ bị trùng.
            kq = goi("sendPhoto", tin)
            if kq.get("ok"):
                print(f"Nhóm {thu_tu}, ảnh {so}: đã gửi")
            else:
                hong += 1
                print(f"::error::Nhóm {thu_tu}, ảnh {so}: lỗi {mo_ta_loi(kq)}")
            time.sleep(1)
    if hong:
        sys.exit(1)


if __name__ == "__main__":
    lenh_chay = {"kiem-tra": kiem_tra, "ma-nhom": ma_nhom, "gui": gui}
    if len(sys.argv) != 2 or sys.argv[1] not in lenh_chay:
        sys.exit(__doc__)
    lenh_chay[sys.argv[1]]()
