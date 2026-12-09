"""Kiểm bản nộp local: tests, tái tạo CSV, mục tiêu luyện và liên kết bằng chứng.

Chạy từ gốc repo: python -X utf8 src/kiem_tra_ban_nop.py
Không commit/push hoặc ký xác nhận thay người dùng.
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import cham_report as grade

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with open(path, encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    checks = []
    def check(condition, label):
        checks.append({'kiem_tra': label, 'dat': bool(condition)})
        print(('PASS ' if condition else 'FAIL ') + label)
    def run(*args):
        return subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=ROOT,
                              capture_output=True, text=True, encoding='utf-8')
    result = run('-m', 'unittest', 'discover', '-s', 'tests', '-v')
    (ROOT/'ket-qua/tests.txt').write_text(result.stdout+result.stderr, encoding='utf-8')
    check(result.returncode == 0, 'Unit tests')
    reports = {}
    with tempfile.TemporaryDirectory() as temp:
        for lot, folder in [('CAB-L01','luyen'), ('CAB-B01','lo')]:
            dest=Path(temp)/f'{lot}.csv'
            result=run('src/kiem_cabin.py', f'{folder}/{lot}', '--out', str(dest))
            check(result.returncode == 0, f'Checker chạy được {lot}')
            if result.returncode: print(result.stderr); continue
            generated=read(dest); submitted=read(ROOT/f'ket-qua/report_{lot}.csv')
            check(grade.doi_chieu_report(generated,submitted)==(0,0), f'Report {lot} tái tạo khớp toàn bộ 7 cột')
            reports[lot]=generated
    training=grade.cham(reports.get('CAB-L01',[]),read(ROOT/'luyen/dap_an_CAB-L01.csv'))
    true=training[4][grade.BAT_BUOC]; false=training[5][grade.BAT_BUOC]; total=training[3][grade.BAT_BUOC]
    precision=true/(true+false) if true+false else 0
    recall=true/total if total else 0
    check(precision >= .7 and recall >= .8,'Đạt mục tiêu lô luyện')
    flags=reports.get('CAB-B01',[])
    issues=read(ROOT/'ket-qua/issue_list.csv')
    def key(row, rule='quy_tac'):
        return row['phan'],row['doi_tuong'],row['vi_tri'],row[rule]
    issue_keys={key(row,'quy_tac_script') for row in issues}
    report_keys={key(row) for row in flags}
    check(len(issues)>=20 and len({r['ma_issue'] for r in issues})==len(issues),'Ít nhất 20 issue, mã không trùng')
    check(issue_keys<=report_keys,'Mọi issue khớp cờ report hiện tại')
    required={key(row) for row in flags if row['phan']=='oms' and row['muc']=='cao'}
    check(required<=issue_keys,'Bao phủ toàn bộ OMS mức cao')
    check(all(all(r.get(k,'').strip() for k in ('anh_cat_hoac_toa_do','bai_phien_ban_dieu_khoan',
          'quyet_dinh','viec_can_lam','nguoi_xu_ly')) for r in issues),'Issue đủ bằng chứng, guideline, quyết định và người xử lý')
    check(all((ROOT/r['anh_cat_hoac_toa_do']).is_file() for r in issues if r['phan'] in ('dms','oms')),
          'Ảnh bằng chứng được tham chiếu tồn tại')
    team=(ROOT/'TEAM.md').read_text(encoding='utf-8')
    students=re.findall(r'^\|\s*(2A\d+)\s*\|',team,re.M)
    check(len(students)==5 and all(list((ROOT/'report/team').glob(f'{s}_*.md')) for s in students),
          'Đủ 5 báo cáo cá nhân theo TEAM.md')
    check((ROOT/'ket-qua/prompt_ai.md').is_file() and (ROOT/'report/team/group_report.md').is_file(),
          'Có prompt AI và báo cáo nhóm')
    cases=read(ROOT/'ket-qua/ai_test_results.csv')
    check(len(cases)==10 and all(r['dat']=='True' for r in cases) and sum(int(r['so_co']) for r in cases)==5,
          'Kết quả 5 sai + 5 đúng đầy đủ')
    audit=run('src/doi_chieu_doc_lap.py')
    check(audit.returncode==0,'Đối chiếu lần hai trực tiếp từ dữ liệu nguồn')
    if audit.returncode: print(audit.stdout+audit.stderr)
    audit_rows=read(ROOT/'ket-qua/kiem_cheo.csv')
    check({r['ma_issue'] for r in audit_rows}=={r['ma_issue'] for r in issues} and
          all(r['doi_chieu_so_lieu']=='khop' for r in audit_rows),'Biên bản số liệu bao phủ toàn bộ issue')
    check((ROOT/'ket-qua/bien_ban_kiem_cheo.md').is_file() and (ROOT/'ket-qua/quyet_dinh_lo.md').is_file(),
          'Có biên bản đối chiếu và quyết định kỹ thuật HOLD')
    confirmation_path=ROOT/'report/team/xac_nhan_nhom.json'
    confirmation=json.loads(confirmation_path.read_text(encoding='utf-8')) if confirmation_path.exists() else {}
    approved=(all(confirmation.get('bao_cao_ca_nhan',{}).get(s) for s in students)
              and confirmation.get('kiem_cheo',{}).get('da_xac_nhan')
              and confirmation.get('quyet_dinh',{}).get('da_xac_nhan')
              and confirmation.get('quyet_dinh',{}).get('gia_tri')=='HOLD'
              and confirmation.get('o5_da_xac_nhan'))
    check(approved,'Có xác nhận người dùng về kiểm chéo, HOLD, 5 báo cáo và Ô 5')
    unchanged=subprocess.run(['git','diff','--quiet','HEAD','--','lo','luyen'],cwd=ROOT).returncode==0
    check(unchanged,'Dữ liệu đầu vào tracked không thay đổi so với HEAD')
    summary={'checks':checks,'training':{'precision':precision,'recall':recall},
             'CAB-B01':{'flags':len(flags),'by_part':dict(Counter(r['phan'] for r in flags)),
                        'high_oms':len(required),'issues':len(issues)},
             'report_sha256':hashlib.sha256((ROOT/'ket-qua/report_CAB-B01.csv').read_bytes()).hexdigest(),
             'confirmation_source':'report/team/xac_nhan_nhom.json',
             'manual_pending':(['Từng người tự nộp LMS; bổ sung minh chứng các buổi trước nếu Coach yêu cầu'] if approved
                               else ['Chưa đủ xác nhận cá nhân trong report/team/xac_nhan_nhom.json','Từng người tự nộp LMS']),
             'publication_policy':'Không commit hoặc push theo yêu cầu người dùng'}
    (ROOT/'ket-qua/validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return 0 if all(c['dat'] for c in checks) else 1


if __name__ == '__main__':
    raise SystemExit(main())
