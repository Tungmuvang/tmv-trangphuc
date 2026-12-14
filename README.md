# Kho trang phục TMV

Kho áo online cho panel **TMV Ảnh Thẻ** (Photoshop). Panel đọc `catalog.json` tại:

```
https://raw.githubusercontent.com/Tungmuvang/tmv-trangphuc/main/catalog.json
```

## Thêm / sửa mẫu

1. Bỏ file áo (PNG nền trong suốt, PSD, JPG) vào `NguonAo\<Tên nhóm>\`, ví dụ:
   - `NguonAo\Áo nam\Vest đen 1.png`
   - `NguonAo\Áo dài\DATA\...` + `NguonAo\Áo dài\XEM\...` (kiểu TMV VIP cũng được)
2. Chạy `python tao_danh_muc.py` để tạo `data\`, `thumbs\` và `catalog.json`.
3. Đẩy lên GitHub:
   ```
   git add -A
   git commit -m "Cập nhật mẫu"
   git push
   ```

Thư mục `NguonAo` không bị đẩy lên. Mỗi file phải dưới 95 MB. Sau khi push, khoảng 5 phút sau bấm **Cập nhật danh mục** trong panel sẽ thấy mẫu mới.
Mẫu nào sửa file thì panel tự tải lại bản mới (nhận ra nhờ mã `hash`).
