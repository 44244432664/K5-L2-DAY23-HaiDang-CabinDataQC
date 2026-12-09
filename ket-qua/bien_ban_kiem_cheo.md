# Biên bản đối chiếu lần hai — CAB-B01

- Ngày thực hiện: 09/12/2026, Asia/Saigon.
- Người kiểm chéo: Nguyễn Tuấn Hưng — 2A202603199.
- Công cụ đối chiếu số liệu: `src/doi_chieu_doc_lap.py`; bài làm có AI hỗ trợ theo `prompt_ai.md`.
- Trạng thái: hoàn thành kiểm chéo; Hưng đã xác nhận theo thông tin người dùng ngày 09/12/2026, lưu trong `report/team/xac_nhan_nhom.json`.

## Phương pháp và phạm vi

`src/doi_chieu_doc_lap.py` đọc trực tiếp các bảng CSV và COCO của CAB-B01, không import hoặc gọi hàm trong `kiem_cabin.py`. Lượt kiểm này đối chiếu điều kiện của từng issue đã có, không phải bộ phát hiện mới quét tìm mọi lỗi và không thay một người kiểm độc lập.

Đã đối chiếu đủ 55 issue: 26 hồ sơ, 17 DMS, 12 OMS. Kết quả chi tiết nằm ở `ket-qua/kiem_cheo.csv`, có mã issue, kết quả số liệu, bằng chứng đọc lại và trạng thái xác nhận cá nhân. Các cờ danh tính được kiểm bằng nội dung metadata đã đọc trực tiếp; không dùng phép kiểm chuỗi có nội dung để tự xác định danh tính.

Đã mở lại ảnh gốc mắt của cab_1003 frame 162, cab_1004 frame 100 và ảnh OMS 36 để kiểm các kết luận quan trọng. Các ảnh còn lại đã được xem ở lượt đối chiếu đầu. Lượt hai chưa xem toàn bộ video theo thời gian thực.

## Kết quả

| Hạng mục | Kết quả | Bằng chứng |
| --- | --- | --- |
| Điều kiện số liệu của issue | Khớp 55/55 | `ket-qua/kiem_cheo.csv` |
| OMS mức cao | Có đủ 12/12 issue và ảnh đối chiếu | `ket-qua/issue_list.csv` |
| Phiếu C021 | Đã rút, vẫn có 5 dòng manifest tham chiếu | `phieu_dong_y.csv`, các issue liên quan C021 |
| Phiếu C045 | Người tick là nhân viên, ảnh hưởng 4 dòng manifest | `phieu_dong_y.csv`, các issue liên quan C045 |
| Phiếu C026 | Mục rut_lai=0, ảnh hưởng 5 dòng manifest | `phieu_dong_y.csv`, các issue liên quan C026 |
| Chia tập | P002 có train và test; 3 dòng synth nằm ở test | I-025 đến I-028 |
| Độ phủ | Khẩu trang × dem_ir: 7/10; nang_gat: 0/10; ham: 8/10 | I-029 đến I-031 |

### Các kết luận cần giữ đúng khi sửa

- **I-003 và I-034:** cùng sự kiện phone của cab_1002 bị đảo mốc. Sửa start/end, không tạo thêm sự kiện trùng.
- **I-041:** mắt ở ảnh gốc cab_1003 frame 162 vẫn mở; giữ nhãn `open`, sửa điểm mắt gây EAR thấp.
- **I-042:** mắt ở ảnh gốc cab_1004 frame 100 nhắm thật; sửa nhãn mắt, không kéo điểm để khớp nhãn sai.
- **I-050:** ngực ann=219 bị che; thiếu mask không đủ căn cứ để vẽ thêm dây. Cần sửa `belt=unknown` sau xác nhận vùng che.
- **I-051:** hông ann=246 ở S3 và dây S3 đã có; sửa seat từ S4 về S3.
- **Mẫu ngoài cờ OMS 36:** thấy hình trẻ trong child_seat ann=237 nhưng không có person child tương ứng. Tại lượt kiểm chéo ban đầu, ca này được giữ ở mức ứng viên lỗi lọt. Nguyễn Hải Đăng xác nhận ngày 09/12/2026 rằng cần annotation `person` với `age=child`; ghi nhận bổ sung nhãn là khuyến nghị sau QC, chưa sửa đầu vào lab.

## Kết luận bàn giao

Giữ kết luận có vấn đề cần xử lý ở 55 cờ hiện tại; không coi 55 cờ là 55 nguyên nhân độc lập, không quy đổi thành precision 100%. Giữ đề xuất không bàn giao lô vì hồ sơ đồng ý và chia tập chưa đạt.

Nguyễn Tuấn Hưng xác nhận kết quả kiểm chéo và bàn giao cho Nguyễn Hải Đăng chốt HOLD. Phạm vi xem ảnh/video và giới hạn lấy mẫu nêu trên được giữ nguyên; không suy rằng đã xem toàn bộ video từ việc xác nhận kết quả.

Bổ sung từ reviewer Nguyễn Hải Đăng ngày 09/12/2026: giữ nguyên HOLD vì phạm vi lab hôm nay là QC tự động và báo cáo; các chỉnh sửa được giữ trong khuyến nghị cho giai đoạn sau.

## Chạy lại

```powershell
python -X utf8 src/doi_chieu_doc_lap.py
```

Không sửa đầu vào lab. Không commit hoặc push trong phiên xử lý này.
