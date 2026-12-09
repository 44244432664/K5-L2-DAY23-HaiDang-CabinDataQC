# Nhóm Day 23 · Cabin Data QC

## Thông tin nhóm

- Tên nhóm: HaiDang
- Level và ca: K5-L2, ca sáng (Section 6)
- Lô chấm: `lo/CAB-B01` · lô luyện: `luyen/CAB-L01`
- URL fork public: https://github.com/44244432664/K5-L2-DAY23-NguyenHaiDang-2A202603190-Cabin-Data-QC

## Thành viên

| MSSV | Họ và tên | Phần việc (Day 23) | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603171 | Đặng Minh Quân | DMS QC + setup script. Hoàn thành TODO-3 (sự kiện ↔ frame), TODO-4 (EAR theo clip), TODO-5 (điểm mặt Bài 3) trong `src/kiem_cabin.py`; mở video xác nhận cờ DMS bằng `src/xem.py`; ghi issue DMS. | D — Nguyễn Tuấn Hưng |
| 2A202603050 | Cao Quang Linh | OMS QC. Hoàn thành TODO-6 (mặt nạ dây, phủ tay, mặt nạ trùng) và TODO-7 (pose: thiếu điểm, occluded+outside, thiếu scope, đảo trái/phải); đối chiếu box person/child_seat/item và seatbelt; xác nhận toàn bộ cờ OMS mức `cao`. | D — Nguyễn Tuấn Hưng |
| 2A202603190 | Nguyễn Hải Đăng | Trưởng nhóm / Reviewer. Chọn quy tắc QC, theo dõi precision/recall lô luyện, đối chiếu hai bản kiểm, tổng hợp Ô 4 và quyết định lô (Release / Hold / Rework); soát danh sách, báo cáo và tag trước khi nộp. | — |
| 2A202603166 | Đặng Quốc Thái | Hồ sơ QC. Hoàn thành TODO-1 (thiếu phiếu, phiếu không tồn tại / sai người / không hợp lệ) và TODO-2 (synthetic trong test, một người nhiều tập, ô phủ thiếu); kiểm `manifest.csv`, `nguoi_tham_gia.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `kich_ban.csv`, `muc_tieu.json`. | D — Nguyễn Tuấn Hưng |
| 2A202603199 | Nguyễn Tuấn Hưng | Kiểm chéo độc lập lần hai. Rà lại cờ hồ sơ (C), DMS (A), OMS (B); đối chiếu với bản đầu rồi bàn giao cho reviewer E chốt vào `ket-qua/`. | E — Nguyễn Hải Đăng |

## Phân công theo phần QC

- **Hồ sơ (`phan=hoso`):** C — mã `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`, `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`. Đối tượng là tên file / consent_id / person_id / `ma_tran`; vị trí là tên cột.
- **DMS (`phan=dms`):** A — mã `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan`, `ear_vs_nhan`, `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`. Đối tượng là mã clip; vị trí là frame hoặc đoạn `start-end`.
- **OMS (`phan=oms`):** B — mã `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung`, `belt_khong_can_cu`, `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`. Đối tượng là `image_id`; vị trí là `ann=<id>`.
- **Kiểm chéo:** D rà lại cờ của A/B/C; reviewer E đối chiếu hai bản và chốt issue.

## Việc nhóm theo hồ sơ nộp

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Đặng Minh Quân (A) | venv + `requirements.txt` cài xong; `src/kiem_cabin.py` chạy trên `luyen/CAB-L01`, `src/cham_report.py` cho precision/recall; ba lệnh `xem.py` tạo ảnh PNG |
| Hoàn thành TODO-1…TODO-7 | Quân (DMS 3/4/5), Linh (OMS 6/7), Thái (hồ sơ 1/2) | Code trong `src/kiem_cabin.py`; luyện đạt recall ≥80%, precision ≥70% trước khi chạy lô chấm |
| Đối chiếu cờ và lập issue list | Linh (OMS), Thái (hồ sơ), Quân (DMS); Hưng kiểm chéo | `ket-qua/issue_list.csv` ít nhất 20 cờ đủ 4 trường; ảnh cắt / tọa độ cho OMS-DMS, tên bảng + khóa dòng + cột cho hồ sơ; gồm toàn bộ cờ OMS mức `cao` |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Hải Đăng (E) | `report/team/group_report.md`: số mục quét, số cờ, precision/recall ước lượng, rủi ro còn lọt, quyết định kèm mã issue |
| Quy tắc nhờ AI (prompt_ai) | Cả nhóm, Quân tổng hợp | `ket-qua/prompt_ai.md`: prompt đủ 4 phần, 5 ca sai + 5 ca đúng và kết quả thử |
| Soát fork và hồ sơ nộp | Hải Đăng (E), Tuấn Hưng (D) | `TEAM.md` đủ MSSV; báo cáo cá nhân từng MSSV trong `report/team/`; `ket-qua/report_CAB-B01.csv` tái tạo được từ script trên fork; fork public đã push |

Giữ các cột của bảng để lệnh tự kiểm đối chiếu MSSV. Mỗi thành viên nộp một báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` và nộp riêng Ô 5 (`local/tu_cham_<MSSV>.csv`) cho Coach qua LMS. Trưởng nhóm kiểm danh sách thành viên, báo cáo và tag trước khi nộp.
