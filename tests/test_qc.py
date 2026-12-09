"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)

    def _make_face_rows(self, clip, frame, *, dup=False, drop_skel=None, occ_out=False, swap_lr=False):
        rows = []
        for skel, ids in qc.SKELETON.items():
            if skel == drop_skel:
                continue
            for idx, pid in enumerate(ids):
                eff_pid = ids[0] if (dup and skel == "mattrai" and idx == 1) else pid
                x = 100.0 + pid
                if swap_lr and skel in ("longmaytrai", "mattrai"):
                    x = 300.0 + pid
                elif swap_lr and skel in ("longmayphai", "matphai"):
                    x = 50.0 + pid
                occ = "1" if (occ_out and pid == 33) else "0"
                out = "1" if (occ_out and pid == 33) else "0"
                rows.append({
                    "clip": clip, "frame": str(frame), "group": "F1", "skeleton": skel,
                    "point_id": str(eff_pid), "x": str(x), "y": "200.0",
                    "occluded": occ, "outside": out,
                })
        return rows

    def test_todo5_bai3_cau_truc_detects_errors_and_ignores_valid_outside(self):
        diem = {
            ("c1", 0): self._make_face_rows("c1", 0),
            ("c1", 1): self._make_face_rows("c1", 1, dup=True),
            ("c1", 2): self._make_face_rows("c1", 2, drop_skel="longmayphai"),
            ("c1", 3): self._make_face_rows("c1", 3, occ_out=True),
            ("c1", 4): self._make_face_rows("c1", 4, swap_lr=True),
        }
        # Mask case: outside=1 with occluded=0 must not be flagged
        for row in diem[("c1", 0)]:
            if row["skeleton"] == "moingoai":
                row["outside"] = "1"
        L = {"frames": {"c1": [{"frame": str(i)} for i in range(5)]}, "diem": diem}
        with patch.object(qc, "FLAGS", []):
            qc.todo5_bai3_cau_truc(L)
            got = {(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("trung_point_id", "1-1"),
                ("thieu_skeleton", "2-2"),
                ("occ_va_out", "3-3"),
                ("dao_trai_phai", "4-4"),
            })

    def test_todo7_bai4_pose_detects_errors_and_allows_crossed_wrists_and_scope(self):
        def make_pose(vis_count=15, occ_out=False, swap_shoulders=False, cross_wrists=False, scope=""):
            pts = {}
            coords = {1: (500, 100), 2: (510, 95), 3: (490, 95), 4: (520, 100), 5: (480, 100),
                      6: (560, 200), 7: (440, 200), 8: (570, 260), 9: (430, 260),
                      10: (540, 300), 11: (460, 300), 12: (540, 350), 13: (460, 350),
                      14: (540, 420), 15: (460, 420), 16: (540, 480), 17: (460, 480)}
            if swap_shoulders:
                coords[6], coords[7] = coords[7], coords[6]
            if cross_wrists:
                coords[10], coords[11] = coords[11], coords[10]
            for p, (x, y) in coords.items():
                occ = "1" if (p > vis_count or (occ_out and p == 14)) else "0"
                out = "1" if (occ_out and p == 14) else "0"
                pts[p] = {"point": str(p), "x": str(x), "y": str(y),
                          "occluded": occ, "outside": out, "scope": scope}
            return pts

        L = {
            "ten_lop": {1: "person"},
            "anh": {
                1: [{"id": 10, "category_id": 1}],                                  # thieu_pose
                2: [{"id": 20, "category_id": 1}, {"id": 21, "category_id": 1}],   # occ_out & valid crossed wrists
                3: [{"id": 30, "category_id": 1}, {"id": 31, "category_id": 1}],   # thieu_scope & valid UNCERTAIN_SCOPE
                4: [{"id": 40, "category_id": 1}],                                  # pose_dao_lr
            },
            "pose": {
                20: make_pose(occ_out=True),
                21: make_pose(cross_wrists=True),
                30: make_pose(vis_count=5, scope=""),
                31: make_pose(vis_count=5, scope="UNCERTAIN_SCOPE"),
                40: make_pose(swap_shoulders=True),
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(L)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("1", "ann=10", "thieu_pose"),
                ("2", "ann=20", "pose_occ_out"),
                ("3", "ann=30", "pose_thieu_scope"),
                ("4", "ann=40", "pose_dao_lr"),
            })


if __name__ == "__main__":
    unittest.main()
