# Báo cáo cá nhân Day 23 · Cabin Data QC

- MSSV: 2A202603171
- Họ và tên: Đặng Minh Quân
- Tên nhóm: HaiDang — K5-L2, ca sáng

## Phần việc và bằng chứng

Theo phân công trong `TEAM.md`, mình phụ trách **DMS QC** và **setup script**, đồng thời tổng hợp phần quy tắc nhờ AI cho quy tắc kiểm phiếu (TODO-1). Kiểm chéo bởi Nguyễn Tuấn Hưng (2A202603199); reviewer Nguyễn Hải Đăng (2A202603190) chốt quyết định lô.

### 1. Setup và chạy checker

- Tạo môi trường và cài `requirements.txt`; chạy `src/kiem_cabin.py` trên lô luyện `luyen/CAB-L01`, rồi đối chiếu bằng `src/cham_report.py`.
- Kết quả lô luyện bản hoàn thiện: 40 cờ, **precision 86,7%**, **recall 100%** (26/26), điểm script bắt buộc 40/40. Bằng chứng: `ket-qua/cham_CAB-L01.txt`, `ket-qua/validation.json`.
- Chạy tiếp trên lô chấm `lo/CAB-B01`: report tái tạo khớp đủ 7 cột. CAB-B01 có 55 cờ = 26 hồ sơ + 17 DMS + 12 OMS (12/12 OMS mức cao được bao phủ). Bằng chứng: `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`.

### 2. DMS QC — TODO-3, TODO-4, TODO-5

Mình phụ trách 17 issue DMS trên CAB-B01: I-003, I-004, I-032, I-033, I-034, I-035, I-036, I-037, I-038, I-039, I-040, I-041, I-042, I-043, I-044, I-045, I-046.

| Nhóm quy tắc | Mã | Số issue |
| --- | --- | --- |
| Sự kiện ↔ nhãn frame | `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan` | 4 + 3 + 1 + 1 |
| Sự kiện cơ bản | `end_nho_hon_start`, `su_kien_qua_ngan` | 1 + 1 |
| EAR theo clip | `ear_vs_nhan` | 2 |
| Điểm mặt Bài 3 | `dao_trai_phai`, `trung_point_id`, `occ_va_out`, `thieu_skeleton` | 1 + 1 + 1 + 1 |

Ca tiêu biểu đã mở ảnh/video xác nhận bằng `src/xem.py`:

- **I-003 / I-034 (cab_1002, 120–269):** cùng sự kiện `phone` bị đảo start/end; 150 frame trong đoạn đều `gaze=phone`. Sửa mốc start/end, không thêm sự kiện trùng. Ảnh: `ket-qua/issue/xem_cab_1002_f194.png`.
- **I-041 (cab_1003, 154–171):** ảnh gốc frame 162 mắt vẫn **mở**, EAR thấp do điểm mắt lệch; giữ nhãn `open`, sửa lại điểm mắt chứ không đổi nhãn cho khớp EAR. Ảnh: `ket-qua/issue/xem_cab_1003_f162.png`.
- **I-042 (cab_1004, 92–109):** ảnh gốc frame 100 mắt **nhắm thật**; sửa nhãn mắt, không kéo điểm để khớp nhãn sai. Ảnh: `ket-qua/issue/xem_cab_1004_f100.png`.
- Các issue còn lại dùng mã clip + đoạn frame (`start-end`, tính cả hai đầu) làm vị trí, theo `docs/ma-quy-tac.md`.

### 3. Quy tắc nhờ AI (TODO-1)

- Mình tổng hợp `ket-qua/prompt_ai.md` cho quy tắc kiểm phiếu đồng ý: đặc tả dữ liệu vào, quy tắc guideline, kết quả ra (7 cột report) và ràng buộc thư viện chuẩn, không đọc ảnh/video.
- Chạy thử 5 ca sai + 5 ca đúng, tất cả đạt: 5 sai ra đủ 5 cờ đúng mã (`thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` × 2), 5 đúng ra 0 cờ. Bằng chứng: `ket-qua/ai_test_results.csv`, tests trong `tests/`.
- Điều chỉnh sau triển khai: bỏ checker thiếu phiếu cơ bản khỏi `main()` để tránh cờ nhầm synthetic; nhận cả `synth` và `synthetic`; xử lý UTF-8 cho output tiếng Việt trên Windows. Không sửa quy tắc bắt buộc chỉ để làm mất cờ chưa khớp đáp án.

### 4. Kiểm chéo và quyết định lô

- Tuấn Hưng kiểm chéo lại toàn bộ issue DMS từ dữ liệu nguồn; biên bản đối chiếu khớp 55/55 issue. Bằng chứng: `ket-qua/bien_ban_kiem_cheo.md`, `ket-qua/kiem_cheo.csv`.
- Reviewer Hải Đăng chốt **HOLD** cho CAB-B01; căn cứ và điều kiện gỡ HOLD trong `ket-qua/quyet_dinh_lo.md`. Xác nhận nhóm lưu ở `report/team/xac_nhan_nhom.json` ngày 09/12/2026.
- Mọi sửa nhãn/hồ sơ trong issue là đề xuất cho bản dữ liệu được duyệt; dữ liệu đầu vào lab được giữ nguyên để Coach chạy lại. Phần commit/push và nộp LMS chưa thực hiện trong phiên này.

## Điều rút ra

- **Cờ cần kiểm tay — EAR theo từng người:** người đeo kính có EAR lúc mở thấp hơn một người khác, nên một ngưỡng chung sẽ cờ nhầm cả clip. Ở I-041, mắt mở thật nhưng điểm mắt lệch kéo EAR xuống thấp; mình mở ảnh gốc xác nhận trước, rồi sửa điểm chứ không đổi nhãn. Bài học: report là câu hỏi, phải xem dữ liệu/ảnh gốc rồi mới quyết, đừng xoá hay sửa hàng loạt theo cờ.
- **Lỗi có thể bỏ lọt:** trên lô luyện còn 2 lỗi DMS script chưa bắt — điểm mặt nhảy >10% bề rộng mặt trong 1 frame (`cab_9001` 150) và điểm 12 nằm ngoài hộp mặt (`cab_9004` 260). Ở bản sau cần bổ sung quy tắc `diem_ngoai_hop`, `nhay_diem` (nhóm điểm cộng) cho phần Bài 3.
- **Cờ nhầm đã công bố:** lô luyện còn 2 cờ DMS grader không ghép được (`frame_thieu_su_kien` 1, `su_kien_vs_frame` 1); được công bố thẳng trong Ô 4 thay vì ẩn đi. Precision/recall 86,7% / 100% chỉ đo trên CAB-L01, không chứng nhận chất lượng của CAB-B01.
