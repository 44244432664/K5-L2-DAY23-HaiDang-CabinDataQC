# Báo cáo cá nhân · Day 23

- MSSV: 2A202603190
- Họ và tên: Nguyễn Hải Đăng
- Tên nhóm: HaiDang — K5-L2, ca sáng
- Lô luyện: CAB-L01 · Lô chấm: CAB-B01
- Ngày lập: 09/12/2026

## Phần việc và bằng chứng

Phụ trách **trưởng nhóm / reviewer** (theo phân công trong [TEAM.md](../../TEAM.md)): đối chiếu kết quả QC, theo dõi precision/recall lô luyện, tổng hợp Ô 4 và chốt quyết định lô. Quân phụ trách DMS và tích hợp script, Linh phụ trách OMS, Thái phụ trách hồ sơ; Hưng kiểm chéo lần hai rồi bàn giao để tổng hợp. Báo cáo này sử dụng code, số liệu và bằng chứng đã lưu trong repo; các kết luận xem ảnh được dẫn từ issue và biên bản của người phụ trách.

### 1. Đối chiếu phạm vi script và kết quả lô luyện

Tổng hợp phạm vi kiểm bắt buộc trong [src/kiem_cabin.py](../../src/kiem_cabin.py), đối chiếu quy ước ở [src/cabin_chuan.py](../../src/cabin_chuan.py) và [bảng mã QC](../../docs/ma-quy-tac.md):

- **Hồ sơ, TODO-1/2:** phiếu đúng người và đủ điều kiện; miễn yêu cầu phiếu cho nguồn synthetic; kiểm synthetic trong test, giao người giữa train/test và các ô độ phủ thiếu.
- **DMS, TODO-3/4/5:** đối chiếu hai chiều sự kiện với nhãn frame, giá trị nhãn và sự kiện chồng; EAR theo từng clip/mắt; cấu trúc 50 điểm và trái/phải theo ảnh. EAR thấp chỉ tạo yêu cầu xem lại, không tự quyết định đổi nhãn mắt.
- **OMS, TODO-6/7:** mặt nạ dây chéo thiếu, phủ tay hoặc trùng; thiếu pose, trạng thái điểm mâu thuẫn, thiếu scope và đảo vai/hông. Không coi `can_review=true` của trẻ hoặc `child_seat + person child` cùng ghế là lỗi.

Kết quả trước/sau trong [grader bản gốc](../../ket-qua/cham_CAB-L01_baseline.txt) và [grader bản hoàn thiện](../../ket-qua/cham_CAB-L01.txt):

| Chỉ số CAB-L01 | Bản gốc | Bản hoàn thiện |
| --- | ---: | ---: |
| Số cờ | 30 | 40 |
| Lỗi bắt buộc trúng riêng biệt | 8/26 | 26/26 |
| Precision bắt buộc | 26,7% | 86,7% |
| Recall bắt buộc | 30,8% | 100% |
| Điểm script bắt buộc trên lô luyện | 0/40 | 40/40 |

Bản hoàn thiện vượt mục tiêu luyện recall ≥80%, precision ≥70%. Trong 40 cờ có 26 cờ trúng riêng biệt, 10 cờ trùng và 4 cờ không khớp đáp án; precision được tính là `26/(26+4)`, theo cách ghép của grader. Bốn cờ chưa khớp gồm 2 `thieu_mat_na`, 1 `frame_thieu_su_kien` và 1 `su_kien_vs_frame`. Các hàm tùy chọn còn `pass`, và lô luyện chưa bắt được 5 lỗi điểm cộng. Tôi giữ các giới hạn này trong đánh giá, không suy điểm lô chấm từ điểm luyện.

### 2. Đối chiếu report, issue và lượt kiểm chéo

Report của cả CAB-L01 và CAB-B01 đã được chạy lại vào tệp tạm khi soạn báo cáo này, khớp đủ 7 cột với CSV hiện có. Số liệu CAB-B01 dưới đây lấy trực tiếp từ [report_CAB-B01.csv](../../ket-qua/report_CAB-B01.csv) và dữ liệu nguồn:

| Phần | Phạm vi quét | Tổng cờ | Mức cao | Mức trung bình |
| --- | --- | ---: | ---: | ---: |
| Hồ sơ | 354 dòng manifest và các bảng liên quan | 26 | 23 | 3 |
| DMS | 8 clip / 2.880 frame | 17 | 17 | 0 |
| OMS | 40 ảnh / 264 annotation | 12 | 12 | 0 |
| Tổng | | 55 | 52 | 3 |

Đối chiếu [issue_list.csv](../../ket-qua/issue_list.csv) với [kiem_cheo.csv](../../ket-qua/kiem_cheo.csv) và [biên bản kiểm chéo](../../ket-qua/bien_ban_kiem_cheo.md): có 55 issue, điều kiện số liệu khớp 55/55, bao phủ đủ 12/12 cờ OMS mức cao và vượt yêu cầu tối thiểu 20 cờ. Mỗi issue có vị trí, bằng chứng, điều khoản, quyết định, việc cần làm và người xử lý.

Phạm vi xác nhận gồm đọc bảng hồ sơ và xem bằng chứng DMS/OMS theo từng ca; không diễn giải thành đã xem 55 ảnh/video hoặc toàn bộ video theo thời gian thực. Công cụ kiểm chéo đọc nguồn độc lập với hàm checker nhưng chỉ đối chiếu các issue đã có, chưa phải bộ phát hiện mọi lỗi. Hai cờ I-003/I-034 cùng liên quan sự kiện `phone` bị đảo mốc, nên 55 issue không đồng nghĩa 55 nguyên nhân độc lập hay precision 100%.

Khi tổng hợp, dùng số đếm trực tiếp từ CSV: hồ sơ có **23 cờ cao**, DMS có **17 cờ cao**. Bảng Ô 4 ở [group_report.md](group_report.md) đã được đồng bộ; phần mô tả kiểm tay phân biệt kiểm bảng hồ sơ với xem bằng chứng DMS/OMS.

### 3. Căn cứ giữ HOLD và khuyến nghị sau QC

Giữ quyết định **HOLD CAB-B01** theo [quyet_dinh_lo.md](../../ket-qua/quyet_dinh_lo.md). Hồ sơ [xác nhận nhóm](xac_nhan_nhom.json) ghi nhận Hải Đăng đồng ý HOLD ngày 09/12/2026. Theo xác nhận bổ sung của reviewer, lab hôm nay chỉ thực hiện QC tự động và báo cáo; các chỉnh sửa dưới đây là **khuyến nghị**, chưa triển khai lên dữ liệu lab.

| Vấn đề | Bằng chứng / issue | Khuyến nghị và phụ trách nếu triển khai sau QC |
| --- | --- | --- |
| Định danh, phiếu thiếu hoặc không hợp lệ | I-001/I-002, I-008–I-024; C021 đã rút, C045 do nhân viên tick, C026 thiếu tick `rut_lai` | Thái xử lý hồ sơ và phạm vi sử dụng, giả danh hóa metadata trong bản được duyệt |
| Chia tập chưa đạt | I-025–I-028: 3 dòng synthetic ở test, P002 ở cả train/test | Thái phối hợp tôi rà lại chia tập theo người và loại synthetic khỏi test |
| Độ phủ thiếu | I-029–I-031: khẩu trang × `dem_ir` 7/10, `nang_gat` 0/10, `ham` 8/10 | Tôi điều phối bổ sung tương ứng 3, 10, 2 clip thật hoặc xin chấp thuận điều chỉnh phạm vi |
| Bất nhất DMS, OMS | Các issue DMS và đủ 12 issue OMS cao | Quân/Linh sửa đúng nhãn, điểm, thuộc tính hoặc mặt nạ sau duyệt; Hưng kiểm chéo lại |
| Thiếu nhãn trẻ ngoài cờ | OMS 36, `child_seat ann=237`; Nguyễn Hải Đăng đã xác nhận | Linh bổ sung annotation `person` với `age=child` cho trẻ; Hưng kiểm chéo trên bản được phép sửa |

Nếu triển khai khắc phục trong tương lai, khuyến nghị chỉ xem xét Release sau khi hồ sơ sử dụng hợp lệ, chia tập và độ phủ đạt yêu cầu, các lỗi đã khắc phục và QC chạy lại có đối chiếu trước/sau. Kết luận của lab hôm nay vẫn là HOLD; không chuyển sang sửa nhãn, thu bổ sung dữ liệu hoặc gỡ HOLD trong phạm vi bài này.

### 4. Sử dụng AI và phạm vi hồ sơ cá nhân

**Có sử dụng AI (Codex) hỗ trợ.** Theo [prompt_ai.md](../../ket-qua/prompt_ai.md), nhóm dùng AI hỗ trợ triển khai code, kiểm thử và chuẩn bị tài liệu; quy tắc phải dựa trên guideline. Quy tắc phiếu TODO-1 có đặc tả bốn phần và [10 ca đối chứng](../../ket-qua/ai_test_results.csv): 5 ca sai tạo đủ 5 cờ đúng mã, 5 ca đúng tạo 0 cờ. Hồ sơ [tests.txt](../../ket-qua/tests.txt) ghi 19 unit tests qua; đó là kết quả kiểm thử đã lưu trong repo.

Trong lần lập báo cáo cá nhân này, Codex hỗ trợ đọc và tóm tắt tài liệu và code, đối chiếu thống kê, tái tạo report trong thư mục tạm, soạn nội dung theo yêu cầu và kiểm tra liên kết. Việc hỗ trợ soạn báo cáo không thay thế xác nhận của người phụ trách hay tạo thêm một lượt kiểm tay ảnh/video. Phạm vi dữ liệu cho AI theo quy định là schema, code và dữ liệu lab đã giả danh hóa; không cung cấp ảnh mặt/video, khóa API hoặc dữ liệu cá nhân thực ngoài lab.

## Điều rút ra

**Cờ giống nhau có thể cần sửa khác chỗ.** Theo bằng chứng của Quân và biên bản Hưng, I-041 (`cab_1003`, frame mẫu 162) có mắt mở nhưng điểm mắt làm EAR thấp: giữ `eye=open`, sửa điểm. I-042 (`cab_1004`, frame mẫu 100) có mắt nhắm thật: sửa nhãn mắt, giữ điểm nếu đúng ảnh. Với OMS, I-050 (ảnh 33, `ann=219`) cần xem lại `belt=unknown` do ngực che; I-051 (ảnh 38, `ann=246`) cần sửa ghế về S3 theo hông vì dây S3 đã có. Reviewer phải kiểm căn cứ và hướng sửa, tránh ép nhãn hoặc vẽ thêm mask chỉ để cờ biến mất.

**Kiểm ngoài cờ là cần thiết, nhưng mẫu nhỏ không đại diện toàn lô.** [kiem_ngoai_co.csv](../../ket-qua/kiem_ngoai_co.csv) ghi 5 ảnh OMS chọn chủ đích: 1, 5, 14, 25, 36. Tôi xác nhận ảnh 36 thiếu annotation `person` với `age=child` cho trẻ trong `child_seat ann=237`; bổ sung nhãn này được ghi thành khuyến nghị sau QC. Kết quả 1/5 chỉ mô tả mẫu này, không phải tỷ lệ lỗi lọt 20% của CAB-B01. Không có đáp án công khai nên tôi không công bố precision/recall thực của lô chấm. Hồ sơ lab ghi nhận kết quả kiểm, giữ HOLD và bàn giao các khuyến nghị; chưa áp dụng chỉnh sửa lên đầu vào.
