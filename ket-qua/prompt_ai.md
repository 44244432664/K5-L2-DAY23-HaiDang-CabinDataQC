# Quy tắc nhờ AI: kiểm phiếu đồng ý (TODO-1)

Ngày chạy: 2026-12-09. Công cụ hỗ trợ: Codex. Người tổng hợp và xác nhận: Đặng Minh Quân.
AI hỗ trợ triển khai code, kiểm thử và chuẩn bị tài liệu. Quân đã rà phần được giao và xác nhận nội dung tổng hợp theo thông tin người dùng ngày 09/12/2026. Các thành viên chịu trách nhiệm kiểm tra kết quả trong phạm vi phân công.

## Prompt đặc tả dùng cho phần triển khai

Đây là bản đặc tả tái hiện từ yêu cầu TODO-1 đã cung cấp cho Codex qua mã nguồn; không phải lời khai rằng thành viên đã gửi một cuộc trò chuyện AI riêng.

1. **Dữ liệu vào:** `manifest.csv` gồm file, source, person_id, consent_id; `phieu_dong_y.csv` gồm consent_id, person_id, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai. Trong bộ dữ liệu synthetic được ghi `synth`; chấp nhận cả `synthetic`.
2. **Quy tắc:** chỉ nguồn `real` cần phiếu. Phân biệt thiếu mã, mã không tồn tại, phiếu sai người; phiếu hợp lệ phải đủ 6 tick bằng `1`, nguoi_tick=`nguoi_tham_gia`, trạng thái không phải `da_rut`. Không suy phiếu hợp lệ từ ghi chú hay đồng ý miệng.
3. **Kết quả ra:** gọi `flag` với phan=`hoso`, doi_tuong=tên file, vi_tri=`consent_id`, mã tương ứng trong `docs/ma-quy-tac.md`, mức `cao`, bài `Ô 2`, chi tiết kiểm được. Report giữ đúng 7 cột chuẩn.
4. **Ràng buộc:** chỉ đọc dữ liệu giả danh hóa trong lab, không sửa đầu vào, không đọc ảnh/video, không dùng đáp án để quyết định cờ. Quy tắc dùng thư viện chuẩn. Ưu tiên code rõ ràng; không áp dụng gợi ý dưới 15 dòng của mẫu để tránh làm mất các nhánh kiểm tra.

## Thử trước khi tin

Chạy `python -X utf8 -m unittest discover -s tests -v`.
Các ca nằm ở `tests/test_rules.py::consent_cases`; kết quả từng ca ở `ket-qua/ai_test_results.csv`.

| Nhóm | Các ca | Kỳ vọng | Thực tế |
| --- | --- | --- | --- |
| 5 sai | Thiếu mã; mã không tồn tại; sai người; đã rút; thiếu tick liên hệ | 5 cờ, mỗi ca 1 cờ đúng mã | 5 cờ đúng mã |
| 5 đúng | Real hợp lệ; synth không phiếu; synthetic không phiếu; người khác khớp phiếu; file khác dùng phiếu hợp lệ | 0 cờ | 0 cờ |

Có kiểm thử bổ sung người tick là nhân viên: phải cờ phiếu không hợp lệ.

## Điều chỉnh sau triển khai

- Bỏ checker thiếu phiếu cơ bản khỏi `main()` để tránh cờ nhầm synthetic.
- Khi chạy toàn bộ bộ kiểm, phát hiện schema thực tế dùng `source=synth`; sửa TODO-2 để nhận cả `synth` và `synthetic`, bổ sung regression test.
- Sửa checker danh tính để không cờ ghi chú “GPS tắt” khi không có tọa độ.
- Xử lý UTF-8 ở đầu ra checker trên Windows; các lệnh còn lại dùng `python -X utf8`.
- Không sửa quy tắc bắt buộc chỉ để làm mất các cờ chưa khớp đáp án. Lô luyện còn 4 cờ grader không ghép được, được công bố trong Ô 4.
