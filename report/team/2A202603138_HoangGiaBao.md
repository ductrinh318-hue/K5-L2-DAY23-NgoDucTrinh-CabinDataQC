# Báo cáo cá nhân · Day 23

- MSSV: `2A202603138`
- Họ và tên: Hoàng Gia Bảo
- Tên nhóm: NgoDucTrinh (L2)

## Phần việc và bằng chứng

- **TODO-3 (`todo3_dms_su_kien_vs_frame`) — sự kiện ↔ nhãn frame.** Nhận phần code đã được Bách tích hợp vào `src/kiem_cabin.py`, rà lại 4 quy tắc và kiểm bằng lô luyện:
  - `su_kien_vs_frame`: `eyes_closed` không được chứa frame `eye=open`; `yawn`/`phone` phải có ≥50% frame khớp.
  - `frame_thieu_su_kien`: đoạn `eye=closed ≥16`, `mouth=yawn ≥30`, `gaze=phone ≥30` mà không sự kiện nào phủ ≥50%.
  - `gia_tri_khong_hop_le`: nhãn eye/mouth/head/gaze ngoài `GIA_TRI`; `chong_lan`: hai sự kiện cùng loại chồng nhau.
  - Lô luyện: **40 cờ, precision 96.3%, recall 100% (26/26), 40/40 điểm script**; riêng TODO-3 bắt 4 cờ (2 `su_kien_vs_frame`, 2 `frame_thieu_su_kien`). 10/10 unit test trong `tests/` đạt.
  - Lô chấm: 7 cờ TODO-3 trên `ket-qua/report_CAB-B01.csv` (3 `su_kien_vs_frame`, 2 `frame_thieu_su_kien`, 1 `gia_tri_khong_hop_le`, 1 `chong_lan`).
  - **Rà lại lần cuối, sửa 2 ca sinh cờ trùng:** (a) sự kiện ngược chiều `cab_1002` từng sinh thêm `frame_thieu_su_kien` dù lỗi thật chỉ là `end_nho_hon_start`; (b) sự kiện chớp mắt quá ngắn `cab_1005` từng sinh thêm `su_kien_vs_frame` dù lỗi thật chỉ là `su_kien_qua_ngan`. Thêm guard bỏ sự kiện dưới ngưỡng và chuẩn hoá sự kiện ngược chiều khi xét độ phủ; lô luyện tăng precision 89.7% → **96.3%**, recall giữ 100%.

- **`ket-qua/prompt_ai.md` — quy tắc nhờ AI viết.** Prompt 4 phần cho quy tắc "`eyes_closed` không được chứa frame `eye=open`"; AI viết lần đầu dùng `range(s, t)` nên bỏ sót frame cuối, chỉ đạt 4/5 ca sai; sửa thành `range(s, t + 1)` và thêm guard `end < start`, đạt **5/5 ca sai, 0/5 ca đúng**. Bộ thử dựng trong bộ nhớ, không dán ảnh/video.

- **Xác nhận 5 cờ DMS trên `CAB-B01` (`I-027` đến `I-031` trong `ket-qua/issue_list.csv`):**
  - `I-027` (`cab_1001`, `286-348`, `su_kien_vs_frame`): `loi_that` — chỉ 3/63 frame `mouth=yawn`; sự kiện bị đặt lệch 60 frame.
  - `I-028` (`cab_1001`, `226-288`, `frame_thieu_su_kien`): `loi_that` — nhãn yawn liên tục 63 frame, sự kiện chỉ phủ 3 frame.
  - `I-029` (`cab_1003`, `230-277`, `frame_thieu_su_kien`): `loi_that` — mắt nhắm 48 frame nhưng thiếu sự kiện.
  - `I-030` (`cab_1004`, `300-304`, `gia_tri_khong_hop_le`): `loi_that` — `gaze` để trống 5 frame, hai bên đều `road`.
  - `I-031` (`cab_1007`, `156-185`, `chong_lan`): `loi_that` — hai sự kiện `eyes_closed` chồng nhau; dòng 10 (156-194) còn phủ cả frame `eye=open`.
  - Ảnh bằng chứng đã lưu trong `ket-qua/issue/` (`I-027`…`I-031`).
  - **Đã ký nhãn 5/5:** mở phiếu `ket-qua/issue/kiem_tay_DMS_Bao.png` ngày 09/12/2026, xác nhận cả 5 cờ là `loi_that`; nhóm này không có ca `hop_le` (ca `hop_le` mẫu là `I-022` của Bách).

- **Kiểm chéo Bách (TODO-1, TODO-2):** 12/12 ca dựng trong bộ nhớ đạt; phiếu `synth` thiếu `consent_id` ra **0 cờ**; `main()` không còn gọi `hoso_thieu_phieu_co_ban`; các mã quy tắc khớp `docs/ma-quy-tac.md`. Kết quả ghi trong `TEAM.md`.

- **Sửa lỗi định dạng `issue_list.csv`:** dòng `I-026` thiếu ngoặc kép quanh trường `viec_can_lam` có dấu phẩy, làm CSV thành 12 cột; đã bọc lại để cả 31 dòng đều 11 cột đọc được.

## Điều rút ra

- **Cờ đúng nhưng sửa khác chỗ:** `cab_1001` sinh hai cờ `su_kien_vs_frame 286-348` và `frame_thieu_su_kien 226-288` nhưng chỉ có **một** lỗi: sự kiện yawn dòng 3 đặt sai biên (phải là 226-288). Nếu sửa riêng từng cờ sẽ thêm sự kiện thừa. Tương tự, `cab_1002` từng báo `frame_thieu_su_kien` chỉ vì sự kiện `phone` bị ghi ngược `start/end`; sửa đúng là đảo chiều sự kiện, không phải thêm sự kiện.
- **Bài học từ lần rà cuối:** hai cờ nhầm ở trên lấy từ đúng hai kiểu dữ liệu này. Trước khi sửa, lô luyện có 3 cờ nhầm (1 GPS + 2 DMS); sau khi thêm guard, chỉ còn 1 cờ GPS ngoài TODO-3. Vì vậy không nên chỉ nhìn "đủ 5 cờ" mà phải kiểm cờ nào là hệ quả của cùng một lỗi.
- **Giới hạn của quy tắc:** hàm so nhãn trên các frame có trong `frames.csv`; nếu lô thiếu hẳn dòng frame bên trong một sự kiện thì quy tắc không thấy `eye=open` để báo. Ngoài ra `eye=half` không bị coi là mở, nên vẫn cần mở ảnh xem các đoạn nửa mí.
- **Trước Day 24:** dùng 5 issue này thay các dòng trùng gốc khi tổng hợp Ô 4; giữ `cab_1005 141-146` chỉ với `su_kien_qua_ngan` (I-004) và `cab_1002` chỉ với `end_nho_hon_start` (I-003), không thêm cờ sự kiện cho hai ca này.
