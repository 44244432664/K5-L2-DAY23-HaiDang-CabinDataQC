# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hải Đăng — 2A202603190. Ngày: 09/12/2026. Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra.

Nhóm sử dụng AI (Codex) hỗ trợ triển khai code, kiểm thử và chuẩn bị tài liệu; đặc tả và 5 ca sai, 5 ca đúng được ghi tại `ket-qua/prompt_ai.md` và `ket-qua/ai_test_results.csv`.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng | 26 | 23 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 17 | 17 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 12 | 12 |

## 2. Người xem gì
- Đã đối chiếu 55 cờ: 26 cờ hồ sơ qua bảng dữ liệu, 17 cờ DMS và toàn bộ 12 cờ OMS mức cao qua nhãn/bằng chứng ảnh của các ca liên quan. Không khẳng định đã xem toàn bộ video theo thời gian thực.
- Lượt kiểm chéo khớp điều kiện số liệu 55/55 issue; số này không đồng nghĩa 55 nguyên nhân độc lập hoặc precision 100%. CAB-B01 không có đáp án công khai nên precision/recall thực của toàn lô chưa xác định.
- Trên lô luyện CAB-L01, precision bắt buộc 86,7% và recall 100% (26/26); đây là kết quả lô luyện, không phải chỉ số của CAB-B01. Grader ghi 4 cờ chưa khớp đáp án và 5 lỗi điểm cộng chưa bắt được (`ket-qua/cham_CAB-L01.txt`).
- Mẫu ngoài cờ: 5 ảnh OMS chọn chủ đích (1, 5, 14, 25, 36). Nguyễn Hải Đăng xác nhận ảnh 36 thiếu annotation `person` với `age=child` cho trẻ trong `child_seat ann=237` ngày 09/12/2026. Kết quả 1/5 chỉ mô tả mẫu này, không ước lượng tỷ lệ lỗi lọt hoặc recall toàn lô.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: nhãn thiếu hẳn, box lỏng hoặc thiếu box; ví dụ ảnh OMS 36 có trẻ trong child_seat nhưng chưa có person child.
- Cờ cần diễn giải hướng sửa: I-050 có vùng ngực che khuất nên khuyến nghị `belt=unknown`; I-051 gán sai ghế theo đầu thay vì hông nên khuyến nghị sửa về S3, nơi dây đã có. Không suy từ hai ca này rằng quy tắc báo nhầm nhiều.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **HOLD**, giữ nguyên theo xác nhận của Nguyễn Hải Đăng ngày 09/12/2026. Phạm vi lab hôm nay là QC tự động và báo cáo kết quả; các chỉnh sửa được giữ ở mức khuyến nghị.
- Lý do (dẫn mã issue): I-008–I-024 về phiếu; I-025–I-031 về synthetic, rò rỉ người và độ phủ; I-003/I-034/I-041/I-042 về DMS; I-047–I-055 về OMS; ảnh 36 thiếu nhãn `person child` ngoài cờ đã được reviewer xác nhận.

## 5. Khuyến nghị sau QC (chưa thực hiện trong lab)
- Hồ sơ/chia tập: xử lý phiếu và rút đồng ý, giả danh hóa metadata, đưa synthetic khỏi test và chia tập theo người.
- Độ phủ: bổ sung tương ứng 3, 10, 2 clip thật cho ba ô khẩu trang thiếu hoặc xin chấp thuận điều chỉnh phạm vi.
- DMS: I-003/I-034 sửa mốc của cùng sự kiện, không tạo trùng; I-041 giữ `eye=open` và sửa điểm; I-042 sửa nhãn mắt theo ảnh gốc.
- OMS: sửa mặt nạ/pose và thuộc tính theo issue; I-050 khuyến nghị `belt=unknown`, I-051 khuyến nghị `seat=S3`; ảnh 36 cần bổ sung annotation `person` với `age=child` cho trẻ trong `child_seat ann=237`.
- Khi triển khai khắc phục trên bản dữ liệu được duyệt trong tương lai, chạy lại QC và kiểm chéo trước khi đánh giá Release. Dữ liệu đầu vào và nhãn của bài lab hiện được giữ nguyên.
