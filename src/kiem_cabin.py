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
    """Tên dạng Ho_Ten; GPS chỉ là lỗi khi có cặp tọa độ, không cờ 'GPS tắt'."""
    name = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    gps = re.compile(r"GPS\s*[:=]?\s*(-?\d{1,2}\.\d+)\s*[,; ]\s*(-?\d{1,3}\.\d+)", re.I)
    for r in L["manifest"]:
        for column in ('file', 'ghi_chu'):
            if name.search(r[column]):
                flag('hoso', r['file'], column, 'danh_tinh_ten', 'cao', 'Ô 2', 'Tên chưa giả danh hóa')
            match = gps.search(r[column])
            if match and abs(float(match[1])) <= 90 and abs(float(match[2])) <= 180:
                flag('hoso', r['file'], column, 'danh_tinh_gps', 'cao', 'Ô 2', 'Có tọa độ GPS trong metadata')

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
    ticks = ('muc_dich', 'du_lieu', 'thoi_han', 'rut_lai', 'lien_he', 'don_vi')
    for r in L['manifest']:
        if r['source'] != 'real':
            continue
        cid = r['consent_id']
        p = L['phieu'].get(cid)
        if not cid:
            rule, detail = 'thieu_phieu', 'Nguồn real thiếu consent_id'
        elif p is None:
            rule, detail = 'phieu_khong_ton_tai', f'Không tìm thấy phiếu {cid}'
        elif p['person_id'] != r['person_id']:
            rule, detail = 'phieu_sai_nguoi', f"{cid}: {p['person_id']} khác {r['person_id']}"
        else:
            bad = [k for k in ticks if p.get(k) != '1']
            if p.get('nguoi_tick') != 'nguoi_tham_gia': bad.append('nguoi_tick')
            if p.get('trang_thai') == 'da_rut': bad.append('trang_thai')
            if not bad: continue
            rule, detail = 'phieu_khong_hop_le', f"{cid}: kiểm {', '.join(bad)}"
        flag('hoso', r['file'], 'consent_id', rule, 'cao', 'Ô 2', detail)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    splits, coverage = defaultdict(set), Counter()
    for r in L['manifest']:
        split = L['chia_tap'].get(r['file'])
        if split: splits[r['person_id']].add(split)
        if r['source'] in ('synth', 'synthetic') and split == 'test':
            flag('hoso', r['file'], 'split', 'synth_trong_test', 'cao', 'Ô 3', 'Synthetic nằm trong test')
        if r['source'] == 'real':
            person = L['nguoi'].get(r['person_id'], {})
            coverage[(person.get('phu_kien'), r['light'])] += 1
    for person, values in sorted(splits.items()):
        if {'train', 'test'} <= values:
            flag('hoso', person, 'split', 'ro_ri_nguoi', 'cao', 'Ô 3', 'Cùng người có trong train và test')
    target = L['muc_tieu']
    for accessory in target['hang']:
        for light in target['cot']:
            count = coverage[(accessory, light)]
            if count < target['muc_tieu_moi_o']:
                flag('hoso', 'ma_tran', f'{accessory}|{light}', 'o_thieu', 'tb', 'Ô 1',
                     f"{count} clip thật; mục tiêu {target['muc_tieu_moi_o']}")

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
    labels = {'eyes_closed': ('eye', 'closed'), 'yawn': ('mouth', 'yawn'), 'phone': ('gaze', 'phone')}
    for clip, rows in L['frames'].items():
        events = [e for e in L['events'].get(clip, []) if int(e['start']) <= int(e['end'])]
        for e in events:
            if e['event'] not in labels: continue
            start, end = int(e['start']), int(e['end'])
            field, value = labels[e['event']]
            segment = [r for r in rows if start <= int(r['frame']) <= end]
            mismatch = (any(r['eye'] == 'open' for r in segment) if e['event'] == 'eyes_closed'
                        else sum(r[field] == value for r in segment) * 2 < end - start + 1)
            if mismatch:
                flag('dms', clip, f'{start}-{end}', 'su_kien_vs_frame', 'cao', 'DMS',
                     f"Sự kiện dòng {e['row']} ({e['event']}) không khớp nhãn frame")
        for event, (field, value) in labels.items():
            for start, end in gop_frame([int(r['frame']) for r in rows if r[field] == value]):
                if end - start + 1 < SO_FRAME_TOI_THIEU[event]: continue
                covered = any(e['event'] == event and
                              max(0, min(end, int(e['end'])) - max(start, int(e['start'])) + 1) * 2 >= end-start+1
                              for e in events)
                if not covered:
                    flag('dms', clip, f'{start}-{end}', 'frame_thieu_su_kien', 'cao', 'DMS', f'Thiếu sự kiện {event}')
        invalid = [int(r['frame']) for r in rows if any(r[k] not in vals for k, vals in GIA_TRI.items())]
        for start, end in gop_frame(invalid):
            flag('dms', clip, f'{start}-{end}', 'gia_tri_khong_hop_le', 'cao', 'DMS', 'Nhãn ngoài GIA_TRI')
        for i, a in enumerate(events):
            for b in events[i+1:]:
                start, end = max(int(a['start']), int(b['start'])), min(int(a['end']), int(b['end']))
                if a['event'] == b['event'] and start <= end:
                    flag('dms', clip, f'{start}-{end}', 'chong_lan', 'cao', 'DMS',
                         f"Dòng {a['row']} và {b['row']}: {a['event']}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L['frames'].items():
        values = {int(r['frame']): {eye: ear_mat(diem_dung_duoc(L, clip, int(r['frame'])), eye)
                                   for eye in EAR_DIEM} for r in rows}
        bad = set()
        for eye in EAR_DIEM:
            baseline = [values[int(r['frame'])][eye] for r in rows if r['eye'] == 'open'
                        and values[int(r['frame'])][eye] is not None]
            if not baseline: continue
            threshold = .45 * statistics.median(baseline)
            frames = [int(r['frame']) for r in rows if r['eye'] == 'open'
                      and values[int(r['frame'])][eye] is not None and values[int(r['frame'])][eye] < threshold]
            for start, end in gop_frame(frames):
                if end-start+1 >= 5: bad.update(range(start, end+1))
        for start, end in gop_frame(bad):
            flag('dms', clip, f'{start}-{end}', 'ear_vs_nhan', 'cao', 'Bài 3',
                 'EAR < 45% trung vị mở của cùng clip/mắt; cần xem video phân biệt lỗi nhãn/điểm')

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    problems = defaultdict(list)
    for clip, rows in L['frames'].items():
        for r in rows:
            frame = int(r['frame'])
            points = L['diem'].get((clip, frame), [])
            ids = [int(p['point_id']) for p in points]
            if len(ids) != len(set(ids)): problems[(clip, 'trung_point_id')].append(frame)
            if any(not set(group).intersection(ids) for group in SKELETON.values()):
                problems[(clip, 'thieu_skeleton')].append(frame)
            if any(p['occluded'] == p['outside'] == '1' for p in points):
                problems[(clip, 'occ_va_out')].append(frame)
            coords = diem_dung_duoc(L, clip, frame)
            for left, right in [('mattrai', 'matphai'), ('longmaytrai', 'longmayphai')]:
                lx = [coords[p][0] for p in SKELETON[left] if p in coords]
                rx = [coords[p][0] for p in SKELETON[right] if p in coords]
                if lx and rx and statistics.mean(lx) >= statistics.mean(rx):
                    problems[(clip, 'dao_trai_phai')].append(frame)
    for (clip, rule), frames in sorted(problems.items()):
        for start, end in gop_frame(frames):
            flag('dms', clip, f'{start}-{end}', rule, 'cao', 'Bài 3', 'Kiểm cấu trúc 50 điểm và trái/phải theo ảnh')

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw
    images = {im['id']: im for im in L['coco']['images']}
    for image_id, anns in L['anh'].items():
        belts = [a for a in anns if L['ten_lop'][a['category_id']] == 'seatbelt']
        people = [a for a in anns if L['ten_lop'][a['category_id']] == 'person']
        info = images[image_id]
        masks = {}
        for belt in belts:
            im = Image.new('1', (info['width'], info['height']))
            draw = ImageDraw.Draw(im)
            for poly in belt.get('segmentation', []):
                if len(poly) >= 6: draw.polygon(list(zip(poly[::2], poly[1::2])), fill=1)
            masks[belt['id']] = np.asarray(im, dtype=bool)
        for person in people:
            attrs = person.get('attributes', {})
            diagonal = [b for b in belts if b.get('attributes', {}).get('seat') == attrs.get('seat')
                        and b.get('attributes', {}).get('part') == 'diagonal']
            if attrs.get('belt') == 'fastened' and not diagonal:
                flag('oms', image_id, f"ann={person['id']}", 'thieu_mat_na', 'cao', 'Bài 2', 'Đã thắt dây nhưng thiếu mặt nạ diagonal')
        for belt in belts:
            if belt.get('attributes', {}).get('part') != 'diagonal': continue
            wrists = []
            for person in people:
                for pid in (10, 11):
                    p = L['pose'].get(person['id'], {}).get(pid)
                    if not p or not pose_visible(p): continue
                    x, y = int(float(p['x'])), int(float(p['y']))
                    if 0 <= x < info['width'] and 0 <= y < info['height'] and masks[belt['id']][y, x]:
                        wrists.append(f"person={person['id']} point={pid} ({p['x']},{p['y']})")
            if wrists:
                flag('oms', image_id, f"ann={belt['id']}", 'mat_na_phu_tay', 'cao', 'Bài 2', '; '.join(wrists))
        for i, a in enumerate(belts):
            for b in belts[i+1:]:
                ma, mb = masks[a['id']], masks[b['id']]
                small = min(int(ma.sum()), int(mb.sum()))
                overlap = int(np.logical_and(ma, mb).sum())
                if small and overlap / small > .30:
                    flag('oms', image_id, f"ann={a['id']};{b['id']}", 'mat_na_trung', 'cao', 'Bài 2',
                         f'Giao/mặt nạ nhỏ = {overlap/small:.1%}')


def pose_visible(p):
    return p.get('x', '') != '' and p.get('y', '') != '' and p.get('occluded') == '0' and p.get('outside') == '0'

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for image_id, anns in L['anh'].items():
        for a in anns:
            if L['ten_lop'][a['category_id']] != 'person': continue
            points = L['pose'].get(a['id'], {})
            def report(rule, detail):
                flag('oms', image_id, f"ann={a['id']}", rule, 'cao', 'Bài 4', detail)
            if not points:
                report('thieu_pose', 'Person không có skeleton pose')
                continue
            bad = [str(i) for i, p in points.items() if p['occluded'] == p['outside'] == '1']
            if bad: report('pose_occ_out', 'Occluded và Outside đồng thời: ' + ','.join(bad))
            visible = [i for i, p in points.items() if pose_visible(p)]
            if len(visible) < NGUONG_POSE_VISIBLE and any(i in visible for i in MOC_DAU):
                if any(p.get('scope') != 'UNCERTAIN_SCOPE' for p in points.values()):
                    report('pose_thieu_scope', f'{len(visible)} điểm Visible, còn mốc đầu, thiếu UNCERTAIN_SCOPE')
            for right, left in ((6, 7), (12, 13)):
                pair = [points.get(i) for i in (right, left)]
                if all(p and p['x'] != '' and p['outside'] == '0' for p in pair):
                    if float(pair[1]['x']) >= float(pair[0]['x']):
                        report('pose_dao_lr', f'x({left}) >= x({right}); trái/phải theo ảnh')
                        break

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
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    import sys
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    FLAGS.clear()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
