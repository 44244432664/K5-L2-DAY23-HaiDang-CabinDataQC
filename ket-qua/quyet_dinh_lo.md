# Quyết định kỹ thuật — HOLD lô CAB-B01

- Nhóm: HaiDang — K5-L2.
- Ngày: 09/12/2026, Asia/Saigon.
- Reviewer xác nhận quyết định: Nguyễn Hải Đăng — 2A202603190.
- Kiểm chéo: Nguyễn Tuấn Hưng — 2A202603199; công cụ và hỗ trợ AI được khai báo trong hồ sơ.
- Xác nhận: người dùng xác nhận Hải Đăng đồng ý HOLD ngày 09/12/2026, lưu trong `report/team/xac_nhan_nhom.json`. Phạm vi là quyết định QC bài lab; chưa sửa/xóa dữ liệu nguồn.

## Quyết định

**HOLD: tạm giữ CAB-B01, chưa đủ điều kiện bàn giao hoặc đưa vào sử dụng theo phạm vi dự kiến.** Cần xử lý hồ sơ, chia tập và rework nhãn trước khi đánh giá lại việc Release.

Nguyễn Hải Đăng xác nhận giữ nguyên HOLD: phạm vi lab ngày 09/12/2026 là QC tự động và báo cáo kết quả. Các hướng sửa và điều kiện đánh giá lại dưới đây là khuyến nghị cho giai đoạn sau; chưa triển khai khắc phục trong lab hôm nay.

Quyết định dựa trên report tái tạo được, 55 issue có bằng chứng và lượt đối chiếu số liệu thứ hai khớp 55/55. Precision 86,7% và recall 100% chỉ đo trên CAB-L01, không phải chứng nhận chất lượng CAB-B01.

## Căn cứ giữ lô

| Vấn đề | Căn cứ | Khuyến nghị sau QC | Phụ trách nếu triển khai |
| --- | --- | --- | --- |
| Thiếu/sai phiếu hoặc phiếu không hợp lệ | I-008 đến I-024; C021 đã rút, C045 do nhân viên tick, C026 thiếu tick | Giữ các mục bị ảnh hưởng; xử lý hồ sơ và phạm vi sử dụng theo quy trình | Thái |
| Thông tin định danh trong metadata | I-001, I-002 | Giả danh hóa tên và loại tọa độ khỏi bản bàn giao được duyệt | Thái |
| Synthetic nằm trong test, người xuất hiện ở cả train/test | I-025 đến I-028 | Chia lại tập theo người; chỉ dữ liệu thật trong test | Thái, Hải Đăng |
| Độ phủ thiếu | I-029 đến I-031 | Bổ sung lần lượt 3, 10, 2 clip thật cho ba ô khẩu trang còn thiếu | Hải Đăng điều phối |
| Sự kiện, nhãn mắt và điểm mặt bất nhất | Các issue DMS; I-041, I-042 | Sửa đúng nhãn hoặc điểm theo ảnh gốc; rà ranh giới sự kiện | Quân |
| Mặt nạ, pose và thuộc tính OMS sai | Toàn bộ 12 issue OMS cao | Sửa đúng vị trí; không tạo mặt nạ giả để bù thuộc tính sai | Linh |
| Thiếu nhãn trẻ ngoài cờ, Hải Đăng đã xác nhận ngày 09/12/2026 | OMS 36, child_seat ann=237 | Bổ sung annotation person với age=child cho trẻ trong ghế trẻ em | Linh, Hưng |

## Khuyến nghị điều kiện đánh giá lại HOLD trong tương lai

1. Hồ sơ các mục được sử dụng có căn cứ đồng ý hợp lệ; các mục đã rút được xử lý và truy vết đúng quy trình.
2. Không còn người giao giữa train/test và không còn synthetic trong test.
3. Độ phủ đạt mục tiêu, hoặc có chấp thuận thay đổi phạm vi được ghi lại rõ ràng.
4. Đã sửa các lỗi nhãn được xác nhận và kiểm lại đầy đủ OMS mức cao, ranh giới DMS cùng các ca EAR đặc biệt.
5. Chạy QC trên bản dữ liệu đã được phép sửa, lưu report mới và đối chiếu issue trước/sau.
6. Hưng kiểm chéo lại bản sau khắc phục; Hải Đăng xác nhận quyết định bàn giao mới dựa trên kết quả đó.

Các hành động trên là kế hoạch xử lý; không khẳng định đã thực hiện. Dữ liệu lab trong repo được giữ nguyên để Coach chạy lại. Việc commit, push và nộp LMS chưa thực hiện; người dùng yêu cầu tuyệt đối không commit/push trong phiên này.
