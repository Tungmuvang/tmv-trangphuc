# Kho trang phục TMV

Gói tài nguyên trang phục cho panel **TMV Ảnh Thẻ** (Photoshop).

- `packs.json`: danh sách gói. Panel đọc file này qua `raw.githubusercontent.com`.
- Mỗi nhóm (AONAM, AONU, AODAI…) là một file zip trong mục **Releases**, tag `goi`.
- Trong panel, bấm **Tải tài nguyên**: panel tải các zip về rồi giải nén ra `<thư mục chọn>\<NHÓM>\XEM` và `\DATA`. Phiên bản đã tải được ghi trong `.tmv_goi.json`.

## Thêm hoặc cập nhật gói

Nguồn phải có cấu trúc kiểu TMV VIP: `<NHÓM>\DATA\<tab con>\*.png|psd` và `<NHÓM>\XEM\<tab con>\*.png`, ảnh nhỏ cùng tên với file trong DATA.

```
python tao_goi.py "E:\New folder\TMVDATA\ANHTHE" --nhom AONAM,AODAI --dang
```

- Bỏ `--nhom` để đóng gói tất cả các nhóm.
- `--toi-da 6`: mỗi nhóm chỉ lấy 6 mẫu, dùng để thử.
- `--dang`: đưa zip lên Releases và push `packs.json`.

Mỗi zip phải dưới 2 GB. Gói nào đổi nội dung thì panel báo **Có bản mới**.
