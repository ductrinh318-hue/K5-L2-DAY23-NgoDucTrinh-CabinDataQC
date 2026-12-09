# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: NgoDucTrinh (điền lại nếu Coach quy định tên khác)
- Level/lớp: L2
- URL fork public: https://github.com/ductrinh318-hue/K5-L2-DAY23-NgoDucTrinh-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603105 | Giang Nguyễn Xuân Bách | Tích hợp script vào `src/kiem_cabin.py` và chạy lô B01; TODO-1 (phiếu đồng ý); TODO-2 (chia tập, ma trận phủ); xác nhận 5 cờ hồ sơ | Bảo |
| 2A202603138 | Hoàng Gia Bảo | TODO-3 (sự kiện và nhãn frame); `ket-qua/prompt_ai.md`; xác nhận 5 cờ DMS | Bách |
| 2A202603065 | Đặng Hoàng Gia | TODO-5 (Bài 3 cấu trúc); TODO-7 (pose Bài 4); xác nhận 5 cờ OMS | Đức |
| 2A202603153 | Nguyễn Mạnh Đức | TODO-6 (mặt nạ dây Bài 2); xác nhận 5 cờ OMS mức cao; phần cộng OMS nâng cao nếu còn thời gian | Trinh |
| 2A202603088 | Ngọ Đức Trinh | Tạo fork và mời nhóm; TODO-4 (EAR theo clip); gom `issue_list.csv`; Ô 4 `group_report.md`; soát fork và nộp; xác nhận 5 cờ DMS | Gia |

Mỗi người còn tự làm: báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` và Ô 5 (`local/tu_cham_<MSSV>.csv`, nộp riêng trên LMS).

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Bách | `src/kiem_cabin.py`, `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Bảo và Trinh (DMS), Gia và Đức (OMS), Bách (hồ sơ) | `ket-qua/issue_list.csv` |
| Tổng hợp Ô 4 và quyết định lô | Trinh | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Trinh | `git status`, URL fork |

## Kết quả kiểm chéo

| Người kiểm | Kiểm việc của | Kết quả | Bằng chứng |
| --- | --- | --- | --- |
| Đức | Gia (TODO-5, TODO-7) | Đạt | Lô luyện trúng 5/5 lỗi Bài 3 và Bài 4 (`dao_trai_phai` cab_9002, `trung_point_id` cab_9003, `occ_va_out` cab_9003, `pose_dao_lr` ảnh 10 ann=54, `pose_thieu_scope` ảnh 12 ann=69), 0 cờ nhầm. Ca hợp lệ khoanh tay (ảnh 11 ann=63, cổ tay bắt chéo x(11)=326 > x(10)=285) và khẩu trang (cab_9004) không bị cờ. 10/10 test đạt. Mở 2 cờ trái/phải trên CAB-B01 bằng `xem.py`, cả hai là lỗi thật: `cab_1002` frame 45 (lông mày và mắt `…trai` nằm bên phải ảnh; frame 20 ngoài đoạn thì đúng) và ảnh 23 #160 (cả skeleton đảo L/R, I-005 ghi đúng việc đổi 2↔3 đến 16↔17). Mở thêm `cab_1006` frame 20–80: mất hẳn skeleton `longmayphai`, người không đeo phụ kiện, là lỗi thật. Ghi chú: I-009 trùng I-OMS-01 (`trung_ghe` ảnh 3); cờ DMS Bài 3 của `cab_1002`, `cab_1006` chưa có trong `issue_list.csv` |
| Trinh | Đức (TODO-6) | Đạt | Lô luyện: `that_day_khong_mask` 1/1, `mask_phu_tay` 1/1, không có cờ mặt nạ nhầm (cờ không khớp đáp án: 0). Trên CAB-B01 mở ảnh 19 và 21: ảnh 21 cổ tay phải (điểm 10) của người S1 nằm trên dây chéo, cờ `mat_na_phu_tay` đúng; ảnh 19 mặt nạ dây chéo S5 và dây ngang S5 chồng lên nhau, cờ `mat_na_trung` đúng. Ghi chú: ảnh 19, 21 đều có S1 ở bên phải ảnh nên quy ước S1 phải ảnh, lấy ghế theo `so_do_ghe.json` đã khớp |
| Bảo | Bách (TODO-1, TODO-2) | Đạt | Lô luyện 40 cờ, precision 96.3%, recall 100% (26/26); `main()` không còn gọi `hoso_thieu_phieu_co_ban`. Dựng 12 ca trong bộ nhớ: TODO-1 8/8 (real thiếu phiếu, mã không tồn tại, sai người, đã rút, thiếu tick, sai người tick, phiếu hợp lệ; **synthetic thiếu consent ra 0 cờ**), TODO-2 4/4 (`synth_trong_test`, `ro_ri_nguoi`, `o_thieu`, ô đủ clip ra 0 cờ). Mã quy tắc khớp `docs/ma-quy-tac.md` |

- Bảo đã mở phiếu `ket-qua/issue/kiem_tay_DMS_Bao.png` và xác nhận **5/5** cờ DMS `I-027`…`I-031` là `loi_that` ngày **09/12/2026**; cả 5 đã ghi `nguoi_xu_ly = Bảo (đã kiểm)` trong `issue_list.csv`.
