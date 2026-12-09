# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hải Đăng — 2A202603190. Ngày: 09/12/2026. Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng | 26 | 0 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 17 | 0 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 12 | 12 |

## 2. Người xem gì
- Đã mở ảnh/video: 55 cờ (cách chọn: tất cả cờ OMS mức cao + mẫu các phần còn lại; tổng 55 cờ).
- Trong số đã mở: chưa có đáp án công khai CAB-B01 nên không thể khẳng định số lỗi thật, số hợp lệ và precision ước lượng = chưa xác định.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): 5 ảnh, thấy 1 ứng viên lỗi -> ước lượng lỗi lọt ≈ 20%; đây chỉ là mẫu nhỏ, không suy recall toàn lô.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: nhãn thiếu hẳn, box lỏng hoặc thiếu box; ví dụ ảnh OMS 36 có trẻ trong child_seat nhưng chưa có person child.
- Quy tắc còn báo nhầm nhiều: I-050 có thể là vùng che khuất nên không đủ căn cứ tạo belt/diagonal; I-051 có thể là gán sai ghế theo đầu thay vì hông dù dây S3 đã có.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: HOLD.
- Lý do (dẫn mã issue): I-008–I-024 về phiếu; I-025–I-031 về synthetic, rò rỉ người và độ phủ; I-003/I-034/I-041/I-042 về DMS; I-047–I-055 về OMS; ảnh 36 là ứng viên thiếu nhãn ngoài cờ.
- Việc phải xong trước khi gửi khách: xử lý phiếu/rút đồng ý và synthetic/rò rỉ người, bổ sung độ phủ, sửa nhãn/điểm/mặt nạ/pose đã xác nhận, xác nhận ảnh 36, chạy lại QC và đối chiếu trước/sau.
