# Báo cáo cá nhân Day 23 · Cabin Data QC

- MSSV: 2A202603166
- Họ và tên: Đặng Quốc Thái
- Tên nhóm: HaiDang — K5-L2, ca sáng

## Phần việc và bằng chứng

Theo phân công trong `TEAM.md`, tôi phụ trách **Hồ sơ QC** (`phan=hoso`): hoàn thành TODO-1 và TODO-2 trong `src/kiem_cabin.py`, kiểm tra tính hợp lệ của phiếu đồng ý, chia tập, rò rỉ người và độ phủ phụ kiện/ánh sáng. Kết quả được Nguyễn Tuấn Hưng (2A202603199) kiểm chéo, sau đó Nguyễn Hải Đăng (2A202603190) chốt quyết định lô.

### 1. TODO-1 — kiểm phiếu đồng ý

Trong `todo1_hoso_phieu(L)`, tôi kiểm từng dòng `manifest.csv` có `source=real`:

- thiếu `consent_id` được báo `thieu_phieu`;
- `consent_id` không có trong `phieu_dong_y.csv` được báo `phieu_khong_ton_tai`;
- phiếu gắn sai người được báo `phieu_sai_nguoi`;
- phiếu có ô tick thiếu/sai, người tick không phải người tham gia hoặc đã rút được báo `phieu_khong_hop_le`.

Quy tắc yêu cầu đủ 6 ô `muc_dich`, `du_lieu`, `thoi_han`, `rut_lai`, `lien_he`, `don_vi`, người tick phải là `nguoi_tham_gia`, và trạng thái không được `da_rut`.

Trên `lo/CAB-B01`, phần phiếu tạo 17 issue hồ sơ tính từ I-008 đến I-024, gồm:

| Nhóm vấn đề | Số issue | Ví dụ |
| --- | ---: | --- |
| Thiếu phiếu / consent | 2 | I-008, I-022 |
| Phiếu rút đồng ý C021 | 5 | I-009, I-010, I-014, I-016, I-023 |
| Người tick là nhân viên C045 | 4 | I-011, I-013, I-018, I-020 |
| Phiếu sai người C001 cho P002 | 1 | I-012 |
| Mục rút lại C026 không tick | 5 | I-015, I-017, I-019, I-021, I-024 |

Ngoài 17 issue phiếu còn có hai issue nhận diện cơ bản I-001 (tên file chưa giả danh) và I-002 (tọa độ GPS trong metadata), bốn issue chia tập I-025–I-028 và ba issue độ phủ I-029–I-031: tổng cộng 26 issue hồ sơ.

### 2. TODO-2 — chia tập và ma trận độ phủ

Trong `todo2_hoso_chia_tap_ma_tran(L)`, tôi xử lý hai phần:

- Synthetic không được nằm trong tập test (`synth_trong_test`);
- một `person_id` không được xuất hiện đồng thời ở train và test (`ro_ri_nguoi`);
- tính số clip thật theo cặp `(phu_kien, light)`; ô nào dưới mục tiêu 10 clip của `muc_tieu.json` được báo `o_thieu`.

Kết quả CAB-B01:

| Vấn đề | Kết quả | Bằng chứng |
| --- | --- | --- |
| Synthetic trong test | 3 file: `syn_0001.png`–`syn_0003.png` | I-025–I-027 |
| Rò rỉ người | `P002` vừa có clip train vừa có clip test | I-028 |
| Ô `khau_trang × dem_ir` | 7/10 clip thật | I-029 |
| Ô `khau_trang × nang_gat` | 0/10 clip thật | I-030 |
| Ô `khau_trang × ham` | 8/10 clip thật | I-031 |

Tất cả cờ hồ sơ đều dẫn đến đúng khóa dòng/cột trong `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv` hoặc `muc_tieu.json`, và được ghi chi tiết trong `ket-qua/issue_list.csv`.

### 3. Quy tắc nhờ AI và kiểm thử

- Nhóm sử dụng AI (Codex) hỗ trợ triển khai code, kiểm thử và chuẩn bị tài liệu. Đặc tả TODO-1 trong `ket-qua/prompt_ai.md` do Quân tổng hợp từ yêu cầu triển khai, gồm dữ liệu vào, quy tắc, kết quả bắt buộc và ràng buộc không đọc ảnh/video.
- Quy tắc đã được thử bằng 5 ca sai và 5 ca đúng trên phiếu đồng ý. Kiểm thử sinh đủ 5 cờ đúng mã cho 5 ca sai, gồm `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi` và `phieu_khong_hop_le`; 5 ca hợp lệ tạo 0 cờ.
- Chạy lại toàn bộ unit tests trong `tests/test_qc.py` và `tests/test_rules.py`: 19/19 test qua.
- Report `CAB-B01` tái tạo khớp đủ 7 cột; kết quả chung của lô có 55 cờ, trong đó phần hồ sơ có 26 cờ.

Bằng chứng kiểm thử nằm tại `ket-qua/ai_test_results.csv`, `ket-qua/report_CAB-B01.csv` và kết quả chạy test hiện có trong repo.

### 4. Kiểm chéo và quyết định lô

- Tôi tự rà đủ 26 issue hồ sơ trên CAB-B01, gồm nhận diện, phiếu, chia tập và độ phủ.
- Nguyễn Tuấn Hưng (2A202603199) đã kiểm chéo lại điều kiện số liệu của toàn bộ 55 issue; kết quả khớp 55/55 tại `ket-qua/kiem_cheo.csv` và `ket-qua/bien_ban_kiem_cheo.md`.
- Nguyễn Hải Đăng (2A202603190) giữ trạng thái **HOLD** cho CAB-B01 tại `ket-qua/quyet_dinh_lo.md`. Lab hôm nay chỉ thực hiện QC tự động và báo cáo; các hướng sửa được ghi là khuyến nghị sau QC trong `report/team/group_report.md`.
- Trạng thái xác nhận cá nhân và phạm vi của nhóm được lưu trong `report/team/xac_nhan_nhom.json` ngày 09/12/2026.
- Dữ liệu đầu vào `lo/CAB-B01/hoso/` được giữ nguyên để có thể tái tạo và xử lý trên bản dữ liệu được duyệt.
- Reviewer cũng xác nhận mẫu ngoài cờ OMS ảnh 36 thiếu annotation `person` với `age=child` cho trẻ trong `child_seat ann=237`; đề xuất bổ sung sau QC, chưa sửa nhãn trong lab.

## Điều rút ra

- **Cờ cần kiểm tay — hồ sơ là điều kiện sử dụng, không chỉ là lỗi dữ liệu:** phiếu C021 đã rút đồng ý nên các clip liên quan cần được xử lý theo quy trình rút đồng ý trước khi sử dụng. Phiếu C045 do nhân viên tick không thỏa điều kiện người tham gia tự nguyện tick. Phiếu C026 có `rut_lai=0` dù quy tắc yêu cầu đủ điều khoản tự nguyện. Khuyến nghị xử lý hồ sơ và phạm vi sử dụng theo quy trình sau QC, không chỉ xóa dòng report.
- **Lỗi có thể bỏ lọt:** script đã cờ synthetic trong test, rò rỉ `P002` và ba ô độ phủ thiếu, nhưng không bảo đảm phát hiện mọi trường hợp khác. Riêng ô `khau_trang × nang_gat` có 0/10 clip thật; khuyến nghị bổ sung dữ liệu thật sau QC thay vì đưa synthetic vào test.
- **Giới hạn đánh giá:** CAB-B01 không có đáp án công khai. Vì vậy 26 cờ hồ sơ được coi là kết quả quy tắc cần rà duyệt, không được diễn giải thành precision/recall thực của toàn bộ lô chấm.
