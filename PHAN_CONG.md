# Phân công chi tiết · Day 23 Cabin Data QC

Mục tiêu: nộp script `src/kiem_cabin.py` đủ 7 TODO (recall ≥85% và precision ≥75% trên lô chấm), `ket-qua/issue_list.csv` (≥20 cờ), Ô 4, `prompt_ai.md`, báo cáo cá nhân và Ô 5.

## Bảng tóm tắt

| Người | Việc chính | Cờ phải xác nhận | Kiểm chéo giúp |
|---|---|---|---|
| Bách | TODO-1, TODO-2, tích hợp và chạy lô B01 | 5 cờ hồ sơ | Bảo |
| Bảo | TODO-3, `prompt_ai.md` | 5 cờ DMS | Bách |
| Gia | TODO-5, TODO-7 | 5 cờ OMS | Trinh |
| Đức | TODO-6, bonus OMS nâng cao (nếu còn thời gian) | 5 cờ OMS mức cao | Gia |
| Trinh | Fork và mời nhóm, TODO-4, `issue_list.csv`, Ô 4, soát nộp | 5 cờ DMS | Đức |

Vòng kiểm chéo: Bách và Bảo kiểm nhau. Đức kiểm Gia, Gia kiểm Trinh, Trinh kiểm Đức.
Mỗi người tự làm thêm báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` và Ô 5 (nộp riêng trên LMS).

## Quy ước chung

- Mã quy tắc và định dạng cột lấy từ `docs/ma-quy-tac.md`. Dùng đúng mã, vì grader chỉ ghép cờ khi mã khớp loại lỗi.
- Mỗi người chỉ sửa **thân hàm TODO của mình** trong `src/kiem_cabin.py`. Lệnh `import` ở đầu file và hàm `main()` chỉ Bách sửa. Cần thư viện thêm thì `import` bên trong hàm.
- Trước khi push: `git pull --rebase`, chạy lô luyện, commit nhỏ. Không commit `r_luyen.csv` hay `local/`.
- Một cờ là một câu hỏi cho người kiểm, không phải kết luận. Chạy trên 5 dòng sai cố ý và 5 dòng đúng trước khi tin quy tắc.
- Dữ liệu và ảnh đều mô phỏng. Khi nhờ AI chỉ dán tên cột và vài dòng đã giả danh hóa.

## Việc từng người

### Bách: TODO-1, TODO-2, tích hợp

**TODO-1 (hồ sơ, phiếu đồng ý).** Thay `hoso_thieu_phieu_co_ban` bằng kiểm phiếu thật. Báo theo từng file manifest (`doi_tuong` = tên file, `vi_tri` = `consent_id`):
- Chỉ clip `source=real` mới cần phiếu (ảnh synthetic không cần, báo là cờ nhầm).
- `consent_id` phải có trong `phieu_dong_y.csv` và đúng `person_id` của clip.
- Phiếu hợp lệ: đủ 6 ô tick (`muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`), `nguoi_tick` là chính người tham gia, `trang_thai` khác `da_rut`.
- Mã: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`.

**TODO-2 (chia tập, ma trận phủ).**
- `chia_tap.csv`: synthetic nằm ở test thì cờ `synth_trong_test`; một `person_id` có clip ở cả train và test thì cờ `ro_ri_nguoi` (`doi_tuong` = `person_id`).
- Ma trận: đếm clip **thật** theo (`phu_kien` của người, `light`). Phụ kiện lấy từ `nguoi_tham_gia.csv` qua `person_id`. Ô nào nhỏ hơn `muc_tieu_moi_o` trong `muc_tieu.json` thì cờ `o_thieu`, `doi_tuong` = `ma_tran`, `vi_tri` = `<phu_kien>|<light>` (ví dụ `kinh|ham`).

**Tích hợp.**
1. Sau TODO-1, xóa lời gọi `hoso_thieu_phieu_co_ban` trong `main()`.
2. Nhận hàm của mọi người, ghép vào `kiem_cabin.py`, chạy `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` rồi `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`. Mục tiêu recall ≥80%, precision ≥70%.
3. Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` và đưa số cờ theo phần cho Trinh.

**Xác nhận 5 cờ hồ sơ.** Ghi tên bảng, khóa dòng và cột cần kiểm.

**Xong khi:** hai TODO chạy được trên lô luyện, `report_CAB-B01.csv` đã sinh bằng đúng phiên bản script đang push.

### Bảo: TODO-3, prompt_ai.md

**TODO-3 (DMS, sự kiện so với nhãn frame).** `doi_tuong` = mã clip, `vi_tri` = `start-end`. Dùng `runs()` trong `cabin_chuan.py`.
- Trong sự kiện `eyes_closed` không được có frame `eye=open`. Sự kiện `yawn` và `phone` phải có ít nhất một nửa số frame `mouth=yawn` hoặc `gaze=phone`. Mã `su_kien_vs_frame`.
- Đoạn `eye=closed` liên tục ≥16 frame, `mouth=yawn` ≥30, `gaze=phone` ≥30 mà không có sự kiện cùng loại phủ ít nhất một nửa thì cờ `frame_thieu_su_kien`.
- Nhãn frame ngoài `GIA_TRI` thì cờ `gia_tri_khong_hop_le`. Hai sự kiện cùng loại chồng nhau thì cờ `chong_lan`.

**prompt_ai.md** theo `mau/prompt_ai.md`: nhờ AI viết **một** quy tắc (gợi ý quy tắc nhỏ của TODO-3), prompt đủ 4 phần (dữ liệu vào, quy tắc chép từ guideline, kết quả ra, ràng buộc). Nộp kèm 5 ca sai (script ra đủ 5 cờ), 5 ca đúng (ra 0 cờ) và chỗ phải sửa code AI viết.

**Xác nhận 5 cờ DMS** bằng `python src/xem.py dms luyen/... clip frame`, lưu ảnh cắt hoặc ghi tọa độ.

**Xong khi:** TODO-3 chạy được trên lô luyện, `prompt_ai.md` có số liệu thử.

### Gia: TODO-5, TODO-7

**TODO-5 (Bài 3, Facial Landmark 50).** Với mỗi (clip, frame), gộp frame liền nhau bằng `gop_frame()`:
- Point ID lặp trong group; skeleton thiếu hẳn → `trung_point_id`, `thieu_skeleton`.
- Điểm vừa `occluded=1` vừa `outside=1` → `occ_va_out`.
- Trái/phải theo **ảnh**: trung bình x của `mattrai` (14–21) phải nhỏ hơn `matphai` (22–29); `longmaytrai` (0–4) nhỏ hơn `longmayphai` (5–9) → `dao_trai_phai`.

**TODO-7 (Bài 4, pose 17 điểm).** `doi_tuong` = `image_id`, `vi_tri` = `ann=<id>`:
- Person không có skeleton → `thieu_pose`.
- Điểm vừa occluded vừa outside → `pose_occ_out`.
- Dưới 6 điểm Visible mà `scope` khác `UNCERTAIN_SCOPE` (khi còn mốc đầu 1–5) → `pose_thieu_scope`.
- Trái/phải theo ảnh: x(7) < x(6) và x(13) < x(12) → `pose_dao_lr`. **Không** kiểm cổ tay (khoanh tay là hợp lệ).

**Xác nhận 5 cờ OMS** bằng `python src/xem.py oms luyen/... image_id`.

**Xong khi:** hai hàm chạy trên lô luyện, không báo cờ cho dòng đúng.

### Đức: TODO-6, bonus

**TODO-6 (Bài 2, mặt nạ dây an toàn).** Category `seatbelt`, thuộc tính `part` (`diagonal` hoặc `lap`) và `seat`. Gợi ý: vẽ polygon ra ảnh nhị phân bằng `PIL.ImageDraw.polygon` rồi so pixel bằng `numpy`.
- Person `belt=fastened` mà ghế đó không có mặt nạ `part=diagonal` → `thieu_mat_na`.
- Cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo → `mat_na_phu_tay` (mặt nạ chỉ tô pixel nhìn thấy).
- Hai mặt nạ trùng nhau hơn 30% diện tích mặt nạ nhỏ hơn → `mat_na_trung`.

Lưu ý ghế: lô này camera trần, S1 (ghế lái) và S3 nằm **bên phải ảnh**. Lấy vùng ghế từ `so_do_ghe.json`, không nhớ theo Day 22.

**Xác nhận cờ OMS mức `cao`** do script tạo ra (nhóm phải xác nhận toàn bộ cờ OMS mức cao). Ít nhất 5 cờ.

**Bonus (nếu còn thời gian):** `tuychon_oms_nang_cao` (seat theo hông, `belt` mà hai vai không Visible, ghế trẻ lệch hoặc trống). Điểm cộng tính riêng, không bắt buộc.

**Xong khi:** TODO-6 chạy trên lô luyện, báo được mặt nạ phủ tay và trùng.

### Trinh: fork, TODO-4, tổng hợp, soát nộp

**Fork.** Tạo fork public theo mẫu `K5-L2-DAY23-<TenNhom>-CabinDataQC`, mời Bách, Bảo, Gia, Đức làm Collaborator, điền URL vào `TEAM.md`.

**TODO-4 (DMS × Bài 3, EAR theo từng clip).** Mã `ear_vs_nhan`, `doi_tuong` = clip, `vi_tri` = `start-end`:
- EAR mỗi mắt: `ear_mat(diem, "mattrai")` và `ear_mat(diem, "matphai")`.
- Mức "mắt mở" của clip = trung vị EAR ở các frame `eye=open` **của chính clip đó**.
- Cờ đoạn ≥5 frame có `eye=open` mà EAR nhỏ hơn 45% mức mở (mỗi mắt xét riêng). Không dùng ngưỡng chung 0,2, vì người đeo kính có EAR lúc mở thấp hơn.

**Tổng hợp.**
- `ket-qua/issue_list.csv` từ `mau/issue_list.csv` (xóa hai dòng ví dụ): ít nhất 20 cờ, gồm toàn bộ cờ OMS mức `cao`. Cột: `ma_issue, phan, doi_tuong, vi_tri, anh_cat_hoac_toa_do, bai_phien_ban_dieu_khoan, quyet_dinh, viec_can_lam, nguoi_xu_ly, quy_tac_script, ghi_chu`. Ảnh cắt đặt trong `ket-qua/issue/`.
- Ô 4 trong `report/team/group_report.md`: số cờ theo phần, số cờ đã mở, lỗi thật so với hợp lệ (precision ước lượng), phần còn lọt, quyết định lô (Release, Hold hoặc Rework) dẫn mã issue.
- Soát fork: `git status --short`, chạy lại script, đủ tệp trong `SUBMISSION.md`.

**Xác nhận 5 cờ DMS.** Nhắc cả nhóm nộp URL fork và Ô 5.

## Kiểm chéo (mỗi người kiểm đúng việc ghi dưới đây)

| Người kiểm | Kiểm việc của | Cách kiểm |
|---|---|---|
| Bảo | Bách (TODO-1, TODO-2) | Chạy lô luyện, đọc code đối chiếu `docs/ma-quy-tac.md`, thử 1 dòng sai và 1 dòng đúng. Phiếu synthetic phải không bị cờ |
| Bách | Bảo (TODO-3, prompt_ai) | Chạy lô luyện, kiểm `su_kien_vs_frame` với 3 sự kiện cụ thể, đọc lại prompt |
| Đức | Gia (TODO-5, TODO-7) | Mở 2 cờ trái/phải bằng `xem.py`, kiểm rằng cổ tay không bị cờ |
| Gia | Trinh (TODO-4) | Chạy clip đeo kính, kiểm ngưỡng theo clip chứ không phải ngưỡng chung |
| Trinh | Đức (TODO-6) | Mở 2 cờ mặt nạ, kiểm S3 ở bên phải ảnh |

Người kiểm ghi một dòng kết quả vào nhóm: đúng, hoặc chỗ cần sửa. Chỉ khi người kiểm xác nhận thì việc mới tính là xong.

## Thứ tự

1. **Setup.** Mọi người clone, tạo `.venv`, cài `requirements.txt`, chạy lô luyện để thấy baseline (30 cờ, precision ~27%, recall ~31%).
2. **Viết TODO.** Mỗi người làm hàm của mình trên `luyen/CAB-L01`, xong gửi Bách.
3. **Tích hợp.** Bách ghép, chạy lô luyện rồi lô B01.
4. **Kiểm chéo và xác nhận cờ.** Mỗi người mở 5 cờ của mình, kiểm chéo.
5. **Tổng hợp.** Trinh làm `issue_list.csv`, Ô 4, soát fork. Mỗi người viết báo cáo cá nhân và nộp Ô 5.
6. **Nộp.** Mỗi người tự nộp URL fork lên LMS.

Hạn nộp lấy theo mục LMS của lớp (ca sáng trước 23:59 ngày lab, ca chiều tối trước 11:59 ngày hôm sau, và trước Day 24). Cả nhóm điền giờ hẹn cụ thể cho từng bước vào đây khi chốt.
