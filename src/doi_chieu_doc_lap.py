"""Đọc lại dữ liệu nguồn cho issue, không gọi các hàm checker ban đầu.

Đây là đối chiếu số liệu bằng công cụ, không thay kiểm ảnh và chữ ký cá nhân.
"""
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOT = ROOT/'lo/CAB-B01'


def read(path):
    with open(path, encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    confirmation_path=ROOT/'report/team/xac_nhan_nhom.json'
    confirmation=json.loads(confirmation_path.read_text(encoding='utf-8')) if confirmation_path.exists() else {}
    reviewer=confirmation.get('kiem_cheo',{})
    manifest = read(LOT/'hoso/manifest.csv')
    files = {r['file']: r for r in manifest}
    forms = {r['consent_id']: r for r in read(LOT/'hoso/phieu_dong_y.csv')}
    people = {r['person_id']: r for r in read(LOT/'hoso/nguoi_tham_gia.csv')}
    splits = {r['file']: r['split'] for r in read(LOT/'hoso/chia_tap.csv')}
    coverage = Counter((people[r['person_id']]['phu_kien'],r['light']) for r in manifest if r['source']=='real')
    target=json.loads((LOT/'hoso/muc_tieu.json').read_text(encoding='utf-8'))['muc_tieu_moi_o']
    frames=defaultdict(dict);events=defaultdict(list);points=defaultdict(list);pose=defaultdict(dict)
    for r in read(LOT/'dms/frames.csv'): frames[r['clip']][int(r['frame'])]=r
    for r in read(LOT/'dms/events.csv'): events[r['clip']].append(r)
    for r in read(LOT/'dms/face_points.csv'): points[r['clip'],int(r['frame'])].append(r)
    for r in read(LOT/'oms/pose_points.csv'): pose[int(r['person_ann_id'])][int(r['point'])]=r
    coco=json.loads((LOT/'oms/instances_default.json').read_text(encoding='utf-8'))
    anns={a['id']:a for a in coco['annotations']};names={c['id']:c['name'] for c in coco['categories']}
    images={i['id']:i for i in coco['images']}
    visible=lambda p:p['x']!='' and p['y']!='' and p['occluded']==p['outside']=='0'
    def ear(clip,frame,offset):
        p={int(r['point_id']):(float(r['x']),float(r['y'])) for r in points[clip,frame] if r['x'] and r['y'] and r['outside']=='0'}
        needed=[offset+i for i in (0,1,3,4,5,7)]
        if not all(i in p for i in needed):return None
        width=math.dist(p[offset],p[offset+4])
        return (math.dist(p[offset+1],p[offset+7])+math.dist(p[offset+3],p[offset+5]))/(2*width) if width else None
    masks={}
    def mask(a):
        import numpy as np
        from PIL import Image,ImageDraw
        if a['id'] not in masks:
            info=images[a['image_id']];im=Image.new('1',(info['width'],info['height']))
            draw=ImageDraw.Draw(im)
            for poly in a['segmentation']:draw.polygon(list(zip(poly[::2],poly[1::2])),fill=1)
            masks[a['id']]=np.array(im,dtype=bool)
        return masks[a['id']]
    result=[]
    for issue in read(ROOT/'ket-qua/issue_list.csv'):
        part,obj,rule=issue['phan'],issue['doi_tuong'],issue['quy_tac_script']
        ok=False;detail='Chưa có nhánh đối chiếu'
        if part=='hoso':
            r=files.get(obj,{})
            if rule in ('danh_tinh_ten','danh_tinh_gps'):
                value=r[issue['vi_tri']];detail=f"manifest[{obj}].{issue['vi_tri']}={value}"
                ok=bool(value) # Nội dung danh tính đã được đọc trực tiếp, không dùng phép kiểm này để phân loại tự động.
            elif rule=='thieu_phieu':
                ok=r['source']=='real' and not r['consent_id'];detail=f"source={r['source']}; consent_id={r['consent_id']!r}"
            elif rule.startswith('phieu_'):
                p=forms.get(r['consent_id'],{});detail=json.dumps(p,ensure_ascii=False)
                ok=bool(p) and (p['person_id']!=r['person_id'] if rule=='phieu_sai_nguoi' else
                    p['trang_thai']=='da_rut' or p['nguoi_tick']!='nguoi_tham_gia' or
                    any(p[k]!='1' for k in ('muc_dich','du_lieu','thoi_han','rut_lai','lien_he','don_vi')))
            elif rule=='synth_trong_test':
                detail=f"source={r['source']}; split={splits[obj]}";ok=r['source'] in ('synth','synthetic') and splits[obj]=='test'
            elif rule=='ro_ri_nguoi':
                selected={r['file']:splits[r['file']] for r in manifest if r['person_id']==obj}
                detail=json.dumps(selected);ok={'train','test'}<=set(selected.values())
            elif rule=='o_thieu':
                n=coverage[tuple(issue['vi_tri'].split('|'))];detail=f'{n}/{target} clip thật';ok=n<target
        elif part=='dms':
            start,end=map(int,issue['vi_tri'].split('-'));segment=[frames[obj][f] for f in range(start,end+1)]
            summary={k:dict(Counter(r[k] for r in segment)) for k in ('eye','mouth','head','gaze')}
            detail=json.dumps(summary,ensure_ascii=False)
            matching=[e for e in events[obj] if sorted((int(e['start']),int(e['end'])))==[start,end]]
            if rule=='end_nho_hon_start':ok=any(int(e['start'])>int(e['end']) for e in matching)
            elif rule=='su_kien_qua_ngan':ok=any(end-start+1<{'eyes_closed':16,'phone':30,'yawn':30}[e['event']] for e in matching)
            elif rule=='su_kien_vs_frame':
                for e in matching:
                    field,value={'eyes_closed':('eye','closed'),'yawn':('mouth','yawn'),'phone':('gaze','phone')}[e['event']]
                    ok|=(any(r['eye']=='open' for r in segment) if e['event']=='eyes_closed' else sum(r[field]==value for r in segment)*2<len(segment))
            elif rule=='frame_thieu_su_kien':
                for event,field,value,minimum in [('eyes_closed','eye','closed',16),('yawn','mouth','yawn',30),('phone','gaze','phone',30)]:
                    if len(segment)<minimum or not all(r[field]==value for r in segment):continue
                    ok=not any(e['event']==event and int(e['start'])<=int(e['end']) and
                               max(0,min(end,int(e['end']))-max(start,int(e['start']))+1)*2>=len(segment) for e in events[obj])
            elif rule=='gia_tri_khong_hop_le':
                valid={'eye':{'open','half','closed','occluded'},'mouth':{'closed','talk','yawn','occluded'},
                       'head':{'front','left','right','down','up'},'gaze':{'road','mirror','cluster','side','phone'}}
                ok=all(any(r[k] not in v for k,v in valid.items()) for r in segment)
            elif rule=='chong_lan':
                ok=any(a!=b and a['event']==b['event'] and max(int(a['start']),int(b['start']))==start and
                       min(int(a['end']),int(b['end']))==end for a in events[obj] for b in events[obj])
            elif rule=='ear_vs_nhan':
                findings=[]
                for offset in (14,22):
                    opening=[ear(obj,f,offset) for f,r in frames[obj].items() if r['eye']=='open']
                    opening=[v for v in opening if v is not None]
                    median=statistics.median(opening)
                    low=[f for f in range(start,end+1) if ear(obj,f,offset) is not None and ear(obj,f,offset)<.45*median]
                    findings.append(f'offset={offset}: median={median:.5f}, thấp={len(low)}/{len(segment)}')
                    ok|=len(low)==len(segment) and len(low)>=5 and all(r['eye']=='open' for r in segment)
                detail+='; '+'; '.join(findings)
            else:
                checks=[]
                for frame in range(start,end+1):
                    ps=points[obj,frame];ids=[int(p['point_id']) for p in ps]
                    if rule=='trung_point_id':checks.append(len(ids)!=len(set(ids)))
                    elif rule=='occ_va_out':checks.append(any(p['outside']==p['occluded']=='1' for p in ps))
                    elif rule=='thieu_skeleton':checks.append(any(not set(range(a,b))&set(ids) for a,b in [(0,5),(5,10),(10,14),(14,22),(22,30),(30,42),(42,50)]))
                    elif rule=='dao_trai_phai':
                        xy={int(p['point_id']):float(p['x']) for p in ps if p['x'] and p['outside']=='0'}
                        swapped=False
                        for left,right in [(range(0,5),range(5,10)),(range(14,22),range(22,30))]:
                            lx=[xy[p] for p in left if p in xy];rx=[xy[p] for p in right if p in xy]
                            swapped|=bool(lx and rx and statistics.mean(lx)>=statistics.mean(rx))
                        checks.append(swapped)
                ok=bool(checks) and all(checks);detail+=f'; điều kiện {rule}: {sum(checks)}/{len(segment)} frame'
        else:
            ids=[int(x) for x in issue['vi_tri'][4:].split(';')];a=anns[ids[0]];at=a.get('attributes',{});ps=pose[a['id']]
            detail=json.dumps({'annotation':ids,'attributes':at},ensure_ascii=False)
            same=[b for b in anns.values() if b['image_id']==int(obj)]
            if rule=='trung_ghe':ok=len(ids)>1 and len({anns[i]['attributes']['seat'] for i in ids})==1 and all(anns[i]['attributes']['age']=='adult' for i in ids)
            elif rule=='tre_ghe_lai':ok=at.get('age')=='child' and at.get('seat')=='S1'
            elif rule=='thieu_thuoc_tinh':ok=any(not at.get(k) for k in ('seat','age','belt'))
            elif rule=='thieu_mat_na':ok=at.get('belt')=='fastened' and not any(names[b['category_id']]=='seatbelt' and b['attributes'].get('seat')==at.get('seat') and b['attributes'].get('part')=='diagonal' for b in same)
            elif rule=='mat_na_trung':
                import numpy as np
                ma,mb=mask(a),mask(anns[ids[1]]);ratio=int(np.logical_and(ma,mb).sum())/min(int(ma.sum()),int(mb.sum()))
                ok=ratio>.3;detail+=f'; giao/nhỏ={ratio:.6f}'
            elif rule=='mat_na_phu_tay':
                m=mask(a);hits=[]
                for b in same:
                    if names[b['category_id']]!='person':continue
                    for pid in (10,11):
                        p=pose[b['id']].get(pid)
                        if p and visible(p):
                            x,y=int(float(p['x'])),int(float(p['y']))
                            if 0<=y<m.shape[0] and 0<=x<m.shape[1] and m[y,x]:hits.append((b['id'],pid,p['x'],p['y']))
                ok=bool(hits);detail+=f'; cổ tay={hits}'
            elif rule=='thieu_pose':ok=not ps
            elif rule=='pose_occ_out':
                bad=[i for i,p in ps.items() if p['occluded']==p['outside']=='1'];ok=bool(bad);detail+=f'; điểm={bad}'
            elif rule=='pose_thieu_scope':
                vis=[i for i,p in ps.items() if visible(p)]
                ok=len(vis)<6 and any(i in vis for i in range(1,6)) and any(p['scope']!='UNCERTAIN_SCOPE' for p in ps.values());detail+=f'; visible={vis}'
            elif rule=='pose_dao_lr':ok=any(float(ps[l]['x'])>=float(ps[r]['x']) for r,l in [(6,7),(12,13)] if r in ps and l in ps and ps[l]['x'] and ps[r]['x'])
        result.append(dict(ma_issue=issue['ma_issue'],phan=part,doi_tuong=obj,vi_tri=issue['vi_tri'],
                           quy_tac=rule,doi_chieu_so_lieu='khop' if ok else 'can_ra_lai',
                           bang_chung_doc_lap=detail,cong_cu='src/doi_chieu_doc_lap.py',
                           nguoi_kiem_cheo=reviewer.get('ho_ten','Nguyễn Tuấn Hưng'),
                           xac_nhan_ca_nhan='da_xac_nhan' if reviewer.get('da_xac_nhan') else 'cho_xac_nhan',
                           nguon_xac_nhan='report/team/xac_nhan_nhom.json' if reviewer.get('da_xac_nhan') else ''))
    path=ROOT/'ket-qua/kiem_cheo.csv'
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(result[0]));writer.writeheader();writer.writerows(result)
    print(f"Đối chiếu số liệu: {sum(r['doi_chieu_so_lieu']=='khop' for r in result)}/{len(result)}; {path.name}")
    return 0 if all(r['doi_chieu_so_lieu']=='khop' for r in result) else 1


if __name__=='__main__':
    raise SystemExit(main())
