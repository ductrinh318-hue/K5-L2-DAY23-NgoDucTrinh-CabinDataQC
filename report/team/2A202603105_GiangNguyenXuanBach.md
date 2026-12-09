# Báo cáo cá nhân · Day 23

- MSSV: `2A202603105`
- Họ và tên: Giang Nguyễn Xuân Bách
- Tên nhóm: NgoDucTrinh (L2)

## Phần việc và bằng chứng

- **Hoàn thành `TODO-1` (`todo1_hoso_phieu`) và bỏ `hoso_thieu_phieu_co_ban` trong `src/kiem_cabin.py`:**
  - Chỉ kiểm tra phiếu đồng ý cho clip `source=real` (loại bỏ 21 cờ nhầm trên ảnh `synth` ở lô luyện).
  - Bắt đủ 4 mã quy tắc: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia`, `trang_thai != da_rut`).
- **Hoàn thành `TODO-2` (`todo2_hoso_chia_tap_ma_tran`) trong `src/kiem_cabin.py`:**
  - Kiểm tra `chia_tap.csv`: bắt `synth_trong_test` (`source` là `synth`/`synthetic` nằm ở `test`) và `ro_ri_nguoi` (một `person_id` xuất hiện ở cả `train` và `test`).
  - Kiểm tra ma trận phủ `(phu_kien, light)` từ `nguoi_tham_gia.csv` và `muc_tieu.json`: bắt `o_thieu` với các ô có số clip thật nhỏ hơn `muc_tieu_moi_o`.
- **Tích hợp script & chạy lô `CAB-B01`:**
  - Tích hợp `todo3_dms_su_kien_vs_frame` (Bảo rà lại, sửa 2 ca sinh cờ trùng với sự kiện ngược chiều/quá ngắn), chạy đạt `100.0%` recall bắt buộc (`26/26`), `96.3%` precision bắt buộc (`40/40` điểm script bắt buộc) trên `luyen/CAB-L01`, `10/10` unit tests pass.
  - Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sinh `56` cờ trên lô `CAB-B01`.
- **Xác nhận 5 cờ hồ sơ trên `lo/CAB-B01` (`I-022` đến `I-026` trong `ket-qua/issue_list.csv`):**
  - `I-022` (`cab_2019.mp4`, `danh_tinh`): `hop_le` — `ghi_chu='GPS tắt khi thu'`, không chứa tọa độ.
  - `I-023` (`Nguyen_Van_An_ngap.mp4`, `danh_tinh`): `loi_that` — lộ họ tên thật trong tên file (`P001`).
  - `I-024` (`cab_2252.mp4`, `danh_tinh`): `loi_that` — lộ tọa độ `GPS 21.0285,105.8542` trong `ghi_chu`.
  - `I-025` (`cab_2033.mp4`, `thieu_phieu`): `loi_that` — clip `real` thiếu `consent_id`.
  - `I-026` (`cab_2042.mp4`, `phieu_khong_hop_le`): `loi_that` — phiếu `C021` (`P021`) có `trang_thai=da_rut`.

## Điều rút ra

- **Cờ cần kiểm tay (`I-022`, `cab_2019.mp4`):** Checker `hoso_danh_tinh_co_ban` bắt theo từ khóa `GPS` nên gắn cờ cả dòng có `ghi_chu="GPS tắt khi thu"`. Khi mở `manifest.csv` kiểm tra trực tiếp mới thấy dòng này không hề chứa tọa độ vị trí, nên quyết định là `hop_le` chứ không sửa/xóa hàng loạt theo cờ máy.
- **Lỗi có thể bỏ lọt ở hồ sơ:** Nếu tên thật được viết thường hoặc không theo mẫu `Ho_Ten` (ví dụ `tran.thi.binh_...`), hoặc tọa độ GPS ghi không kèm chữ `GPS`, rule cơ bản sẽ bỏ lọt; cần bổ sung regex nâng cao nhưng vẫn phải giữ bước rà soát lại các ca biên.
