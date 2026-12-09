# Báo cáo cá nhân · Day 23

- MSSV: 2A202603065
- Họ và tên: Đặng Hoàng Gia
- Tên nhóm: NgoDucTrinh

## Phần việc và bằng chứng

**TODO-5: Kiểm tra cấu trúc Facial Landmark 50 điểm (Bài 3)** (`src/kiem_cabin.py`, hàm `todo5_bai3_cau_truc`, các mã `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`):
- Duyệt từng `(clip, frame)` trong `face_points.csv`, kiểm tra trùng `point_id` trong cùng `group`, thiếu hẳn skeleton trong 7 nhóm `SKELETON`, điểm có đồng thời `occluded=1` và `outside=1`, và kiểm tra trái/phải **theo ảnh** (`mean(x)` của `mattrai` 14–21 phải nhỏ hơn `matphai` 22–29; `longmaytrai` 0–4 phải nhỏ hơn `longmayphai` 5–9). Các frame lỗi liên tiếp được gộp bằng `gop_frame()`.
- Lô luyện CAB-L01: bắt đúng 3/3 lỗi Bài 3 (`cab_9002` `160-190` `dao_trai_phai`; `cab_9003` `40-49` `trung_point_id`; `cab_9003` `300-310` `occ_va_out`) và không cờ nhầm ca khẩu trang `cab_9004` (`mouth=occluded`, môi `outside=1` nhưng `occluded=0`).
- Lô chấm CAB-B01: phát hiện 4 đoạn lỗi (`cab_1002` `30-60` `dao_trai_phai`; `cab_1005` `200-209` `trung_point_id`; `cab_1006` `20-80` `thieu_skeleton`; `cab_1006` `220-230` `occ_va_out`).

**TODO-7: Kiểm tra Human Pose 17 điểm (Bài 4)** (`src/kiem_cabin.py`, hàm `todo7_bai4_pose`, các mã `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`):
- Với mỗi box `person`, kiểm tra thiếu skeleton pose, điểm vừa `occluded=1` vừa `outside=1`, số điểm Visible nhỏ hơn 6 (khi còn mốc đầu 1–5) mà `scope` khác `UNCERTAIN_SCOPE`, và đảo trái/phải theo ảnh trên vai `x(7) < x(6)` và hông `x(13) < x(12)` (**không** kiểm tra cổ tay 10–11 để tránh cờ nhầm khi khoanh tay).
- Lô luyện CAB-L01: bắt đúng 2/2 lỗi pose (`ảnh 10 ann=54` `pose_dao_lr`; `ảnh 12 ann=69` `pose_thieu_scope`), và không cờ nhầm ca khoanh tay hợp lệ ở `ảnh 11 ann=63`.
- Lô chấm CAB-B01: phát hiện 4 lỗi pose (`ảnh 23 ann=160` `pose_dao_lr`; `ảnh 26 ann=180` `pose_occ_out`; `ảnh 28 ann=194` `pose_thieu_scope`; `ảnh 31 ann=206` `thieu_pose`), đồng thời bỏ qua đúng 2 ca hợp lệ là `ảnh 24 ann=166` (khoanh tay) và `ảnh 29 ann=198` (`scope=UNCERTAIN_SCOPE`).

**Xác nhận 5 cờ OMS trên lô CAB-B01** (`ket-qua/issue_list.csv`, ảnh cắt trong `ket-qua/issue/` qua `src/xem.py oms`):
- `I-005` (ảnh `23`, `ann=160`, `pose_dao_lr`): lỗi thật ở ghế S2, vai `x(7)=391.1 > x(6)=219.1` và hông `x(13)=359.5 > x(12)=247.9`, toàn bộ điểm L/R bị đảo ngược.
- `I-006` (ảnh `26`, `ann=180`, `pose_occ_out`): lỗi thật ở ghế S3, điểm đầu gối `14=(995.0, 363.7)` bị lưng ghế trước che khuất (trong khung ảnh) nhưng gắn đồng thời `occluded=1` và `outside=1`; cần sửa `outside=0`.
- `I-007` (ảnh `28`, `ann=194`, `pose_thieu_scope`): lỗi thật ở ghế S4, chỉ có 5/17 điểm Visible (mốc đầu 1–5) nhưng thiếu `scope=UNCERTAIN_SCOPE`.
- `I-008` (ảnh `31`, `ann=206`, `thieu_pose`): lỗi thật ở ghế S3, box `person #206` đã có nhãn và mặt nạ dây `#207/#208` nhưng thiếu hoàn toàn skeleton trong `pose_points.csv`.
- `I-009` (ảnh `3`, `ann=15;18`, `trung_ghe`): lỗi thật ở hàng ghế sau, `#15` ngồi S5 và `#18` ngồi giữa hàng sau (vùng S4, dây `#19/#20` gán S4) nhưng `#18` bị gán nhầm `seat=S5`.

**Kiểm chéo TODO-4 của Trinh** (`todo4_dms_ear`, ngưỡng EAR theo từng clip):
- Đã kiểm tra trên các clip đeo kính ở cả hai lô: trong `CAB-L01`, `cab_9002` (`P005`, `kinh`) có trung vị EAR lúc mở là `0.2159` cho cả hai mắt và **không** bị cờ nhầm `ear_vs_nhan`; trong `CAB-B01`, `cab_1003` (`P017`, `kinh`) có trung vị `0.2099` (`mattrai`) / `0.2183` (`matphai`) và chỉ gắn cờ đúng đoạn `154-171` của `mattrai` (lệch điểm). Kết quả: `TODO-4` dùng trung vị riêng của từng clip đúng theo guideline.

## Điều rút ra

Khi mở ảnh đối chứng `ảnh 23` (`I-005`) và `ảnh 24` (`ann=166`), cả hai đều có cổ tay bắt chéo (`x(11) > x(10)` ở `ảnh 24`), nhưng chỉ `ảnh 23` bị đảo vai/hông (`x(7) >= x(6)` và `x(13) >= x(12)`). Nếu viết quy tắc kiểm đảo L/R áp dụng cho cả cổ tay thì sẽ gắn cờ nhầm người khoanh tay hợp lệ; vì vậy kiểm tra theo vai và hông rồi mở ảnh xác nhận là bắt buộc.

Script `TODO-5` và `TODO-7` vẫn có thể bỏ lọt hai trường hợp: (1) điểm đặt sai vị trí giải phẫu nhưng vẫn đúng thứ tự trái/phải và không `occ+out` (ví dụ điểm gối/cổ chân bị đặt lệch nhẹ hoặc hoán đổi hai mắt cùng bên), và (2) thiếu một vài điểm đơn lẻ trong một skeleton Bài 3 trong khi các điểm còn lại của skeleton đó vẫn có dòng (vì `thieu_skeleton` chỉ kiểm tra khi cả skeleton biến mất hoàn toàn). Để giảm rủi ro bỏ lọt, cần kiểm tra thêm tỷ lệ điểm thiếu từng skeleton và rà mẫu ngẫu nhiên các ảnh/clip không bị cờ khi tổng hợp lô.
