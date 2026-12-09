# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Ngọ Đức Trinh (2A202603088)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Báo cáo tái tạo bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (56 cờ; chạy lại ra đúng 56 cờ, trùng từng dòng với `report_CAB-B01.csv`). Trên lô luyện `CAB-L01`, script đạt recall bắt buộc 100% (26/26), precision bắt buộc 96,3%, 40/40 điểm script.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 clip trong manifest, 56 phiếu đồng ý, 354 dòng chia tập, 110 người tham gia | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 15 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 14 | 10 |
| **Tổng** | | **56** | **47** |

## 2. Người xem gì
- Đã mở ảnh/video: 31 cờ (cách chọn: tất cả 10 cờ OMS mức cao; các cờ DMS mức cao và Bài 3 (cab_1001 đến cab_1007); 5 cờ hồ sơ thuộc 3 loại quy tắc (danh_tinh, thieu_phieu, phieu_khong_hop_le); thêm cờ OMS mức trung bình và thấp để thử báo nhầm). Danh sách ở `ket-qua/issue_list.csv` (I-001 đến I-031; I-012 là lỗi pose do người nhìn ảnh thấy, không do cờ nào của script).
- Trong số đã mở: 30 lỗi thật, 1 hợp lệ (I-022, cab_2019: ghi chú "GPS tắt khi thu" không có tọa độ)  ->  precision ước lượng = 30/31 ≈ 97 %. Con số này cao hơn precision thật vì phần lớn cờ được chọn mở là cờ mức cao; trên lô luyện precision đo bằng đáp án là 96,3 %.
- Mẫu kiểm tay ngoài cờ (ảnh KHÔNG bị cờ): 5 ảnh OMS (ảnh 2, 6, 14, 25, 35), thấy 0 lỗi rõ -> ước lượng lỗi lọt ≈ 0/5; mẫu quá nhỏ nên chưa kết luận được. Clip DMS và dòng hồ sơ ngoài cờ chưa kiểm mẫu. Ngoài cờ vẫn có 1 lỗi thật (I-012: điểm pose 14 và 15 (đầu gối) của person #18 ở ảnh 3 bị đánh Occluded trong khi nhìn thấy), nên lỗi lọt có tồn tại.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: skeleton Bài 3 nhảy điểm trong 1 frame (`nhay_diem`) và điểm nằm ngoài hộp mặt (`diem_ngoai_hop`) — 2 lỗi điểm cộng này lô luyện bị bỏ lọt (CAB-L01-002, CAB-L01-011); pose đầu gối bị đánh Occluded trong khi nhìn thấy (I-012); box lỏng; tên người thật viết thường hoặc toạ độ GPS không kèm chữ "GPS" (nhận xét trong báo cáo của Bách).
- Quy tắc còn báo nhầm: kiểm GPS theo từ khoá nên báo cả dòng "GPS tắt khi thu" (I-022); sẽ sửa bằng cách chỉ cờ khi trong ghi chú có số dạng toạ độ. 14 cờ `phieu_khong_hop_le` thực ra chỉ do 3 phiếu hỏng (C021 đã rút, C026 thiếu tick rut_lai, C045 do nhân viên tick), nên số cờ hồ sơ làm tăng khối lượng nhưng số lỗi gốc chỉ có 3. Trên lô luyện còn 1 cờ nhầm (đúng ca GPS ở trên), không còn cờ nào không khớp đáp án.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Rework** (không gửi khách).
- Lý do (dẫn mã issue): lô có lỗi chặn pháp lý và lỗi nhãn đã được người xác nhận. Pháp lý: I-026 (phiếu C021 đã rút mà vẫn dùng 5 clip), I-024 (lộ toạ độ GPS trong cab_2252), I-023 (lộ họ tên trong tên file), I-025 (clip thật thiếu consent_id). Nhãn DMS: I-001 (điểm Bài 3 sai), I-002 (eye=open sai ở cab_1004), I-003 (sự kiện phone có start lớn hơn end), I-004 (eyes_closed chỉ là chớp mắt), I-010 (trái/phải đảo), I-011 (thiếu lông mày), I-027 đến I-031 (sự kiện và nhãn frame lệch nhau, giá trị không hợp lệ, sự kiện chồng lấn). Nhãn OMS: I-005 (pose đảo L/R), I-009 (trùng ghế), I-013 đến I-021 (tuổi, belt, mặt nạ dây, ghế trẻ em, seat theo hông, thiếu thuộc tính).
- Việc phải xong trước khi gửi khách: (1) loại 14 clip của 3 phiếu hỏng (C021 5 clip, C026 5 clip, C045 4 clip) khỏi manifest hoặc xin lại phiếu hợp lệ; (2) xoá toạ độ GPS và họ tên thật khỏi manifest và tên file; (3) sửa nhãn theo cột `viec_can_lam` của I-001 đến I-021 (kể cả I-006 đến I-008 về pose); (4) chạy lại script trên lô đã sửa cho đến khi không còn cờ mức cao chưa giải thích; (5) kiểm mẫu lại ít nhất 10 clip và 10 ảnh ngoài cờ.
