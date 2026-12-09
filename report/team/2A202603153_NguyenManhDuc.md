# Báo cáo cá nhân · Day 23

- MSSV: 2A202603153
- Họ và tên: Nguyễn Mạnh Đức
- Tên nhóm: NgoDucTrinh

## Phần việc và bằng chứng

**TODO-6: mặt nạ dây an toàn Bài 2** (`src/kiem_cabin.py`, hàm `todo6_bai2_mat_na`, commit `f678fc0`).
- `thieu_mat_na`: person `belt=fastened` mà ghế đó không có mặt nạ `part=diagonal`. Không cờ khi thiếu `seat` (đã là `thieu_thuoc_tinh`), khi có pose mà hai vai 6 và 7 đều không Visible (không có căn cứ vẽ dây), và khi có mặt nạ chéo mang seat của một ghế không ai được gán nằm trong box người (lỗi seat chứ không phải thiếu mặt nạ).
- `mat_na_phu_tay`: cổ tay 10 hoặc 11 Visible nằm trong polygon mặt nạ dây chéo cùng ghế (kiểm điểm trong polygon bằng ray casting). Vị trí ghi `ann=<mặt nạ>;<người>`.
- `mat_na_trung`: tô từng mặt nạ ra ảnh nhị phân bằng `PIL.ImageDraw.polygon`, cờ khi phần giao lớn hơn 30% diện tích mặt nạ nhỏ hơn.
- Lô luyện CAB-L01: ra đúng 2 cờ, trúng `that_day_khong_mask` (ảnh 8, ann=43) và `mask_phu_tay` (ảnh 9, ann=49;48), không có cờ nhầm. Mặt nạ ann=64 ở ảnh 11 được cắt thành hai polygon quanh bàn tay (cách tô đúng) và không bị cờ.
- Kiểm ngưỡng 30% trên 331 cặp mặt nạ thật của hai lô: cặp dây chéo và dây hông chạm nhau ở khoá chỉ trùng 14–16%, cặp vẽ trùng thật trùng 92%.
- Thử trên dữ liệu tổng hợp: 24 ca (11 ca sai cố ý, 13 ca đúng, gồm người không có pose, thiếu seat, mặt nạ dạng RLE, cổ tay Occluded nằm trên dây) đều ra đúng kỳ vọng.
- Lô chấm CAB-B01: 3 cờ, ảnh 17 ann=117 (`thieu_mat_na`), ảnh 19 ann=131;132 (`mat_na_trung`), ảnh 21 ann=146;145 (`mat_na_phu_tay`).

**Xác nhận cờ OMS mức cao** (`ket-qua/issue_list_duc.csv`, ảnh trong `ket-qua/issue/`). Mở toàn bộ 6 cờ OMS mức `cao` của report B01 bằng `xem.py`, cả 6 là lỗi thật:
- I-OMS-01 (ảnh 3, ann=15;18, `trung_ghe`): #18 ngồi ghế giữa hàng sau, mặt nạ dây #19 gán S4, nhưng box gán S5. Sửa seat #18 thành S4 và giữ cả hai box.
- I-OMS-03 (ảnh 9, ann=51, `tre_ghe_lai`): người ở S1 cỡ người lớn, đang cầm vô lăng, bị gán `age=child`.
- I-OMS-04 (ảnh 12, ann=85, `thieu_thuoc_tinh`): thiếu `belt`, trong khi thấy rõ dây chéo #86 và dây hông #87, nên chọn `fastened`.
- I-OMS-05 đến I-OMS-07: ba cờ Bài 2 ở trên. Ảnh 17 thấy dải dây chéo nhưng không được tô. Ảnh 19 có hai mặt nạ lap cùng bbox. Ảnh 21 có mặt nạ tô liền qua bàn tay ở điểm 10.
- I-OMS-02 (ảnh 3, ann=18): lỗi phát hiện khi mở ảnh, script không cờ. Hai đầu gối 14 và 15 nằm ở khe giữa hai lưng ghế trước, nhìn thấy rõ, nhưng được đánh `occluded=1`. Cần đổi thành Visible.

**Bonus OMS nâng cao** (hàm `tuychon_oms_nang_cao`).
- `seat_theo_hong`: trung điểm hông 12–13 nằm trong vùng ghế khác với seat đã gán, trong khi mũi (điểm 1) nằm đúng ghế đã gán. Đây là ca người gán nhìn theo đầu khi người ngồi nghiêng. Nếu cả thân ở ghế khác thì `trung_ghe` hoặc `ghe_tre_lech` đã báo, nên không cờ trùng.
- `belt_khong_can_cu`: `belt=fastened` mà hai vai không Visible và ghế không có mặt nạ dây chéo.
- `ghe_tre_lech`: tâm box người nằm trong box `child_seat` nhưng khác seat.
- `ghe_tre_khong_tre`: ghế trẻ em không có trẻ nào được gán và lòng ghế có hình. Đo độ lệch chuẩn độ sáng giữa lòng ghế: ghế trống khoảng 4–6, ghế có trẻ khoảng 23–27, ngưỡng đặt ở 15.
- Lô luyện: trúng 3/3 lỗi OMS nâng cao, gồm `belt_doan` (ann=73), `seat_theo_dau` (ann=19) và `thieu_tre` (ann=83). Hai ca hợp lệ đối chứng không bị cờ: ann=77 (che chân nhưng thấy dây) và ann=88 (ghế trẻ em trống thật).
- Lô chấm: 4 cờ đã mở ảnh, đều là lỗi thật. Ghi ở I-OMS-08 (ảnh 15, trẻ #107 trong ghế S4 gán S5), I-OMS-09 (ảnh 33, #219 bị che ngực mà ghi `fastened`), I-OMS-10 (ảnh 36, ghế trẻ em S3 có trẻ nhưng thiếu box person) và I-OMS-11 (ảnh 38, #246 nghiêng đầu sang S4 nhưng hông và dây ở S3).

## Điều rút ra

Bản đầu của `thieu_mat_na` ra 2 cờ nhầm trên lô luyện. Mở ảnh mới thấy cả hai đều đúng là có vấn đề, nhưng chỗ cần sửa nằm ở nhãn khác. Ann=19 có mặt nạ dây đầy đủ, chỉ là người bị gán sai seat. Ann=73 bị che ngực, không ai vẽ được mặt nạ, nên phải sửa `belt` thành `unknown`. Nếu tin cờ rồi vẽ thêm mặt nạ thì sẽ tạo ra nhãn sai mới. Mình tách hai trường hợp đó ra thành quy tắc riêng trong phần bonus, để mỗi cờ trỏ đúng thuộc tính cần sửa.

Script vẫn có thể bỏ lọt hoặc báo nhầm ở những chỗ sau:
- Điểm nhìn thấy mà bị đánh Occluded, như hai đầu gối ở I-OMS-02. Không quy tắc nào trong bảng mã kiểm loại này, phải mở ảnh mới thấy.
- Mặt nạ có nhưng vẽ lỏng hoặc lệch khỏi dây thật. Script chỉ kiểm mặt nạ có hay không và có trùng hay không, không so hình mặt nạ với dây trong ảnh.
- Thiếu mặt nạ dây hông (`lap`). Guideline chỉ yêu cầu kiểm dây chéo.
- Dây chéo bản rất to đè lên khoá có thể vượt ngưỡng 30% và bị cờ `mat_na_trung` nhầm.
- `ghe_tre_khong_tre` dựa vào độ sáng ảnh. Ảnh IR ban đêm tối hơn, hoặc có đồ vật để trong ghế trẻ em, có thể làm quy tắc đoán sai. Vì vậy cờ để mức `thap` và luôn phải mở ảnh.

