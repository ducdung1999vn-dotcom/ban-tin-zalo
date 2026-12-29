# ban-tin-zalo

Tự động đăng ảnh bản tin của Đức Dũng Enterprising vào nhóm Zalo.

1. Ảnh được đưa vào `anh/YYYY-MM-DD/`, cùng lúc cập nhật `lenh-gui.json`.
2. Khi `lenh-gui.json` thay đổi, GitHub chạy `zalo.py gui` và bot đăng ảnh vào nhóm.

`lenh-gui.json`:

```json
{"ngay": "2026-12-30", "loai": "sang", "anh": [{"file": "anh/2026-12-30/sang.jpg", "chu_thich": "Morning Brief 30/12"}]}
```

`ngay` phải là hôm nay (giờ Việt Nam), nếu không sẽ không gửi.

Cài đặt:

- Secret (Settings → Secrets and variables → Actions) `ZALO_BOT_TOKEN`: mã bot. Kho công khai, không bao giờ ghi mã này vào file.
- `nhom.json`: danh sách nhóm nhận tin. `"gui": false` là tạm tắt nhóm đó. Lấy mã nhóm mới bằng việc `ma-nhom` trong tab Actions.
