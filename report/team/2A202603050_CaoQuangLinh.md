# Báo cáo cá nhân Day 23 · Cabin Data QC

- MSSV: 2A202603050
- Họ và tên: Cao Quang Linh
- Tên nhóm: HaiDang — K5-L2, ca sáng

## Phần việc và bằng chứng

Theo phân công trong `TEAM.md`, tôi phụ trách **OMS QC** (`phan=oms`): hoàn thành TODO-6 và TODO-7 trong `src/kiem_cabin.py`, đối chiếu nhãn box (`person`, `child_seat`, `item`) và mặt nạ `seatbelt`, xác nhận toàn bộ 12 cờ OMS mức `cao` trên `lo/CAB-B01`, và kiểm tra mẫu ngoài cờ OMS. Kết quả được Nguyễn Tuấn Hưng (2A202603199) kiểm chéo và Nguyễn Hải Đăng (2A202603190) tổng hợp quyết định lô.

### 1. Hoàn thành TODO-6, TODO-7 và kiểm thử OMS

- **TODO-6 (`todo6_bai2_mat_na`, Bài 2):** kiểm tra người gắn `belt=fastened` nhưng ghế đó thiếu mặt nạ `diagonal` (`thieu_mat_na`), cổ tay `pose` (điểm 10, 11) trạng thái `Visible` nằm trong vùng mặt nạ dây chéo (`mat_na_phu_tay`), và hai mặt nạ giao nhau lớn hơn 30% diện tích mặt nạ nhỏ hơn (`mat_na_trung`).
- **TODO-7 (`todo7_bai4_pose`, Bài 4):** kiểm tra `person` thiếu skeleton (`thieu_pose`), điểm vừa `occluded=1` vừa `outside=1` (`pose_occ_out`), dưới 6 điểm `Visible` khi còn mốc đầu 1–5 nhưng thiếu `scope=UNCERTAIN_SCOPE` (`pose_thieu_scope`), và đảo trái/phải theo ảnh cho vai 6/7, hông 12/13 (`pose_dao_lr`, bỏ qua cổ tay khoanh).
- **Lô luyện `luyen/CAB-L01`:** phần OMS bắt đủ **7/7** lỗi OMS bắt buộc (`trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `that_day_khong_mask`, `mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`), góp phần vào kết quả chung của nhóm là precision bắt buộc **86,7%**, recall bắt buộc **100%** (26/26), điểm script bắt buộc 40/40. Bằng chứng: `ket-qua/report_CAB-L01.csv`, `ket-qua/cham_CAB-L01.txt`.
- **Unit tests:** toàn bộ 19 unit tests của repo đều qua, trong đó có 4 test trực tiếp cho OMS (`test_missing_age_can_be_reported_alongside_duplicate_seat` trong `tests/test_qc.py` và `test_crossed_wrists_are_valid`, `test_mask_overlap_and_visible_wrist`, `test_missing_mask_uses_same_seat` trong `tests/test_rules.py`).

### 2. Rà soát toàn bộ 12 cờ OMS mức cao trên CAB-B01

Script quét 40 ảnh OMS với 264 annotation (`person`: 97, `seatbelt`: 150, `child_seat`: 10, `item`: 7) và sinh **12 cờ OMS mức `cao`** trong `ket-qua/report_CAB-B01.csv` (trên tổng số 55 cờ toàn lô của nhóm). Tôi đã mở ảnh overlay `ket-qua/issue/xem_oms_*.png` và đối chiếu `instances_default.json`, `pose_points.csv`, `so_do_ghe.json` cho đủ **12/12 issue** (`I-005`–`I-007`, `I-047`–`I-055`) trong `ket-qua/issue_list.csv`:

| Nhóm quy tắc | Mã quy tắc | Issue (`image_id`, `vi_tri`) |
| --- | --- | --- |
| Bài 1 (cơ bản) | `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh` | `I-005` (`3`, `ann=15;18`), `I-006` (`9`, `ann=51`), `I-007` (`12`, `ann=85`) |
| Bài 2 (TODO-6) | `thieu_mat_na`, `mat_na_trung`, `mat_na_phu_tay` | `I-047` (`17`, `ann=117`), `I-048` (`19`, `ann=131;132`), `I-049` (`21`, `ann=146`), `I-050` (`33`, `ann=219`), `I-051` (`38`, `ann=246`) |
| Bài 4 (TODO-7) | `pose_dao_lr`, `pose_occ_out`, `pose_thieu_scope`, `thieu_pose` | `I-052` (`23`, `ann=160`), `I-053` (`26`, `ann=180`), `I-054` (`28`, `ann=194`), `I-055` (`31`, `ann=206`) |

Một số ca tiêu biểu đã xác nhận:

- **I-006 (ảnh 9, `ann=51`):** `seat=S1` (ghế lái) bị gán `age=child`, `can_review=true`. Không coi `can_review=true` là lỗi; vấn đề là tài xế ở ghế S1 bị gán nhầm `age=child`, cần rà và sửa về `adult` sau khi reviewer xác nhận. Ảnh: `ket-qua/issue/xem_oms_9.png`.
- **I-049 (ảnh 21, `ann=146`):** mặt nạ `diagonal` S1 phủ lên cổ tay `Visible` `point=10` của `person=145` tại `(996.8, 597.0)`; cần cắt vùng bàn tay khỏi mặt nạ dây, chỉ giữ pixel dây nhìn thấy. Ảnh: `ket-qua/issue/xem_oms_21.png`.
- **I-050 (ảnh 33, `ann=219`):** máy cờ `thieu_mat_na` ở ghế S5 (`belt=fastened`). Mở ảnh thấy vùng ngực bị che khuất, hai vai (điểm 6, 7) và hông (điểm 12, 13) đều `Occluded`, không thấy dây; hướng xử lý là sửa `belt=unknown`, không vẽ mặt nạ xuyên vùng che. Ảnh: `ket-qua/issue/xem_oms_33.png`.
- **I-051 (ảnh 38, `ann=246`):** máy cờ `thieu_mat_na` vì person được gán `seat=S4` theo đầu nghiêng sang S4, trong khi trung điểm hông (12, 13) nằm ở `S3` (`(958.75, 319.45)`) và ghế S3 đã có đủ mặt nạ `diagonal` (`ann=247`), `lap` (`ann=248`); hướng xử lý là sửa `seat=S3`, không tạo mask giả cho S4. Ảnh: `ket-qua/issue/xem_oms_38.png`.
- **I-052 (ảnh 23, `ann=160`):** `pose_dao_lr` do `x(7)=391.1 > x(6)=219.1` và `x(13)=359.5 > x(12)=247.9`, sai quy ước L = trái ảnh = số lẻ. Ảnh: `ket-qua/issue/xem_oms_23.png`.

### 3. Kiểm mẫu ngoài cờ, kiểm chéo và hoàn thiện hồ sơ cá nhân

- **Mẫu ngoài cờ OMS (`ket-qua/kiem_ngoai_co.csv`):** kiểm tra 5 ảnh `1, 5, 14, 25, 36`. Ảnh `1` và `5` chưa thấy lỗi trong phạm vi kiểm; ảnh `14` và `25` là ca hợp lệ `child_seat + person child` cùng ghế; riêng **ảnh `36` (`child_seat ann=237` ở S3)** có hình trẻ ngồi trong ghế trẻ em nhưng **thiếu box `person` (`age=child`)** — được ghi nhận là `ung_vien_loi_lot` cần bổ sung sau duyệt. Ảnh: `ket-qua/issue/xem_oms_36.png`.
- **Kiểm chéo & chốt lô:** Nguyễn Tuấn Hưng đã đối chiếu lại số liệu nguồn khớp 55/55 issue (gồm 12/12 OMS) tại `ket-qua/bien_ban_kiem_cheo.md` và `ket-qua/kiem_cheo.csv`. Nguyễn Hải Đăng chốt **HOLD** tại `ket-qua/quyet_dinh_lo.md` và tổng hợp Ô 4 tại `report/team/group_report.md`. Dữ liệu đầu vào `lo/` và `luyen/` được giữ nguyên để tái tạo kiểm tra.
- **Phần tự chấm & việc trước Day 24:** đã hoàn thiện Ô 5 cá nhân giữ riêng tại `local/` (nộp riêng qua LMS, không đưa lên fork public) và bổ sung minh chứng các buổi trước nếu Coach yêu cầu; trên bản dữ liệu được duyệt sau khi gỡ HOLD, phối hợp sửa 12 issue OMS và xác nhận/gán `person child` cho ảnh 36 (`ann=237`) rồi chạy lại QC.

## Điều rút ra

- **Cờ cần kiểm tay — phân biệt "cờ đúng nhưng sửa khác chỗ" (`I-050`, `I-051`):** Cả hai ca đều bị script báo `thieu_mat_na` do điều kiện `belt=fastened` mà ghế gắn trên `person` chưa có mặt nạ `diagonal`. Nếu sửa máy móc bằng cách vẽ thêm mặt nạ sẽ làm sai dữ liệu thật: ở `I-050`, ngực bị che không đủ căn cứ nên phải sửa `belt=unknown`; ở `I-051`, dây S3 đã có sẵn và nguyên nhân gốc là gán nhầm `seat=S4` theo đầu thay vì theo hông. Điều này khẳng định nguyên tắc: mỗi dòng report chỉ là câu hỏi để người kiểm mở ảnh rồi mới quyết định vị trí cần sửa.
- **Lỗi có thể bỏ lọt — thiếu quy tắc OMS nâng cao (`OMS 36` và `CAB-L01`):** Bộ kiểm bắt buộc TODO-6/7 chỉ kiểm tra mặt nạ và pose dựa trên các box `person` đã tồn tại, chưa có quy tắc nâng cao phát hiện `child_seat` có hình trẻ nhưng thiếu nhãn `person`, gán `seat` theo đầu thay vì hông, hay `belt=fastened` khi hai vai bị che. Trên `CAB-L01`, script bỏ lọt 3 lỗi điểm cộng OMS (`CAB-L01-014`, `026`, `028`), và chính dạng lỗi thiếu nhãn trẻ đã tái hiện ở ảnh `36` trên `CAB-B01` (chỉ phát hiện được nhờ mở mẫu ngoài cờ). Trong bản cải tiến sau, cần cài đặt thêm `tuychon_oms_nang_cao` và tiếp tục duy trì tỷ lệ lấy mẫu ngoài cờ kết hợp rà lại quy ước camera trần (`so_do_ghe.json` của từng lô đặt S1/S3 bên phải ảnh, khác bố cục Day 22).
- **Cờ nhầm và giới hạn cần công bố thẳng:** Trên `CAB-L01`, phần OMS còn 2 cờ `thieu_mat_na` không khớp đáp án bắt buộc (`image_id=3 ann=19` và `image_id=13 ann=73`), vì đáp án xếp hai ca đó vào lỗi nâng cao (`seat_theo_dau` và `belt_doan`). Với `lo/CAB-B01`, do không có đáp án công khai nên không thể khẳng định recall thực tế của lô chấm; các lỗi OMS trong `issue_list.csv` là đề xuất sửa cho bản dữ liệu được duyệt, giữ nguyên dữ liệu gốc trong repo.
