# ban-tin-zalo

Tự động đăng ảnh bản tin của Đức Dũng Enterprising vào nhóm Zalo.

1. Ảnh được đưa vào `anh/YYYY-MM-DD/`, cùng lúc cập nhật `lenh-gui.json`.
2. Khi `lenh-gui.json` thay đổi, GitHub chạy `zalo.py gui` và bot đăng ảnh vào nhóm.

`lenh-gui.json`:

```json
{"ngay": "2026-12-30", "loai": "sang", "anh": [{"file": "anh/2026-12-30/sang.jpg", "chu_thich": "Morning Brief 30/12"}]}
```

`ngay` phải là hôm nay hoặc hôm qua (giờ Việt Nam), nếu không sẽ không gửi.

Bản tin sáng (`sang`) có thêm lời chào gửi trước ảnh, sửa câu chữ ở `LOI_CHAO` trong `dang.py`.

`dang.py` làm cả hai bước trên và chờ kết quả; mỗi loại chỉ gửi một lần mỗi ngày.

Cài đặt:

- Secret (Settings → Secrets and variables → Actions) `ZALO_BOT_TOKEN`: mã bot. Kho công khai, không bao giờ ghi mã này vào file.
- `nhom.json`: danh sách nhóm nhận tin. `"gui": false` là tạm tắt nhóm đó. Lấy mã nhóm mới bằng việc `ma-nhom` trong tab Actions.

Giá hàng hoá: `.github/workflows/gia-hang-hoa.yml` tự chạy 8:07 sáng thứ Hai đến thứ Sáu, không cần máy tính.
`gia_hang_hoa.py` lấy giá, `hh_build.py` dựng ảnh và câu lưu ý, `zalo.py` gửi. Chạy tay trong tab Actions: `thu` chỉ làm ảnh vào `anh/thu/`, `gui` thì gửi vào nhóm.

Tin dịp lễ: sửa nội dung và ngày trong `lich-nhan.json` (`buoi`: `sang` 8:03, `chieu` 16:47); `nhan-tin.yml` tự gửi. `ngay-nghi.json`: ngày nghỉ, không gửi giá hàng hoá.
