# Báo cáo cá nhân · Day 23

- MSSV: 2A202603088
- Họ và tên: Ngọ Đức Trinh
- Tên nhóm: NgoDucTrinh

## Phần việc và bằng chứng

**TODO-4: EAR đối chiếu nhãn `eye` theo từng clip** (`src/kiem_cabin.py`, hàm `todo4_dms_ear`, mã `ear_vs_nhan`).
- Mức "mắt mở" là trung vị EAR ở các frame `eye=open` của chính clip, tính riêng mắt trái ảnh (`mattrai`) và mắt phải ảnh (`matphai`). Cờ đoạn từ 5 frame trở lên có `eye=open` mà EAR nhỏ hơn 45% mức mở. Hai mắt cùng lệch một đoạn thì gộp thành một cờ.
- Lô luyện CAB-L01: ra 1 cờ ở `cab_9004` frame 142-159, đúng ca `nhan_mat_sai` trong đáp án. Clip đeo kính `cab_9002` (EAR lúc mở ~0,216) không bị cờ, trong khi ngưỡng chung 0,2 sẽ cờ nhầm cả clip.
- Thử trên dữ liệu tổng hợp: 5 đoạn sai cố ý ra đủ cờ, 5 đoạn đúng (có hai clip EAR thấp giả lập đeo kính) ra 0 cờ.
- Lô chấm CAB-B01: 2 cờ, `cab_1003` frame 154-171 và `cab_1004` frame 92-109.

**Xác nhận cờ DMS** (`ket-qua/issue_list.csv`, ảnh trong `ket-qua/issue/`):
- I-001 (`cab_1003`, 154-171): lỗi thật, điểm `mattrai` sai. EAR mắt trái ảnh tụt ~0,04 còn mắt phải ảnh vẫn ~0,22 trong khi nhãn `eye=open`; chớp mắt thật làm cả hai mắt tụt cùng lúc.
- I-002 (`cab_1004`, 92-109): lỗi thật, nhãn `eye` sai. Cả hai mắt EAR ~0,05 suốt 70-109 và sự kiện `eyes_closed` phủ 70-109, nhưng nhãn chỉ `closed` đến frame 92.
- I-003 (`cab_1002`, 120-269): lỗi thật, sự kiện `phone` dòng 4 ghi start=269 end=120 (ngược), trong khi `gaze=phone` liên tục 120-269.
- I-004 (`cab_1005`, 141-146): lỗi thật, sự kiện `eyes_closed` 6 frame chỉ là chớp mắt (3 frame `closed`), dưới ngưỡng 16 frame.

**Tổng hợp nhóm:** tạo fork, gom `issue_list.csv`, điền Ô 4 và soát hồ sơ nộp (xem `report/team/group_report.md` và `TEAM.md`).

## Điều rút ra

Cờ `ear_vs_nhan` chỉ là câu hỏi, và hai cờ trên lô chấm có hai cách sửa khác nhau. Ở `cab_1004`, hai mắt cùng tụt nên sửa nhãn `eye`. Ở `cab_1003`, chỉ một mắt tụt còn mắt kia bình thường nên sửa điểm Bài 3, giữ nhãn `eye=open`. Nếu sửa hàng loạt theo cờ mà không nhìn đồ thị từng mắt thì sẽ sửa sai chỗ.

Script còn có thể bỏ lọt hai loại lỗi: mắt nhắm thật nhưng EAR cũng thấp ở cả hai mắt và nhãn cũng sai theo (khi đó EAR và nhãn khớp nhau nên không bị cờ), và người đeo kính có EAR lúc mở thay đổi giữa các đoạn của cùng một clip, vì mức mở lấy một trung vị cho cả clip. Mình sẽ nhờ Gia kiểm chéo TODO-4 trên clip đeo kính và mở thêm cờ EAR sau khi nhóm ghép đủ script.
