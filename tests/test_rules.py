"""Kiểm hồi quy quy tắc, biên thời gian và 10 ca đối chứng cho prompt AI."""
import copy
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import kiem_cabin as qc


def consent_cases():
    valid = dict(consent_id='C1', person_id='P1', nguoi_tick='nguoi_tham_gia',
                 trang_thai='hieu_luc', **{k: '1' for k in
                 ('muc_dich', 'du_lieu', 'thoi_han', 'rut_lai', 'lien_he', 'don_vi')})
    row = dict(file='sample.mp4', source='real', person_id='P1', consent_id='C1')
    cases = []
    for name, row_changes, form_changes, expected in [
        ('sai_1_thieu_ma', {'consent_id': ''}, {}, 'thieu_phieu'),
        ('sai_2_ma_khong_ton_tai', {'consent_id': 'C404'}, {}, 'phieu_khong_ton_tai'),
        ('sai_3_sai_nguoi', {}, {'person_id': 'P2'}, 'phieu_sai_nguoi'),
        ('sai_4_da_rut', {}, {'trang_thai': 'da_rut'}, 'phieu_khong_hop_le'),
        ('sai_5_thieu_tick', {}, {'lien_he': '0'}, 'phieu_khong_hop_le'),
        ('dung_1_real_hop_le', {}, {}, None),
        ('dung_2_synth', {'source': 'synth', 'consent_id': ''}, {}, None),
        ('dung_3_synthetic', {'source': 'synthetic', 'consent_id': ''}, {}, None),
        ('dung_4_nguoi_khac_hop_le', {'person_id': 'P2'}, {'person_id': 'P2'}, None),
        ('dung_5_file_khac', {'file': 'second.mp4'}, {}, None),
    ]:
        cases.append((name, {'manifest': [{**row, **row_changes}],
                            'phieu': {'C1': {**valid, **form_changes}}}, expected))
    return cases


class RulesTest(unittest.TestCase):
    def flags(self, fn, lot):
        with patch.object(qc, 'FLAGS', []):
            fn(lot)
            return copy.deepcopy(qc.FLAGS)

    def test_ai_five_bad_five_good(self):
        for name, lot, expected in consent_cases():
            with self.subTest(case=name):
                result = self.flags(qc.todo1_hoso_phieu, lot)
                self.assertEqual([r['quy_tac'] for r in result], [expected] if expected else [])

    def test_consent_must_be_voluntary(self):
        lot = consent_cases()[5][1]
        lot['phieu']['C1']['nguoi_tick'] = 'nhan_vien'
        self.assertEqual(self.flags(qc.todo1_hoso_phieu, lot)[0]['quy_tac'], 'phieu_khong_hop_le')

    def test_synth_alias_and_real_only_coverage(self):
        lot = dict(manifest=[dict(file='a', source='synth', person_id='P1', light='ngay'),
                             dict(file='b', source='real', person_id='P1', light='ngay')],
                   chia_tap={'a': 'test', 'b': 'train'}, nguoi={'P1': {'phu_kien': 'kinh'}},
                   muc_tieu={'hang': ['kinh'], 'cot': ['ngay'], 'muc_tieu_moi_o': 2})
        flags = self.flags(qc.todo2_hoso_chia_tap_ma_tran, lot)
        self.assertEqual({f['quy_tac'] for f in flags}, {'synth_trong_test', 'ro_ri_nguoi', 'o_thieu'})
        self.assertIn('1 clip', next(f['chi_tiet'] for f in flags if f['quy_tac'] == 'o_thieu'))

    def test_event_boundary_and_frame_gaps(self):
        for numbers, expected in [(range(15), False), (range(16), True), (list(range(8))+list(range(9,17)), False)]:
            lot = {'events': {}, 'frames': {'c': [dict(frame=str(i), eye='closed', mouth='closed',
                   head='front', gaze='road') for i in numbers]}}
            flags = self.flags(qc.todo3_dms_su_kien_vs_frame, lot)
            self.assertEqual(any(f['quy_tac'] == 'frame_thieu_su_kien' for f in flags), expected)

    def test_half_event_coverage_inclusive(self):
        lot = {'events': {'c': [dict(start='0', end='7', event='eyes_closed', row='1')]},
               'frames': {'c': [dict(frame=str(i), eye='closed', mouth='closed', head='front', gaze='road') for i in range(16)]}}
        self.assertFalse(self.flags(qc.todo3_dms_su_kien_vs_frame, lot))

    def test_ear_clip_baseline_and_minimum_duration(self):
        for low_count, expected in [(4, False), (5, True)]:
            lot = {'frames': {'glasses': [dict(frame=str(i), eye='open') for i in range(30)]}}
            with patch.object(qc, 'diem_dung_duoc', side_effect=lambda lot, clip, frame: frame), \
                 patch.object(qc, 'ear_mat', side_effect=lambda frame, eye: .04 if frame < low_count else .18):
                flags = self.flags(qc.todo4_dms_ear, lot)
            self.assertEqual(bool(flags), expected)

    def test_crossed_wrists_are_valid(self):
        points = {i: dict(x=str(10 if i % 2 else 20), y='5', occluded='0', outside='0', scope='') for i in range(1,18)}
        points[10]['x'], points[11]['x'] = '5', '25'
        lot = {'ten_lop': {1:'person'}, 'anh': {1:[{'id':1, 'category_id':1}]}, 'pose': {1:points}}
        self.assertFalse(self.flags(qc.todo7_bai4_pose, lot))

    def test_gps_off_is_valid(self):
        rows = [dict(file='c.mp4', ghi_chu='GPS tắt'), dict(file='b.mp4', ghi_chu='GPS: 10.123, 106.456')]
        flags = self.flags(qc.hoso_danh_tinh_co_ban, {'manifest': rows})
        self.assertEqual([(f['doi_tuong'], f['quy_tac']) for f in flags], [('b.mp4', 'danh_tinh_gps')])

    def test_mask_overlap_and_visible_wrist(self):
        def belt(ident, poly):
            return dict(id=ident, category_id=2, attributes={'part':'diagonal', 'seat':'S1'}, segmentation=[poly])
        person = dict(id=1, category_id=1, attributes={'seat':'S1','belt':'fastened'})
        lot = {'ten_lop': {1:'person',2:'seatbelt'}, 'coco': {'images':[{'id':1,'width':30,'height':30}]},
               'anh': {1:[person,belt(2,[2,2,10,2,10,10,2,10]),belt(3,[2,2,10,2,10,10,2,10])]},
               'pose': {1:{10:dict(x='5',y='5',occluded='0',outside='0')}}}
        flags = self.flags(qc.todo6_bai2_mat_na, lot)
        self.assertEqual(Counter(f['quy_tac'] for f in flags), {'mat_na_phu_tay':2,'mat_na_trung':1})
        lot['pose'][1][10]['occluded']='1'
        self.assertEqual([f['quy_tac'] for f in self.flags(qc.todo6_bai2_mat_na,lot)], ['mat_na_trung'])

    def test_missing_mask_uses_same_seat(self):
        lot = {'ten_lop':{1:'person',2:'seatbelt'},'coco':{'images':[{'id':1,'width':30,'height':30}]},
               'anh':{1:[dict(id=1,category_id=1,attributes={'seat':'S1','belt':'fastened'}),
                         dict(id=2,category_id=2,attributes={'seat':'S2','part':'diagonal'},segmentation=[])]},'pose':{}}
        self.assertEqual([f['quy_tac'] for f in self.flags(qc.todo6_bai2_mat_na,lot)],['thieu_mat_na'])

    def test_missing_face_group_and_contradictory_states(self):
        from collections import defaultdict
        points=[dict(point_id=str(i),x=str(i),y='1',occluded='0',outside='0') for i in range(50) if i not in range(5,10)]
        points[0].update(occluded='1',outside='1')
        points.append(dict(points[-1]))
        lot={'frames':{'c':[{'frame':'0'}]},'diem':defaultdict(list,{('c',0):points})}
        flags=self.flags(qc.todo5_bai3_cau_truc,lot)
        self.assertEqual({f['quy_tac'] for f in flags},{'thieu_skeleton','occ_va_out','trung_point_id'})


if __name__ == '__main__':
    unittest.main()
