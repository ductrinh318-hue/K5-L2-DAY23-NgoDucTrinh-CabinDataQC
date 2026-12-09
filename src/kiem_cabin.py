"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cac_o = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue
        f, cid, pid = r["file"], r.get("consent_id", "").strip(), r.get("person_id", "").strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 "clip real nhưng thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id={cid} không có trong phieu_dong_y.csv")
            continue
        if p.get("person_id", "").strip() != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p.get('person_id')}, manifest ghi {pid}")
            continue
        ly_do = []
        thieu_o = [o for o in cac_o if p.get(o, "").strip() != "1"]
        if thieu_o:
            ly_do.append("thiếu tick " + ",".join(thieu_o))
        if p.get("nguoi_tick", "").strip() != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if p.get("trang_thai", "").strip() == "da_rut":
            ly_do.append("trang_thai=da_rut")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi = defaultdict(set)
    dem_ma_tran = Counter()
    for r in L["manifest"]:
        f, pid, src = r["file"], r.get("person_id", "").strip(), r.get("source", "").strip()
        sp = L["chia_tap"].get(f, "").strip()
        if src in ("synth", "synthetic") and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "ảnh synthetic nằm trong tập test")
        if sp and pid:
            tap_nguoi[pid].add(sp)
        if src == "real" and pid in L["nguoi"]:
            pk = L["nguoi"][pid].get("phu_kien", "").strip()
            lg = r.get("light", "").strip()
            if pk and lg:
                dem_ma_tran[(pk, lg)] += 1

    for pid, taps in sorted(tap_nguoi.items()):
        if "train" in taps and "test" in taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có dữ liệu ở cả train và test")

    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lg in mt["cot"]:
            so_clip = dem_ma_tran[(pk, lg)]
            if so_clip < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lg}: {so_clip} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    cau_hinh = (
        ("eyes_closed", "eye", "closed", SO_FRAME_TOI_THIEU["eyes_closed"]),
        ("yawn", "mouth", "yawn", SO_FRAME_TOI_THIEU["yawn"]),
        ("phone", "gaze", "phone", SO_FRAME_TOI_THIEU["phone"]),
    )
    clips = sorted(set(L["frames"]) | set(L["events"]))
    for clip in clips:
        fr = L["frames"].get(clip, ())
        by_f = {int(r["frame"]): r for r in fr}

        # 1) Nhãn frame ngoài GIA_TRI
        loi_gt = [int(r["frame"]) for r in fr
                  if any(r.get(k) not in tap for k, tap in GIA_TRI.items())]
        for a, b in gop_frame(loi_gt):
            flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                 "nhãn frame nằm ngoài GIA_TRI")

        # 2) Hai sự kiện cùng loại chồng nhau & đối chiếu sự kiện -> frame
        evs = [e for e in L["events"].get(clip, ()) if int(e["end"]) >= int(e["start"])]
        theo_loai = defaultdict(list)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            theo_loai[ten].append((s, t))
            doan = [by_f[f] for f in range(s, t + 1) if f in by_f]
            if not doan:
                continue
            # Sự kiện quá ngắn đã có cờ su_kien_qua_ngan; so nhãn frame ở đây chỉ sinh
            # thêm cờ trùng (chớp mắt có frame eye=open ở biên là bình thường).
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            if ten == "eyes_closed" and any(r["eye"] == "open" for r in doan):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     "sự kiện eyes_closed chứa frame eye=open")
            elif ten == "yawn" and sum(r["mouth"] == "yawn" for r in doan) * 2 < len(doan):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     "sự kiện yawn có dưới 50% frame mouth=yawn")
            elif ten == "phone" and sum(r["gaze"] == "phone" for r in doan) * 2 < len(doan):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     "sự kiện phone có dưới 50% frame gaze=phone")

        for ten, ds in theo_loai.items():
            ds.sort()
            for (s1, t1), (s2, t2) in zip(ds, ds[1:]):
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"hai sự kiện {ten} chồng nhau ({s1}-{t1} và {s2}-{t2})")

        # 3) Đoạn nhãn liên tục đủ ngưỡng nhưng thiếu sự kiện phủ >= 50%
        if not fr:
            continue
        for ten, cot, gia_tri, nguong in cau_hinh:
            for i0, i1 in runs([r.get(cot) == gia_tri for r in fr]):
                n = i1 - i0 + 1
                if n < nguong:
                    continue
                sf, ef = int(fr[i0]["frame"]), int(fr[i1]["frame"])
                # Sự kiện ngược chiều (end < start) vẫn là "có sự kiện", chỉ bị gõ
                # ngược; chuẩn hoá hai đầu để không sinh thêm cờ thiếu sự kiện.
                phu = any(max(0, min(ef, t) - max(sf, s) + 1) * 2 >= (ef - sf + 1)
                          for s, t in (sorted((int(e["start"]), int(e["end"])))
                                       for e in L["events"].get(clip, ()) if e["event"] == ten))
                if not phu:
                    flag("dms", clip, f"{sf}-{ef}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gia_tri} liên tục {n} frame nhưng thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, fr in L["frames"].items():
        ear = {}                                   # frame -> (EAR mắt trái ảnh, EAR mắt phải ảnh)
        for r in fr:
            f = int(r["frame"])
            d = diem_dung_duoc(L, clip, f)
            ear[f] = (ear_mat(d, "mattrai"), ear_mat(d, "matphai"))
        doan = []                                  # (start, end, tên mắt, mức mở) mỗi mắt xét riêng
        for i, mat in enumerate(("mattrai", "matphai")):
            mo = [ear[int(r["frame"])][i] for r in fr
                  if r["eye"] == "open" and ear[int(r["frame"])][i] is not None]
            if not mo:
                continue
            muc_mo = statistics.median(mo)         # mức "mắt mở" của chính clip này, không dùng ngưỡng chung
            thap = [int(r["frame"]) for r in fr
                    if r["eye"] == "open" and ear[int(r["frame"])][i] is not None
                    and ear[int(r["frame"])][i] < 0.45 * muc_mo]
            doan += [(a, b, mat, muc_mo) for a, b in gop_frame(thap) if b - a + 1 >= 5]
        doan.sort()
        gop = []                                   # hai mắt cùng lệch một đoạn -> gộp thành MỘT cờ
        for a, b, mat, muc_mo in doan:
            if gop and a <= gop[-1][1]:
                gop[-1][1] = max(gop[-1][1], b); gop[-1][2].append(mat)
            else:
                gop.append([a, b, [mat], muc_mo])
        for a, b, mats, muc_mo in gop:
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                 f"{'+'.join(mats)}: eye=open nhưng EAR < 45% mức mở của clip ({muc_mo:.3f}); "
                 "nhãn sai hay điểm Bài 3 lóa kính?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    clips = sorted(set(L["frames"]) | {c for c, _ in L["diem"]})
    for clip in clips:
        frames = sorted({int(r["frame"]) for r in L["frames"].get(clip, ())}
                        | {f for c, f in L["diem"] if c == clip})
        loi = {"trung_point_id": [], "thieu_skeleton": [], "occ_va_out": [], "dao_trai_phai": []}
        for f in frames:
            rows = L["diem"].get((clip, f), [])
            if not rows:
                loi["thieu_skeleton"].append(f)
                continue
            by_group = defaultdict(list)
            for r in rows:
                by_group[r.get("group", "")].append(r["point_id"])
            if any(c > 1 for pids in by_group.values() for c in Counter(pids).values()):
                loi["trung_point_id"].append(f)
            if set(SKELETON) - {r["skeleton"] for r in rows}:
                loi["thieu_skeleton"].append(f)
            if any(r["occluded"] == "1" and r["outside"] == "1" for r in rows):
                loi["occ_va_out"].append(f)
            xs = {int(r["point_id"]): float(r["x"])
                  for r in rows if r["x"] != "" and r["outside"] == "0"}
            def mean_x(ids):
                vals = [xs[i] for i in ids if i in xs]
                return sum(vals) / len(vals) if vals else None
            mt, mp = mean_x(SKELETON["mattrai"]), mean_x(SKELETON["matphai"])
            lt, lp = mean_x(SKELETON["longmaytrai"]), mean_x(SKELETON["longmayphai"])
            if ((mt is not None and mp is not None and mt >= mp)
                    or (lt is not None and lp is not None and lt >= lp)):
                loi["dao_trai_phai"].append(f)
        mo_ta = {
            "trung_point_id": "trùng point_id trong cùng group",
            "thieu_skeleton": "thiếu hẳn skeleton Bài 3",
            "occ_va_out": "có điểm vừa occluded=1 vừa outside=1",
            "dao_trai_phai": "trái/phải theo ảnh bị đảo (trai >= phai)",
        }
        for quy_tac, fs in loi.items():
            for a, b in gop_frame(fs):
                flag("dms", clip, f"{a}-{b}", quy_tac, "cao", "Bài 3", mo_ta[quy_tac])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def polygons(a):
        """Các polygon của mặt nạ. RLE (dict) không xét polygon được -> bỏ qua thay vì làm script dừng."""
        seg = a.get("segmentation")
        return [p for p in seg if len(p) >= 6] if isinstance(seg, list) else []

    def trong_poly(x, y, poly):
        """Ray casting: điểm (x, y) nằm trong polygon [x0, y0, x1, y1, ...]."""
        pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
        trong = False
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                trong = not trong
        return trong

    def mat_na(a, wh):
        m = Image.new("1", wh, 0)
        d = ImageDraw.Draw(m)
        for poly in polygons(a):
            d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
        return np.array(m, dtype=bool)

    def thay(pose, k):
        """Điểm pose k Visible: có toạ độ, không Occluded, không Outside."""
        r = pose.get(k)
        return bool(r) and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def tam_trong(m, p):
        """Tâm bbox m nằm trong bbox p."""
        x, y, w, h = p["bbox"]; mx, my, mw, mh = m["bbox"]
        return x <= mx + mw / 2 <= x + w and y <= my + mh / 2 <= y + h

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        cheo = defaultdict(list)                       # seat -> mặt nạ diagonal
        for m in day:
            at = m.get("attributes", {})
            if at.get("part") == "diagonal":
                cheo[at.get("seat")].append(m)
        ghe_co_nguoi = {p.get("attributes", {}).get("seat") for p in nguoi}

        for p in nguoi:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pose = L["pose"].get(p["id"], {})
            # 1) belt=fastened mà ghế không có mặt nạ dây chéo. Bỏ qua khi:
            #    - thiếu seat (đã là thieu_thuoc_tinh);
            #    - có pose mà hai vai đều không Visible (không có căn cứ vẽ dây -> belt_khong_can_cu);
            #    - có mặt nạ chéo của ghế không ai được gán nằm trong box người (lỗi seat -> seat_theo_hong).
            vai_bi_che = bool(pose) and not thay(pose, 6) and not thay(pose, 7)
            mat_na_lac_ghe = any(tam_trong(m, p) for s, ms in cheo.items() if s not in ghe_co_nguoi for m in ms)
            if at.get("belt") == "fastened" and seat and not cheo.get(seat) and not vai_bi_che and not mat_na_lac_ghe:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat} belt=fastened nhưng không có mặt nạ diagonal")
            # 2) cổ tay Visible nằm trong mặt nạ dây chéo cùng ghế
            for m in cheo.get(seat, []) if seat else []:
                tay = [k for k in (10, 11) if thay(pose, k) and any(
                    trong_poly(float(pose[k]["x"]), float(pose[k]["y"]), poly) for poly in polygons(m))]
                if tay:
                    flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"{seat}: cổ tay {tay} Visible nằm trong mặt nạ dây chéo (chỉ tô pixel nhìn thấy)")

        # 3) hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        wh = kich_thuoc[img]
        mn = [(m, mat_na(m, wh)) for m in day]
        for i in range(len(mn)):
            for j in range(i + 1, len(mn)):
                (a, ma), (b, mb) = mn[i], mn[j]
                nho = min(ma.sum(), mb.sum())
                if nho == 0:
                    continue
                ti = (ma & mb).sum() / nho
                if ti > 0.30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ {a.get('attributes', {}).get('part')} {a.get('attributes', {}).get('seat')} và "
                         f"{b.get('attributes', {}).get('part')} {b.get('attributes', {}).get('seat')} trùng {ti:.0%}")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img_id in sorted(L["anh"]):
        for a in L["anh"][img_id]:
            if ten[a["category_id"]] != "person":
                continue
            pts = L["pose"].get(a["id"])
            if not pts:
                flag("oms", img_id, f"ann={a['id']}", "thieu_pose", "cao", "Bài 4",
                     "person không có skeleton pose")
                continue
            occ_out = [p for p, r in sorted(pts.items()) if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img_id, f"ann={a['id']}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa occluded=1 vừa outside=1")
            vis = sum(1 for r in pts.values()
                      if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0")
            co_moc_dau = any(p in pts and pts[p]["x"] != "" and pts[p]["outside"] == "0"
                             for p in MOC_DAU)
            scope = next((r.get("scope", "") for r in pts.values() if r.get("scope")), "")
            if vis < NGUONG_POSE_VISIBLE and co_moc_dau and scope != "UNCERTAIN_SCOPE":
                flag("oms", img_id, f"ann={a['id']}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {vis}/17 điểm Visible và còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE")
            def x_diem(p):
                r = pts.get(p)
                return float(r["x"]) if r and r["x"] != "" and r["outside"] == "0" else None
            dao = []
            for r_id, l_id, cap in ((6, 7, "vai"), (12, 13, "hông")):
                xr, xl = x_diem(r_id), x_diem(l_id)
                if xr is not None and xl is not None and xl >= xr:
                    dao.append(f"{cap} x({l_id})={xl:.1f}>=x({r_id})={xr:.1f}")
            if dao:
                flag("oms", img_id, f"ann={a['id']}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh: " + "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    import sys
    import numpy as np
    from PIL import Image

    ten = L["ten_lop"]
    file_anh = {im["id"]: im["file_name"] for im in L["coco"]["images"]}
    # Đường dẫn lô: nap_lo() không lưu (theo quy ước nhóm không sửa nap_lo), nên lấy L["lo"] nếu có,
    # không thì lấy đối số dòng lệnh là thư mục lô (có thư mục oms/). Không tìm được -> bỏ bước đọc ảnh.
    lo = L.get("lo") or next((a for a in sys.argv[1:] if os.path.isdir(os.path.join(a, "oms", "anh"))), None)
    thu_muc_anh = os.path.join(lo, "oms", "anh") if lo else None

    def thay(pose, k):
        r = pose.get(k)
        return bool(r) and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"

    def co_toa_do(pose, k):
        r = pose.get(k)
        return bool(r) and r["x"] != "" and r["outside"] == "0"

    def ghe_chua(x, y):
        for s, (x1, y1, x2, y2) in L["vung_ghe"].items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return s
        return None

    def tam_trong(a, b):
        """Tâm box a nằm trong box b."""
        ax, ay, aw, ah = a["bbox"]; bx, by, bw, bh = b["bbox"]
        cx, cy = ax + aw / 2, ay + ah / 2
        return bx <= cx <= bx + bw and by <= cy <= by + bh

    def long_ghe_co_nguoi(img, cs):
        """Độ lệch chuẩn độ sáng giữa lòng ghế trẻ em: ghế trống là mảng xám đều (std ~5),
        có trẻ thì có mặt sáng + tóc tối (std > 20). Chỉ là gợi ý — vẫn phải mở ảnh."""
        x, y, w, h = cs["bbox"]
        im = np.asarray(Image.open(os.path.join(thu_muc_anh, file_anh[img])).convert("L"), dtype=float)
        vung = im[int(y + h * .15):int(y + h * .85), int(x + w * .2):int(x + w * .8)]
        return vung.size > 0 and vung.std() > 15, vung.std()

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        ghe_co_day_cheo = {a.get("attributes", {}).get("seat") for a in anns
                           if ten[a["category_id"]] == "seatbelt" and a.get("attributes", {}).get("part") == "diagonal"}

        for p in nguoi:
            at = p.get("attributes", {})
            pose = L["pose"].get(p["id"], {})
            # 1) seat theo hông: trung điểm 12–13 nằm trong vùng ghế khác seat đã gán,
            #    trong khi đầu (mũi, điểm 1) nằm đúng ghế đã gán -> người gán nhìn theo đầu (nghiêng đầu).
            #    Nếu cả thân ở ghế khác thì đã là trung_ghe / ghe_tre_lech, không cờ trùng.
            if co_toa_do(pose, 12) and co_toa_do(pose, 13) and co_toa_do(pose, 1) and at.get("seat"):
                hx = (float(pose[12]["x"]) + float(pose[13]["x"])) / 2
                hy = (float(pose[12]["y"]) + float(pose[13]["y"])) / 2
                s = ghe_chua(hx, hy)
                s_dau = ghe_chua(float(pose[1]["x"]), float(pose[1]["y"]))
                if s and s != at["seat"] and s_dau == at["seat"]:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng hông ({hx:.0f},{hy:.0f}) nằm trong vùng {s}")
            # 2) belt=fastened mà cả hai vai không Visible và ghế không có mặt nạ dây chéo
            #    -> không có căn cứ thấy dây, nên là unknown. Có mặt nạ = thấy dây = fastened có căn cứ (hợp lệ).
            if (at.get("belt") == "fastened" and pose and not thay(pose, 6) and not thay(pose, 7)
                    and at.get("seat") not in ghe_co_day_cheo):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai (6, 7) không Visible -> nên là unknown?")

        for cs in ghe_tre:
            s_cs = cs.get("attributes", {}).get("seat")
            trong = [p for p in nguoi if tam_trong(p, cs)]
            # 3) person nằm trong box ghế trẻ em nhưng khác seat
            for p in trong:
                s_p = p.get("attributes", {}).get("seat")
                if s_p != s_cs:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person seat={s_p} nằm trong child_seat seat={s_cs}")
            # 4) ghế trẻ em không có trẻ: chỉ cờ khi lòng ghế trông có người (thiếu nhãn trẻ);
            #    ghế trống thật (mảng xám đều) là hợp lệ, không cờ.
            co_tre = any(p.get("attributes", {}).get("age") == "child" for p in trong) or any(
                p.get("attributes", {}).get("age") == "child" and p.get("attributes", {}).get("seat") == s_cs
                for p in nguoi)
            if not co_tre and thu_muc_anh:
                co_nguoi, std = long_ghe_co_nguoi(img, cs)
                if co_nguoi:
                    flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                         f"child_seat {s_cs} không có person child nhưng lòng ghế có nội dung (std {std:.0f}) "
                         "-> thiếu nhãn trẻ? mở ảnh")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
