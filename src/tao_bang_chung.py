"""Xuất ảnh đối chiếu từ report; không tự kết luận hoặc tạo issue đã xác nhận."""
import argparse
import csv
import os
from pathlib import Path

import xem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lot')
    parser.add_argument('report')
    parser.add_argument('--out', default='ket-qua/issue')
    parser.add_argument('--ngoai-co', nargs='*', type=int, default=[], help='Các image_id ngoài cờ cần xuất thêm')
    args = parser.parse_args()
    lot = Path(args.lot).resolve()
    with open(args.report, encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    output = Path(args.out).resolve()
    output.mkdir(parents=True, exist_ok=True)
    previous = Path.cwd()
    try:
        os.chdir(output)
        for image_id in sorted({int(r['doi_tuong']) for r in rows if r['phan'] == 'oms'} | set(args.ngoai_co)):
            xem.xem_oms(str(lot), image_id)
        samples = set()
        for r in rows:
            if r['phan'] != 'dms' or not r['vi_tri']: continue
            ends = [int(n) for n in r['vi_tri'].split('-')]
            samples.add((r['doi_tuong'], sum(ends) // len(ends)))
        for clip, frame in sorted(samples):
            xem.xem_dms(str(lot), clip, frame)
        for clip in sorted({r['doi_tuong'] for r in rows if r['quy_tac'] == 'ear_vs_nhan'}):
            xem.xem_ear(str(lot), clip)
        with open(lot/'dms/frames.csv', encoding='utf-8', newline='') as stream:
            labels = {(r['clip'], int(r['frame'])): r for r in csv.DictReader(stream)}
        for r in rows:
            if r['quy_tac'] != 'ear_vs_nhan': continue
            start, end = map(int, r['vi_tri'].split('-'))
            frame = (start+end)//2
            clip = r['doi_tuong']
            label = labels[(clip, frame)]
            box = tuple(int(float(label[k])) for k in ('face_x1','face_y1','face_x2','face_y2'))
            raw = xem.doc_frame(lot/'dms/video'/f'{clip}.mp4', frame)
            raw.crop(box).resize((600,600)).save(f'raw_{clip}_f{frame}.png')
    finally:
        os.chdir(previous)


if __name__ == '__main__':
    main()
