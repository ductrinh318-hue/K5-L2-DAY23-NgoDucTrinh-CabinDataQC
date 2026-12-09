# Quy tắc nhờ AI viết — TODO-3: sự kiện `eyes_closed` không được chứa frame `eye=open`

Người làm: Hoàng Gia Bảo (2A202603138) · Day 23 · nhóm NgoDucTrinh (L2)

## 1. Prompt gửi trợ lý AI (đủ 4 phần)

```text
1. DỮ LIỆU VÀO
- Tệp dms/frames.csv: mỗi dòng là một frame, cột clip, frame, eye, mouth, head, gaze.
  eye ∈ {open, half, closed, occluded}; video 30 fps.
- Tệp dms/events.csv: cột row, clip, event, start, end. event ∈ {yawn, eyes_closed, phone}.
  start/end là số frame, TÍNH CẢ HAI ĐẦU (đoạn 10-20 gồm frame 10 và frame 20).
- Ví dụ vài dòng đã giả danh hoá (không có ảnh, không có tên người):
  clip,frame,eye,mouth,head,gaze
  cab_X,14,closed,closed,front,road
  cab_X,15,open,closed,front,road
  row,clip,event,start,end
  9,cab_X,eyes_closed,10,20
2. QUY TẮC (chép từ guideline Day 21, không được tự đoán)
- Trong một sự kiện eyes_closed, không được có bất kỳ frame nào eye=open.
- Nếu có, thêm MỘT cờ cho sự kiện đó, vị trí là "start-end" của sự kiện.
- Không xét sự kiện yawn/phone; không dùng ngưỡng số frame.
3. KẾT QUẢ RA
- Trả về list các cờ (clip, "start-end"), để ghi thành dòng report:
  phan=dms, doi_tuong=clip, vi_tri="start-end", quy_tac=su_kien_vs_frame,
  muc=cao, bai="DMS", chi_tiet="sự kiện eyes_closed chứa frame eye=open".
4. RÀNG BUỘC
- Chỉ dùng thư viện chuẩn (không pandas/numpy), dưới 15 dòng, không đọc ảnh/video.
- Bỏ qua sự kiện có end < start; frame không có trong frames.csv thì bỏ qua.
```

## 2. Code AI viết (bản cuối, đã sửa)

```python
def su_kien_eyes_closed_co_frame_open(L):
    flags = []
    for clip, evs in L["events"].items():
        fr = {int(r["frame"]): r for r in L["frames"].get(clip, ())}
        for e in evs:
            if e["event"] != "eyes_closed":
                continue
            s, t = int(e["start"]), int(e["end"])
            if t < s:
                continue
            if any(fr[f]["eye"] == "open" for f in range(s, t + 1) if f in fr):
                flags.append((clip, f"{s}-{t}"))
    return flags
```

## 3. Kết quả thử (dựng 10 ca giả danh hoá trong bộ nhớ)

### 5 ca SAI cố ý — mỗi ca phải ra đúng 1 cờ

| Ca | Dữ liệu | Kỳ vọng |
|---|---|---|
| S1 mở giữa đoạn | clip 0–20 toàn `closed`, event `eyes_closed` 10–20, frame 15 = `open` | 1 cờ `10-20` |
| S2 mở ở đầu đoạn | clip 0–5 toàn `closed`, event 0–5, frame 0 = `open` | 1 cờ `0-5` |
| S3 mở ở cuối đoạn | clip 0–10 toàn `closed`, event 0–10, frame 10 = `open` | 1 cờ `0-10` |
| S4 hai sự kiện | clip 0–40, event 0–10 (sạch) và 30–40, frame 35 = `open` | 1 cờ `30-40` |
| S5 ba frame mở | clip 0–60, event 50–60, frame 55–57 = `open` | 1 cờ `50-60` |

### 5 ca ĐÚNG — phải ra 0 cờ

| Ca | Dữ liệu | Kỳ vọng |
|---|---|---|
| D1 toàn closed | clip 0–20 toàn `closed`, event 10–20 | 0 cờ |
| D2 biên 0–5 | clip 0–5 toàn `closed`, event 0–5 | 0 cờ |
| D3 half ≠ open | clip 0–10, frame 5 = `half`, event 0–10 | 0 cờ |
| D4 open ngoài đoạn | clip 0–61, event 50–60, frame 49 và 61 = `open` | 0 cờ |
| D5 sự kiện yawn | clip 0–20, event `yawn` 0–20, frame 5–6 = `open` | 0 cờ |

### Số liệu chạy thật

| Bản | 5 ca SAI | 5 ca ĐÚNG |
|---|---|---|
| AI viết lần đầu: `range(s, t)` | **4/5 cờ** (thiếu S3) | 0/5 cờ |
| Sau khi sửa: `range(s, t + 1)` | **5/5 cờ** | 0/5 cờ |

## 4. Chỗ phải sửa code AI viết

- **Lỗi off-by-one:** bản đầu dùng `range(s, t)` nên không kiểm frame cuối `end`. Vì `start`/`end` tính cả hai đầu, frame `end` bị bỏ sót → ca S3 (mở mắt đúng frame cuối) không bị cờ. Sửa thành `range(s, t + 1)`; chạy lại đủ 5/5 ca sai và 0/5 ca đúng.
- **Thêm guard `end < start`:** sự kiện ngược chiều (như `cab_1002` trong lô B01) phải bỏ qua, không thì `range` rỗng và bỏ lọt.
- **Bỏ qua frame không có trong `frames.csv`** bằng `if f in fr` để script không dừng khi lô thiếu frame.
- **Không so nhãn frame cho sự kiện quá ngắn** (`end - start + 1 < SO_FRAME_TOI_THIEU`): sự kiện đã được `su_kien_qua_ngan` báo; thêm `su_kien_vs_frame` chỉ sinh cờ trùng (chớp mắt có frame `eye=open` ở biên là bình thường). Khi coi sự kiện ngược chiều là "có sự kiện" (chuẩn hoá hai đầu) thì cũng không sinh thêm `frame_thieu_su_kien` cho `cab_1002`. Hai sửa này đưa precision lô luyện từ 89.7% lên **96.3%**, recall giữ 100%.

## 5. Đối chiếu với code trong repo

Quy tắc trên là phần ① của `todo3_dms_su_kien_vs_frame` trong `src/kiem_cabin.py`. Bản trong repo thêm 2 guard (bỏ sự kiện quá ngắn, chuẩn hoá sự kiện ngược chiều) để không sinh cờ trùng; nhờ đó lô luyện đạt precision 96.3%, recall 100%. Trên lô chấm `CAB-B01`, bản repo bắt 3 sự kiện `su_kien_vs_frame` (`cab_1001 286-348`, `cab_1004 70-109`, `cab_1007 156-194`; `cab_1005 141-146` chỉ còn `su_kien_qua_ngan`); 5 cờ đã mở tay ghi trong `ket-qua/issue_list.csv` (I-027 đến I-031).

> Ghi chú: chỉ dán tên cột và vài dòng số đã giả danh hoá; không dán ảnh mặt hoặc video vào trợ lý AI.
